"""Review the consequences of a procedure change without rewriting the past.

The application stores an asset's original process ID. Revision and retirement
raise separate, durable review tasks. Calendar dates retain their periodic meaning.
"""
from __future__ import annotations

import hashlib
import json

# These are current domain references. We keep audit and search history even
# when an unrelated, otherwise empty draft is discarded.
_REFERENCES = (
    ('knowledge_assets', 'process_id'),
    ('processes', 'supersedes_process_id'),
    ('km_strategy_domains', 'process_id'),
    ('km_contribution_routines', 'linked_process_id'),
    ('km_community_groups', 'linked_process_id'),
    ('km_improvement_actions', 'linked_process_id'),
    ('km_audit_knowledge_map', 'process_id'),
    ('km_audit_risk_register', 'linked_process_id'),
    ('process_impact_reviews', 'source_process_id'),
    ('process_impact_reviews', 'target_process_id'),
)


def _linked_sql(expression):
    return ' OR '.join(
        f'EXISTS (SELECT 1 FROM {table} AS ref WHERE ref.{column} = {expression})'
        for table, column in _REFERENCES
    )


def migrate_process_impact(conn):
    """Add constraints without rebuilding any of the original SQLite tables.

    SQLite FK enforcement is connection-specific. Use triggers for the existing
    asset column so every connection enforces the same rule. Legacy dangling
    references stay visible in Knowledge Audit until explicitly corrected.
    """
    conn.executescript(f"""
        CREATE TABLE IF NOT EXISTS process_impact_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_process_id INTEGER NOT NULL REFERENCES processes(id),
            target_process_id INTEGER REFERENCES processes(id),
            asset_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending'
                CHECK (status IN ('Pending', 'Revision required', 'Reviewed')),
            resolution TEXT,
            reason TEXT,
            created_at TEXT NOT NULL,
            created_by INTEGER,
            reviewed_at TEXT,
            reviewed_by INTEGER,
            CHECK (source_process_id IS NOT target_process_id)
        );
        CREATE UNIQUE INDEX IF NOT EXISTS uq_process_impact_change
          ON process_impact_reviews(source_process_id, COALESCE(target_process_id,0), asset_id);
        CREATE INDEX IF NOT EXISTS idx_process_impact_asset
          ON process_impact_reviews(asset_id, status);
        CREATE INDEX IF NOT EXISTS idx_process_supersedes
          ON processes(supersedes_process_id);
        CREATE INDEX IF NOT EXISTS idx_knowledge_asset_process
          ON knowledge_assets(process_id);

        CREATE TRIGGER IF NOT EXISTS protect_process_references
        BEFORE DELETE ON processes
        WHEN OLD.status <> 'Draft'
          OR EXISTS (SELECT 1 FROM tasks WHERE process_id = OLD.id)
          OR {_linked_sql('OLD.id')}
        BEGIN
          SELECT RAISE(ABORT, 'Only unreferenced draft processes can be deleted');
        END;

        CREATE TRIGGER IF NOT EXISTS validate_asset_process_insert
        BEFORE INSERT ON knowledge_assets
        WHEN NEW.process_id IS NOT NULL
          AND NOT EXISTS (SELECT 1 FROM processes WHERE id = NEW.process_id)
        BEGIN
          SELECT RAISE(ABORT, 'Linked process does not exist');
        END;

        CREATE TRIGGER IF NOT EXISTS validate_asset_process_update
        BEFORE UPDATE OF process_id ON knowledge_assets
        WHEN NEW.process_id IS NOT NULL AND NEW.process_id IS NOT OLD.process_id
          AND NOT EXISTS (SELECT 1 FROM processes WHERE id = NEW.process_id)
        BEGIN
          SELECT RAISE(ABORT, 'Linked process does not exist');
        END;

        CREATE TRIGGER IF NOT EXISTS protect_open_impact
        BEFORE DELETE ON knowledge_assets
        WHEN EXISTS (
          SELECT 1 FROM process_impact_reviews
           WHERE asset_id = OLD.id AND status <> 'Reviewed'
        )
        BEGIN
          SELECT RAISE(ABORT, 'Asset has an open process impact review');
        END;
    """)

    # Additive migration. v1.1.0 decisions are kept as recorded, never promoted
    # retroactively to evidence-backed verifications.
    columns = {r[1] for r in conn.execute('PRAGMA table_info(process_impact_reviews)')}
    with conn:
        for name, sql_type in (
            ('request_reason', 'TEXT'), ('request_digest', 'TEXT'),
            ('corrected_asset_id', 'INTEGER'), ('corrected_version', 'TEXT'),
            ('publication_audit_id', 'INTEGER'), ('request_after_id', 'INTEGER'),
        ):
            if name not in columns:
                conn.execute(f'ALTER TABLE process_impact_reviews ADD COLUMN {name} {sql_type}')
        # Capture only the identifiers needed for a tombstone. A later change
        # of title or assignment must not be inferred from the opening event.
        conn.execute("""CREATE TABLE IF NOT EXISTS impact_deleted_assets (
            asset_id INTEGER PRIMARY KEY, asset_type TEXT, version TEXT,
            validator_actor_id INTEGER, classification TEXT, access_group_id INTEGER
        )""")
        conn.execute("""CREATE TRIGGER IF NOT EXISTS remember_closed_impact
            BEFORE DELETE ON knowledge_assets
            WHEN EXISTS (SELECT 1 FROM process_impact_reviews
                         WHERE asset_id=OLD.id AND status='Reviewed')
            BEGIN
                INSERT OR REPLACE INTO impact_deleted_assets
                    VALUES (OLD.id, OLD.asset_type, OLD.version, OLD.validator_actor_id,
                            OLD.classification, OLD.access_group_id);
            END""")
        # For pre-upgrade outstanding requests, require an edit relative
        # to the original asset at migration. Never assume a change occurred.
        pending = conn.execute("""SELECT r.id, a.id, a.asset_type
            FROM process_impact_reviews r JOIN knowledge_assets a ON a.id=r.asset_id
            WHERE r.status='Revision required' AND (r.request_digest IS NULL OR r.request_after_id IS NULL)""").fetchall()
        for review_id, asset_id, kind in pending:
            digest, _ = _content_signature(conn, asset_id, kind)
            conn.execute("""UPDATE process_impact_reviews
                SET request_digest=?, request_reason=reason,
                    request_after_id=(SELECT COALESCE(MAX(id),0) FROM audit_log)
                WHERE id=?""", (digest, review_id))


