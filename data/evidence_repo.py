"""Evidence/timeline/compliance repository with real data composition ownership."""

from data.clock import utc_now
import csv
import json
import logging
from datetime import date, datetime
from pathlib import Path

from database import (
    ROLES,
    get_access_groups,
    get_access_groups_for_actor,
    get_connection,
    get_employee_role,
    _fetch_actor_name,
    get_knowledge_asset,
    get_process,
    get_process_by_id,
    get_review_comments,
    get_strategy,
    get_active_strategy,
    get_feedback_promotion,
    get_audit_input,
    list_audit_inputs,
    list_feedback_entries,
    list_feedback_promotions,
    list_improvement_actions,
    list_strategy_domains,
    list_strategy_candidates,
    list_strategy_kpi_targets,
    list_strategy_objectives,
    list_strategy_review_log,
    list_strategy_roadmap_items,
    get_feedback_promotion_metrics_snapshot,
    get_sharing_metrics_snapshot,
    normalize_role,
    normalize_status,
    query_audit_logs,
)

from data.queue_repo import _my_work_candidates, _parse_iso_date


LOGGER = logging.getLogger(__name__)


def _debug(message):
    if LOGGER.isEnabledFor(logging.DEBUG):
        LOGGER.debug(message)


def _derive_next_actor_label(entity):
    status = normalize_status((entity or {}).get('status'))
    owner_id = (entity or {}).get('owner_actor_id')
    validator_id = (entity or {}).get('validator_actor_id')
    has_periodic_schedule = bool(((entity or {}).get('next_review_date') or '').strip())
    if status == 'Under Review':
        return 'Validator (validation)' if validator_id else 'Validator (unassigned)'
    if status == 'Published':
        if has_periodic_schedule:
            return 'Periodic reviewer' if validator_id else 'Periodic reviewer (unassigned)'
        return 'No scheduled periodic action'
    if status == 'Draft':
        return 'Owner/Editor' if owner_id else 'Owner/Editor (unassigned)'
    return 'No workflow action'


def _canonical_queue_name(name):
    queue = (name or '').strip()
    aliases = {
        'Stuck / Exception': 'Stuck / Exceptions',
        'Stuck/Exception': 'Stuck / Exceptions',
    }
    return aliases.get(queue, queue)

def _normalize_timeline_event_from_audit(row):
    event = {
        'timestamp': row['ts'],
        'actor_id': row['actor_id'],
        'actor_name': row.get('actor_name') or '',
        'event_type': row['action'],
        'summary': row.get('notes') or '',
        'details': '',
        'from_status': None,
        'to_status': None,
        'version': None,
        'source': 'audit_log',
    }
    if row['action'] == 'ITEM_EVENT':
        try:
            payload = json.loads(row.get('notes') or '{}')
        except Exception:
            payload = {}
        event.update({
            'event_type': payload.get('event_type') or 'ITEM_EVENT',
            'summary': payload.get('summary') or event['summary'],
            'details': payload.get('details') or '',
            'from_status': payload.get('from_status'),
            'to_status': payload.get('to_status'),
            'version': payload.get('version'),
            'timestamp': payload.get('timestamp') or row['ts'],
            'source': 'item_event',
        })
        # v1.0.0 labelled a return to draft as a resubmission.
        if event['event_type'] == 'Resubmitted' and event['to_status'] == 'Draft':
            event['event_type'] = 'Changes Requested'
    else:
        notes = row.get('notes') or ''
        for field in ('before_json', 'after_json'):
            try:
                image = json.loads(row.get(field) or '{}')
            except (ValueError, TypeError):
                continue
            if isinstance(image, dict) and image.get('version'):
                event['version'] = image['version']
                break
        if '->' in notes:
            parts = notes.split('->', 1)
            event['from_status'] = parts[0].strip() or None
            event['to_status'] = parts[1].strip() or None
    return event


