"""Queue/review data-access repository with real query/composition ownership."""

import logging
from datetime import date, datetime, timedelta

from database import (
    ROLES,
    bookmark_feature_enabled,
    get_access_groups_for_actor,
    get_bookmark_rows,
    get_connection,
    get_employee_role,
    get_recent_activity_rows,
    get_recently_reviewed_rows,
    normalize_role,
    normalize_status,
)


LOGGER = logging.getLogger(__name__)


def _debug(message):
    if LOGGER.isEnabledFor(logging.DEBUG):
        LOGGER.debug(message)

def get_review_calendar_process_rows(status=None, validator_actor_id=None, limit=2000):
    requested_status = normalize_status(status or 'Published')
    if requested_status in ('All', ''):
        requested_status = 'Published'
    if requested_status != 'Published':
        _debug(f"[review-calendar] source_table=processes skipped reason=invalid_status_filter status={requested_status}")
        return []
    rows = build_review_calendar_rows(
        actor_id=validator_actor_id,
        role=ROLES['REVIEWER'] if validator_actor_id is not None else ROLES['ADMIN'],
        scope='assigned' if validator_actor_id is not None else 'global',
        window='all',
        limit=limit,
    )
    return [
        {
            'item_type': 'process',
            'entity_kind': 'Process',
            'id': row['entity_id'],
            'name': row['title'],
            'status': row['status'],
            'owner_actor_id': row['owner_actor_id'],
            'validator_actor_id': row['validator_actor_id'],
            'classification': row['classification'],
            'access_group_id': row['access_group_id'],
            'next_review_date': row['next_review_date'],
            'review_frequency_months': row['review_frequency_months'],
        }
        for row in rows
        if row.get('entity_kind') == 'Process'
    ]


def get_review_calendar_asset_rows(status=None, validator_actor_id=None, limit=2000):
    requested_status = normalize_status(status or 'Published')
    if requested_status in ('All', ''):
        requested_status = 'Published'
    if requested_status != 'Published':
        _debug(f"[review-calendar] source_table=knowledge_assets skipped reason=invalid_status_filter status={requested_status}")
        return []
    rows = build_review_calendar_rows(
        actor_id=validator_actor_id,
        role=ROLES['REVIEWER'] if validator_actor_id is not None else ROLES['ADMIN'],
        scope='assigned' if validator_actor_id is not None else 'global',
        window='all',
        limit=limit,
    )
    return [
        {
            'item_type': 'asset',
            'entity_kind': row['entity_kind'],
            'id': row['entity_id'],
            'asset_type': 'ADR' if row['entity_kind'] == 'ADR' else 'KA',
            'title': row['title'],
            'status': row['status'],
            'owner_actor_id': row['owner_actor_id'],
            'validator_actor_id': row['validator_actor_id'],
            'classification': row['classification'],
            'access_group_id': row['access_group_id'],
            'next_review_date': row['next_review_date'],
            'review_frequency_months': row['review_frequency_months'],
        }
        for row in rows
        if row.get('entity_kind') in ('ADR', 'KA')
    ]


def _parse_iso_date(raw):
    value = (raw or '').strip()
    if not value:
        return None
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except ValueError:
        return None


def _review_due_bucket(due):
    if due is None:
        return 'none'
    today = date.today()
    if due < today:
        return 'overdue'
    return 'upcoming'


def _review_role_scope(role, scope):
    normalized_role = normalize_role(role)
    requested_scope = (scope or 'global').strip().lower()
    if normalized_role == ROLES['ADMIN']:
        return 'assigned' if requested_scope == 'assigned' else 'global', 'admin'
    if normalized_role == ROLES['REVIEWER']:
        # Reviewer periodic review responsibility is validator assignment only.
        return 'assigned', 'reviewer'
    if normalized_role == ROLES['EDITOR']:
        # Editors are not periodic review assignees unless business rules are expanded.
        return 'none', 'editor_not_in_periodic_scope'
    return 'none', 'viewer_not_in_periodic_scope'