def process_is_referenced(process_id):
    import database as db
    query = 'SELECT ' + _linked_sql(':pid')
    return bool(db.get_connection().execute(query, {'pid': process_id}).fetchone()[0])


def asset_has_open_impact(asset_id):
    import database as db
    return bool(db.get_connection().execute(
        "SELECT 1 FROM process_impact_reviews WHERE asset_id=? AND status <> 'Reviewed' LIMIT 1",
        (asset_id,),
    ).fetchone())


def enqueue_impacts(source_id, target_id, actor_id, timestamp):
    """Run inside the same transaction as publication or retirement."""
    import database as db
    conn = db.get_connection()
    rows = conn.execute(
        """SELECT id, version FROM knowledge_assets
            WHERE process_id=? AND status IN ('Published','Under Review','Draft')
            ORDER BY id""", (source_id,),
    ).fetchall()
    for asset_id, version in rows:
        cursor = conn.execute(
            """INSERT INTO process_impact_reviews
                  (source_process_id,target_process_id,asset_id,created_at,created_by)
               VALUES (?,?,?,?,?) ON CONFLICT DO NOTHING""",
            (source_id, target_id, asset_id, timestamp, actor_id),
        )
        if cursor.rowcount:
            impact = _get_review(cursor.lastrowid)
            db.log_audit(actor_id, 'IMPACT_OPENED', 'process_impact', impact['id'],
                         None, impact, context='Process impact', commit=False)
            db.record_item_event(
                'knowledge_asset', asset_id, actor_id, 'Impact Review Requested',
                summary='Procedure revised.' if target_id else 'Procedure retired.',
                details=f"impact_id={impact['id']}", version=version,
                context='Process impact', timestamp=timestamp, commit=False,
            )


def _get_review(review_id):
    import database as db
    c = db.get_connection().execute('SELECT * FROM process_impact_reviews WHERE id=?', (review_id,))
    return db._row_to_dict(c, c.fetchone())


def _content_signature(conn, asset_id, kind):
    """Compare typed values only. Empty strings, nulls and spacing are equivalent."""
    from data.search_terms import ASSET_FIELDS
    table = kind.lower() + '_content'
    if table not in ASSET_FIELDS:
        return None, False
    fields = ASSET_FIELDS[table].split()
    names = ', '.join(f'"{field}"' for field in fields)
    raw = conn.execute(f'SELECT {names} FROM {table} WHERE asset_id=?', (asset_id,)).fetchone()
    values = [' '.join((value or '').split()) for value in (raw or [''] * len(fields))]
    return hashlib.sha256(json.dumps(values).encode()).hexdigest(), any(values)