def get_item_timeline(entity_type, entity_id, limit=400):
    c = get_connection().cursor()
    types = [entity_type]
    if entity_type == 'knowledge_asset':
        types.extend(('adr_content', 'ka_content', 'sop_content', 'faq_content', 'checklist_content', 'aar_content'))
    placeholders = ', '.join('?' for _ in types)
    rows = c.execute(
        f'''
        SELECT id, ts, actor_id, COALESCE(actor_name, '') AS actor_name, action, COALESCE(notes, '') AS notes,
               before_json, after_json, entity_type
          FROM audit_log
         WHERE entity_type IN ({placeholders}) AND entity_id=?
         ORDER BY datetime(ts) DESC, id DESC
         LIMIT ?
        ''',
        (*types, int(entity_id), int(limit)),
    ).fetchall()
    cols = ['id', 'ts', 'actor_id', 'actor_name', 'action', 'notes', 'before_json', 'after_json', 'entity_type']
    normalized = []
    for tup in rows:
        row = dict(zip(cols, tup))
        ev = _normalize_timeline_event_from_audit(row)
        if row['entity_type'].endswith('_content'):
            ev['event_type'] = 'Content Created' if row['action'] == 'CREATE' else 'Content Updated'
            ev['source'] = row['entity_type']
            if row['notes'].startswith('version='):
                ev['version'] = row['notes'].split('=', 1)[1]
            ev['summary'] = f"{row['entity_type']} (audit #{row['id']})"
        # A state write has both a machine record and a human-readable item
        # event. Keep raw records in audit_log and show its paired event once.
        if normalized and row['action'] in ('STATUS_CHANGE', 'PUBLISH', 'RETIRE', 'SUPERSEDE', 'MARK_REVIEWED'):
            previous = normalized[-1]
            if (previous['source'] == 'item_event' and previous['actor_id'] == ev['actor_id']
                    and previous['version'] == ev['version']
                    and ((previous['from_status'], previous['to_status']) == (ev['from_status'], ev['to_status'])
                         or (row['action'] == 'MARK_REVIEWED' and previous['event_type'] == 'Marked Reviewed'))):
                continue
        normalized.append(ev)
        _debug(f"[timeline] appended event type={ev.get('event_type')} actor={ev.get('actor_id')} at={ev.get('timestamp')}")

    item_type = 'process' if entity_type == 'process' else 'asset'
    table = 'processes' if item_type == 'process' else 'knowledge_assets'
    version_row = c.execute(f'SELECT version FROM {table} WHERE id=?', (entity_id,)).fetchone()
    item_version = version_row[0] if version_row else None
    for rc in get_review_comments(item_type, entity_id, limit=100):
        normalized.append({
            'timestamp': rc.get('created_at'),
            'actor_id': rc.get('author_actor_id'),
            'actor_name': rc.get('author_name') or '',
            'event_type': 'Request Changes',
            'summary': 'Returned to draft with requested changes.',
            'details': rc.get('message') or '',
            'from_status': rc.get('from_status'),
            'to_status': rc.get('to_status'),
            'version': item_version,
            'source': 'review_comments',
        })

    if entity_type == 'knowledge_asset':
        frows = c.execute(
            '''
            SELECT ts, actor_id, helpful, COALESCE(notes,'')
              FROM ka_feedback
             WHERE asset_id=?
             ORDER BY datetime(ts) DESC
             LIMIT 100
            ''',
            (int(entity_id),),
        ).fetchall()
        for ts, actor_id, helpful, notes in frows:
            normalized.append({
                'timestamp': ts,
                'actor_id': actor_id,
                'actor_name': _fetch_actor_name(actor_id) or '',
                'event_type': 'Feedback Added',
                'summary': 'KA helpful feedback recorded.' if int(helpful or 0) == 1 else 'KA not-helpful feedback recorded.',
                'details': notes or '',
                'from_status': None,
                'to_status': None,
                'version': item_version,
                'source': 'ka_feedback',
            })

    normalized.sort(key=lambda e: (e.get('timestamp') or ''), reverse=True)
    _debug(f"[timeline] kind={entity_type} id={entity_id} events={len(normalized)}")
    return normalized


def _normalize_evidence_kind(entity_type):
    kind = (entity_type or '').strip().lower()
    if kind in ('process', 'p'):
        return 'Process', 'process'
    if kind in ('adr', 'sop', 'checklist', 'faq', 'aar'):
        return kind.upper(), 'knowledge_asset'
    if kind in ('ka', 'knowledge_asset', 'asset'):
        return 'KA', 'knowledge_asset'
    raise ValueError('Unsupported entity_type. Use Process or a knowledge asset type.')