def print_review_calendar_audit_map():
    _debug('[review-audit] source functions: build_review_calendar_rows, get_review_calendar_process_rows, get_review_calendar_asset_rows, ui.refresh_review_calendar, ui._load_my_work_calendar_rows, ui._load_my_work_overdue_rows, ui._load_my_work_overdue_all_rows')
    _debug('[review-audit] source tables: processes, knowledge_assets')
    _debug('[review-audit] role filters: Admin=global|assigned, Reviewer=assigned(validator_actor_id==actor_id), Editor=none, Viewer=none')
    _debug('[review-audit] due-date fields: processes.next_review_date, knowledge_assets.next_review_date')
    _debug('[review-audit] normalization path: canonical table row -> entity_kind/entity_id/title/status/owner_actor_id/validator_actor_id/next_review_date -> due_bucket/window filter -> shared row model')


def build_review_calendar_rows(actor_id=None, role=None, scope='global', window='all', limit=2000):
    """Build canonical Review Calendar rows from governed entities only.

    Validation Queue uses Under Review items and is intentionally separate.
    Review Calendar is Published+next_review_date periodic workflow only.
    """
    print_review_calendar_audit_map()
    c = get_connection().cursor()
    limit = int(limit)
    actor_id = int(actor_id) if actor_id is not None else None
    role_scope, scope_reason = _review_role_scope(role, scope)
    normalized_role = normalize_role(role)
    requested_window = (window or 'all').strip().lower()
    if requested_window not in ('all', 'overdue', 'upcoming'):
        requested_window = 'all'

    proc_rows = c.execute(
        '''
        SELECT id, name, COALESCE(status,'Draft'), owner_actor_id, validator_actor_id,
               COALESCE(classification,'Internal'), access_group_id, next_review_date, review_frequency_months
          FROM processes
         WHERE COALESCE(next_review_date,'')<>''
         ORDER BY date(next_review_date) ASC, id DESC
         LIMIT ?
        ''',
        (limit,),
    ).fetchall()
    asset_rows = c.execute(
        '''
        SELECT id, UPPER(COALESCE(asset_type,'ADR')), title, COALESCE(status,'Draft'), owner_actor_id, validator_actor_id,
               COALESCE(classification,'Internal'), access_group_id, next_review_date, review_frequency_months
          FROM knowledge_assets
         WHERE COALESCE(next_review_date,'')<>''
         ORDER BY date(next_review_date) ASC, id DESC
         LIMIT ?
        ''',
        (limit,),
    ).fetchall()

    candidates = len(proc_rows) + len(asset_rows)
    _debug(f"[review-debug] actor={actor_id} role={normalized_role} scope={role_scope} tab=Review Calendar candidates={candidates}")
    if role_scope == 'none':
        _debug(f"[review-debug] actor={actor_id} role={normalized_role} include=False reason={scope_reason}")
        _debug('[review-debug] final_rows=0')
        return []

    out = []

    def _window_include(bucket):
        if requested_window == 'all':
            return bucket in ('overdue', 'upcoming')
        return bucket == requested_window

    def _log(kind, entity_id, title, status, owner, validator, next_review_date, include, reason):
        _debug(
            f"[review-debug] kind={kind} id={entity_id} status={status} owner={owner} "
            f"validator={validator} next_review_date={next_review_date or 'None'} include={include} reason={reason}"
        )

    for r in proc_rows:
        due = _parse_iso_date(r[7])
        bucket = _review_due_bucket(due)
        status = normalize_status(r[2])
        if status != 'Published':
            _log('Process', r[0], r[1] or '', status, r[3], r[4], r[7], False, 'not_published')
            continue
        if bucket == 'none':
            _log('Process', r[0], r[1] or '', status, r[3], r[4], r[7], False, 'invalid_next_review_date')
            continue
        if role_scope == 'assigned' and int(r[4] or 0) != int(actor_id or 0):
            _log('Process', r[0], r[1] or '', status, r[3], r[4], r[7], False, 'not_assigned_to_actor')
            continue
        if not _window_include(bucket):
            _log('Process', r[0], r[1] or '', status, r[3], r[4], r[7], False, f'window_excludes_{bucket}')
            continue
        row = {
            'item_type': 'process',
            'entity_kind': 'Process',
            'entity_id': r[0],
            'id': r[0],
            'title': r[1] or '',
            'name': r[1] or '',
            'status': status,
            'owner_actor_id': r[3],
            'validator_actor_id': r[4],
            'next_review_date': r[7],
            'review_frequency_months': r[8],
            'classification': r[5] or 'Internal',
            'access_group_id': r[6],
            'due_bucket': bucket,
        }
        out.append(row)
        _log('Process', r[0], r[1] or '', status, r[3], r[4], r[7], True, f'assigned_{bucket}')

    for r in asset_rows:
        due = _parse_iso_date(r[8])
        bucket = _review_due_bucket(due)
        status = normalize_status(r[3])
        kind = 'ADR' if r[1] == 'ADR' else 'KA'
        if status != 'Published':
            _log(kind, r[0], r[2] or '', status, r[4], r[5], r[8], False, 'not_published')
            continue
        if bucket == 'none':
            _log(kind, r[0], r[2] or '', status, r[4], r[5], r[8], False, 'invalid_next_review_date')
            continue
        if role_scope == 'assigned' and int(r[5] or 0) != int(actor_id or 0):
            _log(kind, r[0], r[2] or '', status, r[4], r[5], r[8], False, 'not_assigned_to_actor')
            continue
        if not _window_include(bucket):
            _log(kind, r[0], r[2] or '', status, r[4], r[5], r[8], False, f'window_excludes_{bucket}')
            continue
        row = {
            'item_type': 'asset',
            'entity_kind': kind,
            'entity_id': r[0],
            'id': r[0],
            'title': r[2] or '',
            'asset_type': kind,
            'status': status,
            'owner_actor_id': r[4],
            'validator_actor_id': r[5],
            'next_review_date': r[8],
            'review_frequency_months': r[9],
            'classification': r[6] or 'Internal',
            'access_group_id': r[7],
            'due_bucket': bucket,
        }
        out.append(row)
        _log(kind, r[0], r[2] or '', status, r[4], r[5], r[8], True, f'assigned_{bucket}')

    _debug(f'[review-debug] final_rows={len(out)}')
    return out