def _deleted_metadata(conn, asset_id):
    """Return a sparse marker for history, including drafts removed in v1.1.0."""
    fields = ('asset_type', 'version', 'validator_actor_id', 'classification', 'access_group_id')
    row = conn.execute('''SELECT asset_type, version, validator_actor_id, classification,
                                access_group_id FROM impact_deleted_assets WHERE asset_id=?''',
                       (asset_id,)).fetchone()
    if row:
        data = dict(zip(fields, row))
    else:
        prior = conn.execute("""SELECT before_json FROM audit_log WHERE entity_type='knowledge_asset'
            AND entity_id=? AND action='DELETE' ORDER BY id DESC LIMIT 1""", (asset_id,)).fetchone()
        try:
            previous = json.loads(prior[0]) if prior else {}
        except (TypeError, ValueError):
            previous = {}
        data = {key: previous.get(key) for key in fields} if isinstance(previous, dict) else {}
    return dict(data, id=asset_id, title='', deleted=True)


def _published_correction(row, actor_id, role):
    """Find one unambiguous approval after the request, with a substantive typed edit.

    A draft may be corrected in place. A published asset needs a descendant.
    Withdrawal without replacement requires explicitly removing the obsolete link.
    A human still checks whether the new wording satisfies the request.
    """
    import database as db
    from governance import can_view_asset

    conn = db.get_connection()
    # Monotonic audit IDs distinguish edits within the same clock second.
    request = row['request_after_id']
    if request is None or not row['request_digest']:
        return None
    ids = conn.execute("""WITH RECURSIVE lineage(id) AS (
        SELECT ? UNION SELECT a.id FROM knowledge_assets a
        JOIN lineage l ON a.supersedes_asset_id=l.id
    ) SELECT a.id FROM knowledge_assets a JOIN lineage l ON l.id=a.id
       WHERE a.status='Published' LIMIT 2""", (row['asset_id'],)).fetchall()
    if len(ids) != 1:
        return None
    candidate = db._get_asset_row(ids[0][0])
    if (not candidate or candidate['asset_type'] != row['asset']['asset_type']
            or candidate['process_id'] != row['target_process_id']
            or not can_view_asset(candidate, actor_id, role)[0]):
        return None
    digest, populated = _content_signature(conn, candidate['id'], candidate['asset_type'])
    if not populated or digest == row['request_digest']:
        return None
    # An updated link or a clone alone is insufficient. Confirm the content
    # write preceded approval, with no subsequent edits to the published text.
    table = db._ASSET_CONTENT_TABLES[candidate['asset_type']]
    edit, approval = conn.execute("""
        SELECT MAX(CASE WHEN entity_type=? AND action='UPDATE' THEN id END),
               MAX(CASE WHEN entity_type='knowledge_asset' AND action='PUBLISH' THEN id END)
        FROM audit_log WHERE entity_id=? AND id>?""", (table, candidate['id'], request)).fetchone()
    if not edit or not approval or edit >= approval:
        return None
    try:
        snapshot = json.loads(conn.execute(
            'SELECT after_json FROM audit_log WHERE id=?', (approval,)
        ).fetchone()[0])
    except (TypeError, ValueError):
        return None
    # Re-linking the record after publication is not an approved correction.
    if not isinstance(snapshot, dict) or any(snapshot.get(k) != candidate[k]
            for k in ('id', 'asset_type', 'version', 'status', 'process_id')):
        return None
    return dict(id=candidate['id'], version=candidate['version'], publication_audit_id=approval)