def _actor_display(actor_id):
    if actor_id in (None, '', 0):
        return ''
    return _fetch_actor_name(actor_id) or f'Actor #{actor_id}'


def _access_group_name(group_id):
    if group_id in (None, '', 0):
        return 'None'
    c = get_connection().cursor()
    row = c.execute('SELECT name FROM access_groups WHERE id=?', (int(group_id),)).fetchone()
    return (row[0] if row else f'Group #{group_id}') or 'None'


def _effective_actor_for_visibility(actor_id):
    from policy.governance_policy import normalize_actor

    if actor_id is not None:
        return normalize_actor(actor_id, get_employee_role(actor_id), get_access_groups_for_actor(actor_id))
    all_groups = [gid for gid, _name in get_access_groups()]
    return normalize_actor(None, ROLES['ADMIN'], all_groups)


def _lineage_for_asset(asset_id, timeline=None):
    """Follow stored IDs in both directions, even outside the timeline's date window."""
    conn = get_connection()
    previous = conn.execute(
        'SELECT supersedes_asset_id FROM knowledge_assets WHERE id=?', (asset_id,)
    ).fetchone()
    children = conn.execute(
        'SELECT id, version, status FROM knowledge_assets WHERE supersedes_asset_id=? ORDER BY id DESC',
        (asset_id,),
    ).fetchall()
    return (previous[0] if previous else None), [
        {'id': row[0], 'version': row[1], 'status': row[2]} for row in children
    ]