def get_my_work_rows(actor_id, only_openable=False, limit=1000):
    """Return grouped personal work queues for the acting user.

    Queue keys:
      - waiting_review
      - drafts
      - feedback
      - overdue
    """
    from policy.governance_policy import evaluate_queue_membership, normalize_actor, normalize_entity

    c = get_connection().cursor()
    actor_id = int(actor_id)
    limit = int(limit)
    actor = normalize_actor(actor_id, get_employee_role(actor_id), get_access_groups_for_actor(actor_id))

    proc_rows = c.execute(
        '''
        SELECT
            p.id,
            p.name,
            COALESCE(p.status, 'Draft') AS status,
            COALESCE(p.version, 'v1.0') AS version,
            COALESCE(p.classification, 'Internal') AS classification,
            p.access_group_id,
            p.owner_actor_id,
            p.validator_actor_id,
            p.next_review_date,
            p.review_frequency_months,
            p.last_feedback_message,
            p.last_feedback_at,
            p.last_feedback_by,
            COALESCE(p.has_pending_feedback, 0) AS has_pending_feedback,
            p.effective_date
        FROM processes p
        ORDER BY p.id DESC
        LIMIT ?
        ''',
        (limit,),
    ).fetchall()
    asset_rows = c.execute(
        '''
        SELECT
            ka.id,
            ka.asset_type,
            ka.title,
            COALESCE(ka.status, 'Draft') AS status,
            COALESCE(ka.version, '1.0') AS version,
            ka.process_id,
            COALESCE(ka.classification, 'Internal') AS classification,
            ka.access_group_id,
            ka.owner_actor_id,
            ka.validator_actor_id,
            ka.next_review_date,
            ka.review_frequency_months,
            ka.last_feedback_message,
            ka.last_feedback_at,
            ka.last_feedback_by,
            COALESCE(ka.has_pending_feedback, 0) AS has_pending_feedback,
            ka.effective_date
        FROM knowledge_assets ka
        ORDER BY ka.id DESC
        LIMIT ?
        ''',
        (limit,),
    ).fetchall()

    queues = {'waiting_review': [], 'drafts': [], 'feedback': [], 'overdue': []}

    def _overdue(next_review_date):
        due = _parse_iso_date(next_review_date)
        return due is not None and due < date.today()

    def _queue_log(queue, kind, item_id, row, include, reason):
        _debug(
            f"[queue-debug] actor={actor_id} role={actor.get('role')} queue={queue} kind={kind} id={item_id} "
            f"state={normalize_status(row.get('status'))} owner={row.get('owner_actor_id')} validator={row.get('validator_actor_id')} "
            f"due_date={row.get('next_review_date') or 'None'} include={include} reason={reason}"
        )

    for r in proc_rows:
        row = {
            'item_type': 'process', 'id': r[0], 'name': r[1] or '', 'status': normalize_status(r[2]),
            'version': r[3] or 'v1.0', 'classification': r[4] or 'Internal', 'access_group_id': r[5],
            'owner_actor_id': r[6], 'validator_actor_id': r[7], 'next_review_date': r[8],
            'review_frequency_months': r[9], 'last_feedback_message': r[10] or '', 'last_feedback_at': r[11],
            'last_feedback_by': r[12], 'has_pending_feedback': int(r[13] or 0), 'effective_date': r[14],
        }
        membership = evaluate_queue_membership(actor, normalize_entity('Process', row))
        include_wait, reason_wait = membership['Validation Queue']
        _queue_log('Validation Queue', 'Process', row['id'], row, include_wait, reason_wait)
        if include_wait:
            queues['waiting_review'].append(row)
        include_draft, reason_draft = membership['Awaiting Editor']
        _queue_log('Awaiting Editor', 'Process', row['id'], row, include_draft, reason_draft)
        if include_draft:
            queues['drafts'].append(row)
        include_fb, reason_fb = membership['Returned for Changes']
        _queue_log('Returned for Changes', 'Process', row['id'], row, include_fb, reason_fb)
        if include_fb:
            queues['feedback'].append(row)
        include_overdue, reason_overdue = membership['Overdue Reviews']
        include_overdue = include_overdue and _overdue(row.get('next_review_date'))
        _queue_log('Overdue Reviews', 'Process', row['id'], row, include_overdue, reason_overdue)
        if include_overdue:
            queues['overdue'].append(row)

    for r in asset_rows:
        row = {
            'item_type': 'asset', 'id': r[0], 'asset_type': r[1] or 'ADR', 'title': r[2] or '',
            'status': normalize_status(r[3]), 'version': r[4] or '1.0', 'process_id': r[5],
            'classification': r[6] or 'Internal', 'access_group_id': r[7], 'owner_actor_id': r[8],
            'validator_actor_id': r[9], 'next_review_date': r[10], 'review_frequency_months': r[11],
            'last_feedback_message': r[12] or '', 'last_feedback_at': r[13], 'last_feedback_by': r[14],
            'has_pending_feedback': int(r[15] or 0), 'effective_date': r[16],
        }
        kind = 'ADR' if (row.get('asset_type') or 'ADR').upper() == 'ADR' else 'KA'
        membership = evaluate_queue_membership(actor, normalize_entity(kind, row))
        include_wait, reason_wait = membership['Validation Queue']
        _queue_log('Validation Queue', kind, row['id'], row, include_wait, reason_wait)
        if include_wait:
            queues['waiting_review'].append(row)
        include_draft, reason_draft = membership['Awaiting Editor']
        _queue_log('Awaiting Editor', kind, row['id'], row, include_draft, reason_draft)
        if include_draft:
            queues['drafts'].append(row)
        include_fb, reason_fb = membership['Returned for Changes']
        _queue_log('Returned for Changes', kind, row['id'], row, include_fb, reason_fb)
        if include_fb:
            queues['feedback'].append(row)
        include_overdue, reason_overdue = membership['Overdue Reviews']
        include_overdue = include_overdue and _overdue(row.get('next_review_date'))
        _queue_log('Overdue Reviews', kind, row['id'], row, include_overdue, reason_overdue)
        if include_overdue:
            queues['overdue'].append(row)

    if not only_openable:
        return queues

    filtered = {}
    for key, rows in queues.items():
        filtered[key] = [row for row in rows if row.get('owner_actor_id') == actor_id or row.get('validator_actor_id') == actor_id]
    return filtered