def _visible_review(row, actor_id):
    """Owners receive only actionable requests. Review and approval remain separate."""
    import database as db
    from governance import can_view_asset, can_view_process
    role = db.normalize_role((db._get_actor_row(actor_id) or {}).get('role'))
    if not row or role not in ('Admin', 'Reviewer', 'Editor'):
        return None
    asset = db._get_asset_row(row['asset_id'])
    if not asset and row['status'] == 'Reviewed':
        asset = _deleted_metadata(db.get_connection(), row['asset_id'])
    if not asset or not can_view_asset(asset, actor_id, role)[0]:
        return None
    if role == 'Reviewer' and asset.get('validator_actor_id') != actor_id:
        return None
    if role == 'Editor' and (row['status'] != 'Revision required'
                             or asset.get('owner_actor_id') != actor_id):
        return None
    source = db.get_process_by_id(row['source_process_id'])
    target = db.get_process_by_id(row['target_process_id']) if row['target_process_id'] else None
    for process in ([source, target] if row['target_process_id'] else [source]):
        if not process or not can_view_process(process, actor_id, role)[0]:
            return None
    item = dict(row, source=source, target=target, asset=asset, correction=None)
    if row['status'] == 'Revision required':
        item['correction'] = _published_correction(item, actor_id, role)
    elif row['corrected_asset_id']:
        correction = db._get_asset_row(row['corrected_asset_id'])
        if not correction or not can_view_asset(correction, actor_id, role)[0]:
            return None
        item['correction'] = dict(id=correction['id'], version=row['corrected_version'],
                                  publication_audit_id=row['publication_audit_id'])
    return item


def list_impact_reviews(actor_id, *, include_reviewed=False):
    """Return assigned reviews or, for an Editor, the owner's correction inbox."""
    import database as db
    where = '' if include_reviewed else "WHERE status <> 'Reviewed'"
    rows = db.get_connection().execute(
        f"SELECT * FROM process_impact_reviews {where} ORDER BY status='Reviewed', id"
    )
    return [item for row in rows if (item := _visible_review(db._row_to_dict(rows, row), actor_id))]


def assess_impact(review_id, actor_id, decision, reason, *, corrected_asset_id=None):
    """Recheck the assignment and evidence under the same lock as the decision."""
    import database as db
    if decision not in ('Keep historical link', 'Revision required', 'Revision verified'):
        raise ValueError('Invalid impact decision')
    reason = (reason or '').strip()
    if not reason:
        raise ValueError('A justification is required')
    if decision != 'Revision verified' and corrected_asset_id is not None:
        raise ValueError('Evidence belongs to a verification')
    conn = db.get_connection()
    with conn:
        if not conn.in_transaction:
            conn.execute('BEGIN IMMEDIATE')
        before = _get_review(review_id)
        item = _visible_review(before, actor_id)
        if not item or db.get_employee_role(actor_id) not in ('Reviewer', 'Admin'):
            raise PermissionError('This review is not assigned to you or is inaccessible')
        if before['status'] == 'Reviewed':
            raise ValueError('This impact review has already been completed')
        if decision == 'Revision verified' and before['status'] != 'Revision required':
            raise ValueError('No revision was requested')
        if decision == 'Revision required' and before['status'] == 'Revision required':
            raise ValueError('This revision is already pending')

        evidence = {}
        request_reason = before['request_reason']
        request_after_id = before['request_after_id']
        digest = before['request_digest']
        if decision == 'Revision required':
            request_reason = reason
            request_after_id = conn.execute('SELECT COALESCE(MAX(id),0) FROM audit_log').fetchone()[0]
            digest, _ = _content_signature(conn, item['asset_id'], item['asset']['asset_type'])
        elif decision == 'Revision verified':
            evidence = item['correction']
            if not evidence or corrected_asset_id != evidence['id']:
                raise ValueError('Select an approved, changed version with the required procedure link')
        state = 'Revision required' if decision == 'Revision required' else 'Reviewed'
        conn.execute(
            """UPDATE process_impact_reviews
                  SET status=?,resolution=?,reason=?,reviewed_by=?,reviewed_at=CURRENT_TIMESTAMP,
                      request_reason=?,request_digest=?,request_after_id=?,corrected_asset_id=?,corrected_version=?,
                      publication_audit_id=? WHERE id=?""",
            (state, decision, reason, actor_id, request_reason, digest, request_after_id, evidence.get('id'),
             evidence.get('version'), evidence.get('publication_audit_id'), review_id),
        )
        after = _get_review(review_id)
        db.log_audit(actor_id, 'IMPACT_ASSESSED', 'process_impact', review_id, before, after,
                     context='Process impact', commit=False)
        # Only authorised parties see free-text instructions in the inbox.
        details = f'impact_id={review_id}'
        if evidence:
            details += f", corrected_asset_id={evidence['id']}, version={evidence['version']}"
        db.record_item_event(
            'knowledge_asset', item['asset_id'], actor_id, 'Impact Review Assessed',
            summary=decision, details=details,
            version=item['asset']['version'], context='Process impact', commit=False,
        )
        return after