def build_item_evidence(entity_type, entity_id, actor_id=None):
    kind, timeline_entity = _normalize_evidence_kind(entity_type)
    entity_id = int(entity_id)
    entity = get_process_by_id(entity_id) if kind == 'Process' else get_knowledge_asset(entity_id)
    if not entity:
        return None
    if timeline_entity == 'knowledge_asset':
        kind = entity['asset_type'].upper()

    from policy.governance_policy import can_actor_view_entity, evaluate_queue_membership, get_allowed_actions, normalize_entity

    actor = _effective_actor_for_visibility(actor_id)
    normalized_entity = normalize_entity(kind, entity)
    can_view, reason_view = can_actor_view_entity(actor, normalized_entity)
    if not can_view:
        raise PermissionError(reason_view)

    timeline = get_item_timeline(timeline_entity, entity_id, limit=400)
    review_comments = get_review_comments('process' if kind == 'Process' else 'asset', entity_id, limit=100)
    ka_feedback = []
    if kind == 'KA':
        c = get_connection().cursor()
        rows = c.execute(
            '''
            SELECT ts, actor_id, helpful, COALESCE(notes,'')
              FROM ka_feedback
             WHERE asset_id=?
             ORDER BY datetime(ts) DESC
             LIMIT 200
            ''',
            (entity_id,),
        ).fetchall()
        ka_feedback = [
            {
                'timestamp': r[0],
                'actor_id': r[1],
                'actor_name': _actor_display(r[1]),
                'helpful': bool(int(r[2] or 0)),
                'notes': r[3] or '',
            }
            for r in rows
        ]

    membership = evaluate_queue_membership(actor, normalized_entity)
    queue_hits = []
    queue_priority = (
        'Validation Queue',
        'Returned for Changes',
        'Overdue Reviews',
        'Review Calendar',
        'Awaiting Reviewer',
        'Awaiting Editor',
        'Governance Gap',
        'Stuck / Exceptions',
    )
    for queue_name in queue_priority:
        include, why = membership.get(queue_name, (False, ''))
        if include:
            queue_hits.append({'queue': _canonical_queue_name(queue_name), 'reason': why})
    current_queue = queue_hits[0] if queue_hits else None

    latest_action = timeline[0]['event_type'] if timeline else 'No recorded action'
    next_actor = _derive_next_actor_label(entity)

    allowed_actions = get_allowed_actions(actor, normalized_entity)
    actionable_actions = {
        action: payload
        for action, payload in allowed_actions.items()
        if action != 'view' and bool(payload[0])
    }

    c = get_connection().cursor()
    created_at = None
    created_row = c.execute(
        "SELECT ts, actor_id, actor_name FROM audit_log WHERE entity_type=? AND entity_id=? AND action='CREATE' ORDER BY datetime(ts) ASC, id ASC LIMIT 1",
        (timeline_entity, entity_id),
    ).fetchone()
    if created_row:
        created_at = created_row[0]

    latest = timeline[0] if timeline else {}
    updated_at = latest.get('timestamp')

    previous_version = None
    superseded_by = None
    successor_ids = []
    lineage_note = ''
    if kind == 'Process':
        previous_version = entity.get('supersedes_process_id')
        children = c.execute(
            'SELECT id, status FROM processes WHERE supersedes_process_id=? ORDER BY id DESC', (entity_id,)
        ).fetchall()
        successor_ids = [r[0] for r in children]
        superseded_by = next((r[0] for r in children if r[1] in ('Published', 'Retired', 'Superseded')), None)
        if previous_version:
            lineage_note = f'Derived from Process #{previous_version}.'
    else:
        previous_version, next_rows = _lineage_for_asset(entity_id, timeline)
        successor_ids = [r['id'] for r in next_rows]
        superseded_by = next((r['id'] for r in next_rows
                              if r['status'] in ('Published', 'Retired', 'Superseded')), None)
        if previous_version:
            lineage_note = f'Derived from Asset #{previous_version}.'

    snapshot = {
        'status': normalize_status(entity.get('status')),
        'owner': _actor_display(entity.get('owner_actor_id')),
        'validator': _actor_display(entity.get('validator_actor_id')),
        'effective_date': entity.get('effective_date') or '',
        'next_review_date': entity.get('next_review_date') or '',
        'latest_action': latest_action,
        'acts_next': next_actor,
        'is_actionable_by_current_actor': bool(actionable_actions),
        'not_actionable_reason': '' if actionable_actions else 'No workflow action is available for your role at this stage.',
    }

    evidence = {
        'identity': {
            'type': kind,
            'id': entity_id,
            'title': entity.get('name') if kind == 'Process' else entity.get('title'),
            'version': entity.get('version') or 'v1.0',
            'status': normalize_status(entity.get('status')),
        },
        'governance_snapshot': snapshot,
        'ownership': {
            'owner': _actor_display(entity.get('owner_actor_id')),
            'validator': _actor_display(entity.get('validator_actor_id')),
            'periodic_reviewer': _actor_display(entity.get('validator_actor_id')),
            'created_by': (created_row[2] or _actor_display(created_row[1])) if created_row else '',
            'last_updated_by': latest.get('actor_name') or _actor_display(latest.get('actor_id')),
        },
        'dates': {
            'created_at': created_at,
            'updated_at': updated_at,
            'effective_date': entity.get('effective_date'),
            'next_review_date': entity.get('next_review_date'),
            'last_reviewed_at': entity.get('last_reviewed_at'),
            'approved_published_at': entity.get('approved_at'),
        },
        'classification': {
            'classification': entity.get('classification') or 'Internal',
            'access_group': _access_group_name(entity.get('access_group_id')),
            'visibility_summary': reason_view,
        },
        'current_position': {
                'queue': current_queue['queue'] if current_queue else 'None',
                'reason': current_queue['reason'] if current_queue else 'This item is not currently waiting in an active governance queue.',
                'acts_next': next_actor,
                'latest_governance_action': latest_action,
                'available_actions': allowed_actions,
                'actionable_actions': actionable_actions,
            },
        'timeline': timeline,
        'review_feedback': {
            'request_changes_history': review_comments,
            'ka_feedback': ka_feedback,
            'pending_feedback_state': bool(int(entity.get('has_pending_feedback') or 0)),
            'latest_feedback_message': entity.get('last_feedback_message') or '',
        },
        'version_lineage': {
            'previous_version': previous_version,
            'superseded_by': superseded_by,
            'successor_ids': successor_ids,
            'derived_from': previous_version,
            'lineage_note': lineage_note,
        },
    }
    _debug(f"[evidence] build kind={kind} id={entity_id} events={len(timeline)} feedback={len(review_comments) + len(ka_feedback)} queue_state={evidence['current_position']['queue']}")
    return evidence