def _my_work_candidates(limit=2000):
    c = get_connection().cursor()
    proc_rows = c.execute(
        '''
        SELECT
            'process' AS item_type,
            p.id,
            p.name AS title,
            COALESCE(p.status, 'Draft') AS status,
            p.owner_actor_id,
            p.validator_actor_id,
            p.next_review_date,
            p.effective_date,
            p.review_frequency_months,
            COALESCE(p.has_pending_feedback, 0) AS has_pending_feedback,
            p.last_feedback_message,
            p.last_feedback_at,
            p.access_group_id,
            COALESCE(p.classification, 'Internal') AS classification,
            COALESCE((SELECT COUNT(*) FROM tasks t WHERE t.process_id = p.id), 0) AS task_count,
            COALESCE((SELECT MAX(al.ts) FROM audit_log al WHERE al.entity_type='process' AND al.entity_id=p.id), '1970-01-01') AS updated_at,
            'Process' AS entity_kind
        FROM processes p
        ORDER BY p.id DESC
        LIMIT ?
        ''',
        (int(limit),),
    ).fetchall()
    asset_rows = c.execute(
        '''
        SELECT
            'asset' AS item_type,
            ka.id,
            ka.title,
            COALESCE(ka.status, 'Draft') AS status,
            ka.owner_actor_id,
            ka.validator_actor_id,
            ka.next_review_date,
            ka.effective_date,
            ka.review_frequency_months,
            COALESCE(ka.has_pending_feedback, 0) AS has_pending_feedback,
            ka.last_feedback_message,
            ka.last_feedback_at,
            ka.access_group_id,
            COALESCE(ka.classification, 'Internal') AS classification,
            NULL AS task_count,
            COALESCE(ka.updated_at, ka.created_at, (
                SELECT MAX(al.ts) FROM audit_log al WHERE al.entity_type='knowledge_asset' AND al.entity_id=ka.id
            ), '1970-01-01') AS updated_at,
            CASE WHEN UPPER(COALESCE(ka.asset_type, 'ADR'))='ADR' THEN 'ADR' ELSE 'KA' END AS entity_kind
        FROM knowledge_assets ka
        ORDER BY ka.id DESC
        LIMIT ?
        ''',
        (int(limit),),
    ).fetchall()

    def _norm(r):
        return {
            'item_type': r[0], 'id': r[1], 'title': r[2] or '', 'name': r[2] or '',
            'status': normalize_status(r[3]), 'owner_actor_id': r[4], 'validator_actor_id': r[5],
            'next_review_date': r[6], 'effective_date': r[7], 'review_frequency_months': r[8],
            'has_pending_feedback': int(r[9] or 0), 'last_feedback_message': r[10] or '', 'last_feedback_at': r[11],
            'access_group_id': r[12], 'classification': r[13] or 'Internal', 'task_count': int(r[14] or 0),
            'updated_at': r[15], 'entity_kind': r[16],
        }

    return [_norm(r) for r in proc_rows] + [_norm(r) for r in asset_rows]


