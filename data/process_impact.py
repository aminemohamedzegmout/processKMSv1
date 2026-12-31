"""Review the consequences of a procedure change without rewriting the past.

The application stores an asset's original process ID. Revision and retirement
raise separate, durable review tasks. Calendar dates retain their periodic meaning.
"""
from __future__ import annotations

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


def _visible_review(row, actor_id):
    """Reviewers need the current assignment and access to all linked records."""
    import database as db
    from governance import can_view_asset, can_view_process
    role = db.normalize_role((db._get_actor_row(actor_id) or {}).get('role'))
    if not row or role not in ('Admin', 'Reviewer'):
        return None
    asset = db._get_asset_row(row['asset_id'])
    if not asset or (role != 'Admin' and asset['validator_actor_id'] != actor_id):
        return None
    if not can_view_asset(asset, actor_id, role)[0]:
        return None
    source = db.get_process_by_id(row['source_process_id'])
    target = db.get_process_by_id(row['target_process_id']) if row['target_process_id'] else None
    for process in ([source, target] if row['target_process_id'] else [source]):
        if not process or not can_view_process(process, actor_id, role)[0]:
            return None
    return dict(row, source=source, target=target, asset=asset)


def list_impact_reviews(actor_id, *, include_reviewed=False):
    """Return only tasks this actor can assess, across all changed procedures."""
    import database as db
    where = '' if include_reviewed else "WHERE status <> 'Reviewed'"
    rows = db.get_connection().execute(
        f"SELECT * FROM process_impact_reviews {where} ORDER BY status='Reviewed', id"
    )
    return [item for row in rows if (item := _visible_review(db._row_to_dict(rows, row), actor_id))]


def assess_impact(review_id, actor_id, decision, reason):
    """Record the reviewer's manual judgement. No automatic approval or relinking."""
    import database as db
    if decision not in ('Keep historical link', 'Revision required', 'Revision verified'):
        raise ValueError('Invalid impact decision')
    reason = (reason or '').strip()
    if not reason:
        raise ValueError('A justification is required')
    conn = db.get_connection()
    with conn:
        # Acquire the SQLite writer lock before checking permissions and state.
        if not conn.in_transaction:
            conn.execute('BEGIN IMMEDIATE')
        before = _get_review(review_id)
        item = _visible_review(before, actor_id)
        if not item:
            raise PermissionError('This review is not assigned to you or is inaccessible')
        if before['status'] == 'Reviewed':
            raise ValueError('This impact review has already been completed')
        if decision == 'Revision verified' and before['status'] != 'Revision required':
            raise ValueError('No revision was requested')
        if decision == 'Revision required' and before['status'] == 'Revision required':
            raise ValueError('This revision is already pending')
        state = 'Revision required' if decision == 'Revision required' else 'Reviewed'
        conn.execute(
            """UPDATE process_impact_reviews
                  SET status=?,resolution=?,reason=?,reviewed_by=?,reviewed_at=CURRENT_TIMESTAMP
                WHERE id=?""", (state, decision, reason, actor_id, review_id),
        )
        after = _get_review(review_id)
        db.log_audit(actor_id, 'IMPACT_ASSESSED', 'process_impact', review_id, before, after,
                     context='Process impact', commit=False)
        db.record_item_event(
            'knowledge_asset', item['asset_id'], actor_id, 'Impact Review Assessed',
            summary=decision, details=f'impact_id={review_id}',
            version=item['asset']['version'], context='Process impact', commit=False,
        )
        return after