def export_item_evidence(entity_type, entity_id, output_path, actor_id=None, format='markdown'):
    evidence = build_item_evidence(entity_type, entity_id, actor_id=actor_id)
    fmt = (format or 'markdown').strip().lower()
    if fmt not in ('markdown', 'md', 'html'):
        raise ValueError('Supported formats: markdown, html')
    lines = []
    lines.append(f"# Evidence Sheet — {evidence['identity']['type']} #{evidence['identity']['id']}")
    lines.append('')
    lines.append('## Current Governance Snapshot')
    for k, v in evidence['governance_snapshot'].items():
        lines.append(f"- **{k.replace('_', ' ').title()}**: {v if v not in (None, '') else '—'}")
    lines.append('')
    lines.append('## Identity')
    for k, v in evidence['identity'].items():
        lines.append(f"- **{k.title()}**: {v if v not in (None, '') else '—'}")
    lines.append('')
    lines.append('## Timeline / History')
    for ev in evidence['timeline']:
        lines.append(f"- {ev.get('timestamp') or '—'} | {ev.get('event_type') or '—'} | {ev.get('actor_name') or 'Unknown'} | {ev.get('summary') or ''}")
        if ev.get('details'):
            lines.append(f"  - Notes: {ev.get('details')}")
    lines.append('')
    lines.append('## Review / Feedback Evidence')
    for rc in evidence['review_feedback']['request_changes_history']:
        lines.append(f"- {rc.get('created_at') or '—'} | {rc.get('author_name') or 'Unknown'} | {rc.get('from_status')} -> {rc.get('to_status')} | {rc.get('message')}")
    for fb in evidence['review_feedback']['ka_feedback']:
        lines.append(f"- {fb.get('timestamp') or '—'} | {'Helpful' if fb.get('helpful') else 'Not Helpful'} | {fb.get('actor_name') or 'Unknown'} | {fb.get('notes')}")
    lines.append('')
    lines.append('## Version Lineage')
    for k, v in evidence['version_lineage'].items():
        lines.append(f"- **{k.replace('_', ' ').title()}**: {v if v not in (None, '') else '—'}")

    payload = '\n'.join(lines)
    if fmt == 'html':
        payload = '<html><body><pre>' + payload.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;') + '</pre></body></html>'
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(payload)
    _debug(f"[evidence] export kind={evidence['identity']['type']} id={entity_id} format={fmt}")
    return output_path


def build_queue_evidence_rows(queue_type, actor_id=None, limit=2000):
    queue_key = (queue_type or '').strip().lower()
    key_map = {
        'validation queue': 'Validation Queue',
        'review calendar': 'Review Calendar',
        'overdue reviews': 'Overdue Reviews',
        'returned for changes': 'Returned for Changes',
        'stuck / exception items': 'Stuck / Exception',
    }
    if queue_key not in key_map:
        raise ValueError('Unsupported queue_type.')
    actor = _effective_actor_for_visibility(actor_id)
    from policy.governance_policy import can_actor_view_entity, evaluate_queue_membership, normalize_entity

    rows = []
    for raw in _my_work_candidates(limit=limit):
        kind = raw.get('entity_kind') or 'Process'
        entity = normalize_entity(kind, raw)
        can_view, _ = can_actor_view_entity(actor, entity)
        if not can_view:
            continue
        membership = evaluate_queue_membership(actor, entity)
        include, reason = membership.get(key_map[queue_key], (False, ''))
        if queue_key == 'review calendar':
            include = normalize_status(raw.get('status')) == 'Published' and bool((raw.get('next_review_date') or '').strip())
            reason = 'Published periodic review item.' if include else reason
        if queue_key == 'stuck / exception items':
            age_days = 0
            ts = (raw.get('updated_at') or '').replace('T', ' ').split('.')[0]
            if ts:
                try:
                    dt = datetime.strptime(ts, '%Y-%m-%d %H:%M:%S')
                    age_days = (utc_now() - dt).days
                except Exception:
                    age_days = 0
            include = normalize_status(raw.get('status')) == 'Under Review' and age_days >= 14
            reason = 'Under Review item appears stuck (>=14 days).' if include else 'Not stuck.'
        if not include:
            continue
        rows.append({
            'type': kind,
            'id': raw.get('id'),
            'title': raw.get('title') or raw.get('name') or '',
            'status': normalize_status(raw.get('status')),
            'owner': _actor_display(raw.get('owner_actor_id')),
            'validator': _actor_display(raw.get('validator_actor_id')),
            'why_this_is_here': reason,
            'who_acts_next': _derive_next_actor_label(raw),
            'due_date': raw.get('next_review_date') or '',
            'key_blocker_reason': reason,
        })
    _debug(f"[evidence] queue_export type={key_map[queue_key]} rows={len(rows)}")
    return rows