def _queue_row(
    base,
    queue_name,
    reason,
    next_actor,
    due_date=None,
    primary_action='Open',
    allowed_actions=None,
    open_action_allowed=None,
    workflow_action_allowed=None,
):
    actions = list(allowed_actions or ([primary_action] if primary_action else ['Open']))
    if open_action_allowed is None:
        open_action_allowed = 'Open' in actions
    if workflow_action_allowed is None:
        workflow_actions = {'Submit for Review', 'Approve Publish', 'Request Changes', 'Mark Reviewed', 'Open for Revision', 'Fix', 'Review', 'View Feedback'}
        workflow_action_allowed = any(action in workflow_actions for action in actions)
    row = dict(base)
    row.update({
        'queue_name': queue_name,
        'why_here': reason,
        'next_actor': next_actor,
        'due_date': due_date or base.get('next_review_date') or base.get('effective_date') or '—',
        'primary_action': primary_action,
        'allowed_actions': actions,
        'open_action_allowed': bool(open_action_allowed),
        'workflow_action_allowed': bool(workflow_action_allowed),
    })
    _debug(f'[coherence] queue row normalized reason="{reason}" next_actor="{next_actor}" queue="{queue_name}"')
    return row


def _log_my_work_queue(actor_id, role, queue_name, candidates, rows):
    _debug(f'[mywork] actor={actor_id} role={role} queue="{queue_name}" candidates={candidates} visible={len(rows)}')
    for row in rows:
        _debug(f'[mywork] row kind={row.get("entity_kind") or row.get("item_type")} id={row.get("id")} reason="{row.get("why_here")}" next_actor="{row.get("next_actor")}"')


