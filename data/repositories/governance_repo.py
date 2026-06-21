"""Governance repository functions extracted from legacy database monolith."""

from database import (
    add_review_comment,
    clear_pending_feedback,
    get_connection,
    get_governance_asset_rows,
    get_governance_process_rows,
    get_review_comments,
    mark_process_reviewed,
    normalize_status,
)
from data.queue_repo import build_review_calendar_rows
from data.evidence_repo import (
    build_governance_compliance_snapshot,
    export_governance_compliance_snapshot,
    get_item_timeline,
)


def get_actors_for_filter():
    c = get_connection().cursor()
    return c.execute('SELECT id, name FROM actors ORDER BY name').fetchall()


def query_audit_logs(entity_type=None, actor_id=None, days=None, text_query='', limit=500, offset=0):
    c = get_connection().cursor()
    clauses = []
    params = []
    if entity_type and entity_type != 'All':
        clauses.append('entity_type=?')
        params.append(entity_type)
    if actor_id not in (None, '', 'All'):
        clauses.append('actor_id=?')
        params.append(actor_id)
    if days and str(days).isdigit():
        clauses.append("ts >= datetime('now', ?)")
        params.append(f'-{int(days)} days')
    if text_query:
        clauses.append('(action LIKE ? OR CAST(entity_id AS TEXT) LIKE ? OR notes LIKE ?)')
        q = f'%{text_query}%'
        params.extend([q, q, q])
    where = (' WHERE ' + ' AND '.join(clauses)) if clauses else ''
    return c.execute(
        f"""
        SELECT id, ts, COALESCE(actor_name, 'Unknown'), action, entity_type, entity_id,
               COALESCE(notes, ''), before_json, after_json
          FROM audit_log
          {where}
         ORDER BY id DESC
         LIMIT ? OFFSET ?
        """,
        (*params, limit, offset),
    ).fetchall()

__all__ = [name for name in list(globals()) if not name.startswith('_')]