def export_queue_evidence(queue_type, output_path, actor_id=None):
    rows = build_queue_evidence_rows(queue_type, actor_id=actor_id)
    headers = ['type', 'id', 'title', 'status', 'owner', 'validator', 'why_this_is_here', 'who_acts_next', 'due_date', 'key_blocker_reason']
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return output_path


def build_governance_compliance_snapshot(actor_id=None, stale_draft_days=30, under_review_days=14):
    actor = _effective_actor_for_visibility(actor_id)
    from policy.governance_policy import can_actor_view_entity, normalize_entity

    visible = []
    for raw in _my_work_candidates(limit=5000):
        kind = raw.get('entity_kind') or 'Process'
        entity = normalize_entity(kind, raw)
        can_view, _ = can_actor_view_entity(actor, entity)
        if can_view:
            visible.append(raw)

    today = utc_now()
    published = sum(1 for r in visible if normalize_status(r.get('status')) == 'Published')
    overdue = 0
    missing_validator = 0
    missing_next_review = 0
    returned = 0
    stale_draft = 0
    old_under_review = 0
    for r in visible:
        status = normalize_status(r.get('status'))
        if not r.get('validator_actor_id'):
            missing_validator += 1
        if status == 'Published' and not (r.get('next_review_date') or '').strip():
            missing_next_review += 1
        if status == 'Draft' and int(r.get('has_pending_feedback') or 0) == 1:
            returned += 1
        ts = (r.get('updated_at') or '').replace('T', ' ').split('.')[0]
        age_days = 0
        if ts:
            try:
                age_days = (today - datetime.strptime(ts, '%Y-%m-%d %H:%M:%S')).days
            except Exception:
                age_days = 0
        if status == 'Draft' and age_days >= int(stale_draft_days):
            stale_draft += 1
        if status == 'Under Review' and age_days >= int(under_review_days):
            old_under_review += 1
        due = _parse_iso_date(r.get('next_review_date'))
        if status == 'Published' and due is not None and due < date.today():
            overdue += 1

    c = get_connection().cursor()
    reviewed_recent = c.execute(
        "SELECT COUNT(*) FROM audit_log WHERE action='ITEM_EVENT' AND notes LIKE '%Marked Reviewed%' AND ts >= datetime('now','-90 days')"
    ).fetchone()[0]

    denom = max(published, 1)
    snapshot = {
        'total_published_items': published,
        'overdue_reviews_count': overdue,
        'missing_validator_count': missing_validator,
        'missing_next_review_date_count': missing_next_review,
        'returned_for_changes_count': returned,
        'stale_draft_count': stale_draft,
        'under_review_older_than_threshold_count': old_under_review,
        'review_completion_count_90d': reviewed_recent,
        'review_completion_rate_90d': round((reviewed_recent / denom) * 100, 2),
    }
    return snapshot


def export_governance_compliance_snapshot(output_path, actor_id=None):
    snap = build_governance_compliance_snapshot(actor_id=actor_id)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('# Governance Compliance Snapshot\n\n')
        for k, v in snap.items():
            f.write(f'- **{k.replace("_", " ").title()}**: {v}\n')
    return output_path



def fetch_item_timeline(entity_type, entity_id, limit=400):
    return get_item_timeline(entity_type, entity_id, limit=limit)


def fetch_item_evidence(entity_type, entity_id, actor_id=None):
    return build_item_evidence(entity_type, entity_id, actor_id=actor_id)