def build_editor_work_queues(actor_id, limit=2000):
    rows = _my_work_candidates(limit)
    mine = [r for r in rows if int(r.get('owner_actor_id') or 0) == int(actor_id)]
    drafts = [_queue_row(r, 'My Drafts', 'Owned draft', 'You', primary_action='Open') for r in mine if r.get('status') == 'Draft']
    returned = [_queue_row(r, 'Returned for Changes', 'Returned with reviewer feedback', 'You', primary_action='View Feedback', allowed_actions=['Open', 'View Feedback', 'Submit for Review']) for r in mine if r.get('status') == 'Draft' and int(r.get('has_pending_feedback') or 0) == 1]

    fixes = []
    for r in mine:
        if r.get('status') != 'Draft':
            continue
        missing = []
        if not r.get('owner_actor_id'):
            missing.append('owner')
        if not r.get('validator_actor_id'):
            missing.append('validator')
        if not r.get('effective_date'):
            missing.append('effective date')
        if r.get('item_type') == 'process' and int(r.get('task_count') or 0) <= 0:
            missing.append('tasks')
        if missing:
            fixes.append(_queue_row(r, 'Awaiting Submission Fixes', f"Missing {', '.join(missing)}", 'Editor', primary_action='Open'))

    waiting = [_queue_row(r, 'Awaiting Reviewer', 'Awaiting reviewer validation', 'Reviewer', primary_action='Open') for r in mine if r.get('status') == 'Under Review']
    due = []
    cutoff = date.today() + timedelta(days=14)
    for r in mine:
        if r.get('status') != 'Published':
            continue
        d = _parse_iso_date(r.get('next_review_date'))
        if d and d <= cutoff:
            why = 'Overdue published review' if d < date.today() else 'Assigned published item nearing review date'
            due.append(_queue_row(r, 'Published Items Needing Content Revision', why, 'Owner/Editor (start revision)', due_date=r.get('next_review_date'), primary_action='Open for Revision', allowed_actions=['Open', 'Open for Revision']))

    out = {
        'my_drafts': drafts,
        'returned_changes': returned,
        'submission_fixes': fixes,
        'submitted_waiting': waiting,
        'published_due_revision': due,
    }
    for title, vals in (
        ('My Drafts', drafts), ('Returned for Changes', returned), ('Awaiting Submission Fixes', fixes),
        ('Awaiting Reviewer', waiting), ('Published Items Needing Content Revision', due),
    ):
        _log_my_work_queue(actor_id, ROLES['EDITOR'], title, len(mine), vals)
    return out