def write_item_evidence(entity_type, entity_id, output_path, actor_id=None, format='markdown'):
    return export_item_evidence(entity_type, entity_id, output_path, actor_id=actor_id, format=format)


def write_queue_evidence(queue_type, output_path, actor_id=None):
    return export_queue_evidence(queue_type, output_path, actor_id=actor_id)


def fetch_governance_snapshot(actor_id=None, stale_draft_days=30, under_review_days=14):
    return build_governance_compliance_snapshot(actor_id=actor_id, stale_draft_days=stale_draft_days, under_review_days=under_review_days)


def write_governance_snapshot(output_path, actor_id=None):
    return export_governance_compliance_snapshot(output_path, actor_id=actor_id)


def build_strategy_evidence(strategy_id):
    strategy = get_strategy(strategy_id)
    if not strategy:
        return None
    return {
        'strategy': strategy,
        'objectives': list_strategy_objectives(strategy_id),
        'priority_domains': list_strategy_domains(strategy_id),
        'feedback_strategy_candidates': list_strategy_candidates(strategy_id=strategy_id),
        'roadmap_items': list_strategy_roadmap_items(strategy_id),
        'kpi_targets': list_strategy_kpi_targets(strategy_id),
        'review_log': list_strategy_review_log(strategy_id),
        'generated_at': utc_now().isoformat(timespec='seconds'),
    }


def _load_audit_events_for(entity_type, entity_id, limit=200):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT ts, action, actor_id, COALESCE(actor_name,''), COALESCE(notes,'')
          FROM audit_log
         WHERE entity_type=? AND entity_id=?
         ORDER BY datetime(ts) DESC, id DESC
         LIMIT ?
        ''',
        (entity_type, int(entity_id), int(limit)),
    ).fetchall()
    return [
        {'timestamp': r[0], 'action': r[1], 'actor_id': r[2], 'actor_name': r[3], 'notes': r[4]}
        for r in rows
    ]


def build_feedback_promotion_dossier(feedback_entry_id=None, promotion_id=None):
    if not feedback_entry_id and not promotion_id:
        raise ValueError('feedback_entry_id or promotion_id is required')
    promotion = get_feedback_promotion(promotion_id) if promotion_id else None
    if promotion and not feedback_entry_id:
        feedback_entry_id = promotion.get('feedback_entry_id')
    feedback_rows = list_feedback_entries(limit=500)
    feedback = next((x for x in feedback_rows if int(x.get('id')) == int(feedback_entry_id)), None) if feedback_entry_id else None
    if not feedback:
        return None
    promotions = list_feedback_promotions(feedback_entry_id=int(feedback['id']), include_feedback=True, limit=500)
    if promotion_id:
        promotions = [p for p in promotions if int(p.get('id')) == int(promotion_id)]
    linked_targets = []
    for p in promotions:
        target = {
            'promotion_id': p.get('id'),
            'promotion_type': p.get('promotion_type'),
            'promotion_status': p.get('status'),
            'rationale': p.get('rationale'),
            'decision': {'decided_at': p.get('decided_at'), 'closed_at': p.get('closed_at'), 'notes': p.get('notes')},
            'linked_entity_type': p.get('linked_entity_type'),
            'linked_entity_id': p.get('linked_entity_id'),
        }
        if p.get('linked_entity_type') == 'km_audit_input' and p.get('linked_entity_id'):
            target['audit_input'] = get_audit_input(p.get('linked_entity_id'))
        elif p.get('linked_entity_type') == 'km_strategy_candidate' and p.get('linked_entity_id'):
            cands = list_strategy_candidates(limit=500)
            target['strategy_candidate'] = next((x for x in cands if int(x.get('id')) == int(p.get('linked_entity_id'))), None)
        elif p.get('linked_entity_type') == 'km_improvement_action' and p.get('linked_entity_id'):
            acts = list_improvement_actions(limit=500, include_feedback=True)
            target['improvement_action'] = next((x for x in acts if int(x.get('id')) == int(p.get('linked_entity_id'))), None)
        target['events'] = _load_audit_events_for('km_feedback_promotion', p.get('id'), limit=100)
        linked_targets.append(target)

    return {
        'generated_at': utc_now().isoformat(timespec='seconds'),
        'feedback': feedback,
        'status_snapshot': {
            'feedback_status': feedback.get('status'),
            'promotion_count': len(promotions),
            'audit_inputs_linked': len([t for t in linked_targets if t.get('audit_input')]),
            'strategy_candidates_linked': len([t for t in linked_targets if t.get('strategy_candidate')]),
            'improvement_actions_linked': len([t for t in linked_targets if t.get('improvement_action')]),
        },
        'promotions': linked_targets,
        'audit_inputs_for_feedback': [x for x in list_audit_inputs(limit=300) if int(x.get('feedback_entry_id')) == int(feedback['id'])],
        'timeline': _load_audit_events_for('km_feedback_entry', feedback.get('id'), limit=120),
    }


def build_unified_governance_snapshot(actor_id=None):
    governance = build_governance_compliance_snapshot(actor_id=actor_id)
    active_strategy = get_active_strategy()
    promo_metrics = get_feedback_promotion_metrics_snapshot()
    sharing_metrics = get_sharing_metrics_snapshot(actor_id=actor_id)
    c = get_connection().cursor()
    published_processes = c.execute("SELECT COUNT(*) FROM processes WHERE status='Published'").fetchone()[0]
    published_assets = c.execute("SELECT COUNT(*) FROM knowledge_assets WHERE status='Published'").fetchone()[0]
    recent_decisions = c.execute(
        """
        SELECT ts, entity_type, entity_id, action, COALESCE(notes,'')
          FROM audit_log
         WHERE action IN ('STATUS','CREATE','ITEM_EVENT')
         ORDER BY datetime(ts) DESC, id DESC
         LIMIT 15
        """
    ).fetchall()
    return {
        'generated_at': utc_now().isoformat(timespec='seconds'),
        'active_strategy': active_strategy,
        'governance_compliance': governance,
        'sharing_culture': sharing_metrics,
        'promotion_metrics': promo_metrics,
        'published_counts': {'processes': published_processes, 'knowledge_assets': published_assets},
        'recent_governance_events': [{'timestamp': r[0], 'entity_type': r[1], 'entity_id': r[2], 'action': r[3], 'notes': r[4]} for r in recent_decisions],
    }


def build_framework_implementation_summary(actor_id=None):
    unified = build_unified_governance_snapshot(actor_id=actor_id)
    active_strategy = unified.get('active_strategy') or {}
    return {
        'generated_at': unified['generated_at'],
        'strategy': {
            'active_strategy_id': active_strategy.get('id'),
            'status': active_strategy.get('status'),
            'review_date': active_strategy.get('next_review_date'),
            'objective_count': len(list_strategy_objectives(active_strategy.get('id'))) if active_strategy.get('id') else 0,
        },
        'capture_repository': unified.get('published_counts'),
        'sharing_culture': unified.get('sharing_culture'),
        'audit_improvement_loop': {
            'promotion_metrics': unified.get('promotion_metrics'),
            'audit_input_count': len(list_audit_inputs(limit=500)),
            'improvement_action_count': len(list_improvement_actions(limit=500)),
        },
        'evidence_traceability': unified.get('governance_compliance'),
        'kpi_summary': {
            'review_completion_rate_90d': unified.get('governance_compliance', {}).get('review_completion_rate_90d'),
            'feedback_to_strategy_incorporated': unified.get('promotion_metrics', {}).get('feedback_to_strategy_incorporated'),
        },
    }


def write_strategy_evidence(strategy_id, output_path):
    payload = build_strategy_evidence(strategy_id)
    if not payload:
        return None
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    return str(out)


def write_feedback_promotion_dossier(output_path, feedback_entry_id=None, promotion_id=None):
    payload = build_feedback_promotion_dossier(feedback_entry_id=feedback_entry_id, promotion_id=promotion_id)
    if not payload:
        return None
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    return str(out)


def write_unified_governance_snapshot(output_path, actor_id=None):
    payload = build_unified_governance_snapshot(actor_id=actor_id)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    return str(out)


def write_framework_implementation_summary(output_path, actor_id=None):
    payload = build_framework_implementation_summary(actor_id=actor_id)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding='utf-8')
    return str(out)