def build_reviewer_work_queues(actor_id, limit=2000):
    from policy.governance_policy import evaluate_queue_membership, normalize_actor, normalize_entity
    actor = normalize_actor(actor_id, get_employee_role(actor_id), get_access_groups_for_actor(actor_id))
    rows = _my_work_candidates(limit)
    validation, periodic, overdue, returned = [], [], [], []
    for r in rows:
        membership = evaluate_queue_membership(actor, normalize_entity(r.get('entity_kind') or 'Process', r))
        if membership.get('Validation Queue', (False,))[0]:
            validation.append(_queue_row(r, 'Validation Queue Assigned to Me', 'Awaiting your validation', 'Validator (you)', primary_action='Review', allowed_actions=['Review', 'Approve Publish', 'Request Changes', 'Open']))
        if membership.get('Review Calendar', (False,))[0]:
            periodic.append(_queue_row(r, 'Periodic Reviews Assigned to Me', 'Assigned to you for periodic review', 'Periodic reviewer (you)', due_date=r.get('next_review_date'), primary_action='Mark Reviewed', allowed_actions=['Mark Reviewed', 'Open']))
            d = _parse_iso_date(r.get('next_review_date'))
            if d and d < date.today():
                overdue.append(_queue_row(r, 'Overdue Reviews Assigned to Me', 'Overdue published review', 'Periodic reviewer (you)', due_date=r.get('next_review_date'), primary_action='Mark Reviewed', allowed_actions=['Mark Reviewed', 'Open']))
        if int(r.get('last_feedback_by') or 0) == int(actor_id) and int(r.get('has_pending_feedback') or 0) == 1:
            returned.append(_queue_row(r, 'Returned Decisions / Sent Back', 'Returned with requested changes', 'Editor', primary_action='Open'))

    recent = [_queue_row(r, 'Recently Reviewed by Me', 'Recently reviewed by you', 'No workflow action', due_date=r.get('when') or '—', primary_action='Open', allowed_actions=['Open'], workflow_action_allowed=False) for r in get_recently_reviewed_rows(actor_id, limit=20)]
    out = {'validation_assigned': validation, 'periodic_assigned': periodic, 'overdue_assigned': overdue, 'recently_reviewed': recent, 'returned_sent_back': returned}
    for title, vals in (('Validation Queue Assigned to Me', validation), ('Periodic Reviews Assigned to Me', periodic), ('Overdue Reviews Assigned to Me', overdue), ('Recently Reviewed by Me', recent), ('Returned Decisions / Sent Back', returned)):
        _log_my_work_queue(actor_id, ROLES['REVIEWER'], title, len(rows), vals)
    return out


def build_admin_work_queues(actor_id, limit=3000):
    rows = _my_work_candidates(limit)
    stuck, broken, overdue, exceptions = [], [], [], []
    for r in rows:
        status = r.get('status')
        upd = _parse_iso_date((r.get('updated_at') or '')[:10])
        age_days = (date.today() - upd).days if upd else 0
        if (status == 'Draft' and age_days >= 30) or (status == 'Under Review' and age_days >= 14):
            stuck.append(_queue_row(r, 'Stuck Items', 'Workflow item has exceeded stale threshold', 'Admin', primary_action='Open'))
        missing = []
        if not r.get('owner_actor_id'):
            missing.append('owner')
        if not r.get('validator_actor_id'):
            missing.append('validator')
        if status == 'Published' and not r.get('next_review_date'):
            missing.append('review schedule')
        if missing:
            broken.append(_queue_row(r, 'Orphaned / Broken Governance', f"Missing {', '.join(missing)}", 'Admin', primary_action='Fix', allowed_actions=['Open', 'Fix']))
        d = _parse_iso_date(r.get('next_review_date'))
        if status == 'Published' and d and d < date.today():
            overdue.append(_queue_row(r, 'Overdue Governance Issues', 'Overdue published review', 'Reviewer', due_date=r.get('next_review_date'), primary_action='Open'))
        if (status == 'Under Review' and not r.get('validator_actor_id')) or (status == 'Draft' and not r.get('owner_actor_id')):
            exceptions.append(_queue_row(r, 'Exception Queue', 'Normal workflow cannot proceed due to assignment gap', 'Admin', primary_action='Open'))
    snapshot = [{'item_type': 'summary', 'id': 0, 'title': 'Global Snapshot', 'status': '—', 'why_here': f"Under review: {sum(1 for r in rows if r.get('status') == 'Under Review')} | Overdue: {len(overdue)} | Stale drafts: {sum(1 for r in rows if r.get('status') == 'Draft')}", 'next_actor': 'Admin', 'due_date': '—', 'primary_action': 'Open', 'allowed_actions': ['Open']}]
    out = {'stuck_items': stuck, 'broken_governance': broken, 'overdue_issues': overdue, 'exception_queue': exceptions, 'global_snapshot': snapshot}
    for title, vals in (('Stuck Items', stuck), ('Orphaned / Broken Governance', broken), ('Overdue Governance Issues', overdue), ('Exception Queue', exceptions), ('Global Snapshot', snapshot)):
        _log_my_work_queue(actor_id, ROLES['ADMIN'], title, len(rows), vals)
    return out


def build_viewer_work_queues(actor_id, limit=100):
    from policy.governance_policy import can_actor_view_entity, normalize_actor, normalize_entity

    actor = normalize_actor(actor_id, get_employee_role(actor_id), get_access_groups_for_actor(actor_id))
    recent = [_queue_row(r, 'Recent Items', 'Recently consulted knowledge', 'No workflow action', due_date=r.get('when') or '—', primary_action='Open', allowed_actions=['Open'], workflow_action_allowed=False) for r in get_recent_activity_rows(actor_id, limit=limit)]
    saved = [_queue_row(r, 'Saved Items', 'Saved for quick access', 'No workflow action', due_date=r.get('created_at') or '—', primary_action='Open', allowed_actions=['Open'], workflow_action_allowed=False) for r in get_bookmark_rows(actor_id, limit=limit)] if bookmark_feature_enabled() else []
    candidates = _my_work_candidates(limit)
    published = []
    for r in candidates:
        if r.get('status') != 'Published':
            continue
        kind = r.get('entity_kind') or 'Process'
        can_view, reason = can_actor_view_entity(actor, normalize_entity(kind, r))
        if not can_view:
            _debug(f'[mywork] actor={actor_id} role={ROLES["VIEWER"]} queue="Accessible Published Items" kind={kind} id={r.get("id")} include=False reason={reason}')
            continue
        published.append(
            _queue_row(
                r,
                'Accessible Published Items',
                'Knowledge currently available to you',
                'Read-only',
                primary_action='Open',
                allowed_actions=['Open'],
                open_action_allowed=True,
                workflow_action_allowed=False,
            )
        )
    out = {'recent_items': recent, 'saved_items': saved, 'accessible_published': published}
    for title, vals in (('Recent Items', recent), ('Saved Items', saved), ('Accessible Published Items', published)):
        _log_my_work_queue(actor_id, ROLES['VIEWER'], title, len(candidates), vals)
    return out



def fetch_editor_queues(actor_id, limit=2000):
    return build_editor_work_queues(actor_id, limit=limit)


def fetch_reviewer_queues(actor_id, limit=2000):
    return build_reviewer_work_queues(actor_id, limit=limit)


def fetch_admin_queues(actor_id, limit=3000):
    return build_admin_work_queues(actor_id, limit=limit)


def fetch_viewer_queues(actor_id, limit=100):
    return build_viewer_work_queues(actor_id, limit=limit)


def fetch_review_calendar_rows(actor_id=None, role=None, scope='global', window='all', limit=2000):
    return build_review_calendar_rows(actor_id=actor_id, role=role, scope=scope, window=window, limit=limit)
