"""Search repository with concrete query/telemetry ownership."""

from data.clock import utc_now

from data.search_terms import search_condition
from database import _fts_table_exists, get_connection, normalize_status


def search_processes(query_text, limit=100, *, visible=None):
    """A task may contribute a match only if both it and its process are visible."""
    query = (query_text or '').strip()
    limit = int(limit)
    if not query or not limit:
        return []
    conn = get_connection()
    index = 'process_search_fts' if _fts_table_exists('process_search_fts') else None
    condition, params = search_condition(
        conn, 'p.name, p.description', query, index, 'process_id', 'p.id')
    # Match task labels independently so that a hidden task cannot reveal
    # a keyword through an otherwise public parent process.
    task_hits = set()
    for pid, classification, group in conn.execute(
            'SELECT process_id, classification, access_group_id FROM tasks WHERE kms_matches(?, label)',
            (query,)):
        if visible is None or visible('Process', dict(classification=classification, access_group_id=group)):
            task_hits.add(pid)

    cur = conn.execute(f"""
        SELECT p.id AS process_id, p.name, COALESCE(p.status, 'Draft') AS status,
               COALESCE(p.version, 'v1.0') AS version,
               COALESCE(p.classification, 'Internal') AS classification,
               p.access_group_id, p.owner_actor_id, p.validator_actor_id, p.effective_date,
               p.description, ({condition}) AS body_match
          FROM processes p ORDER BY p.name COLLATE NOCASE ASC, p.id ASC
    """, params)
    fields = [col[0] for col in cur.description]
    hits = []
    for row in cur:
        if not row[-1] and row[0] not in task_hits:
            continue
        meta = dict(zip(fields[:-1] if visible else fields[:5], row))
        if visible is not None and not visible('Process', meta):
            continue
        meta['status'] = normalize_status(meta['status'])
        hits.append(meta)
        if len(hits) == limit:
            break
    return hits


def insert_search_feedback(actor_id, query, solved, process_id=None, notes=''):
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO search_feedback(ts, actor_id, query, solved, process_id, notes)
        VALUES(?,?,?,?,?,?)
        ''',
        (utc_now().isoformat(timespec='seconds'), actor_id, query, int(bool(solved)), process_id, notes or None),
    )
    get_connection().commit()


def insert_retrieval_metric(actor_id, query, seconds, process_id, asset_type='process', notes=''):
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO retrieval_metrics(ts, actor_id, query, seconds_to_open, process_id, asset_type, notes)
        VALUES(?,?,?,?,?,?,?)
        ''',
        (
            utc_now().isoformat(timespec='seconds'),
            actor_id,
            query,
            float(seconds) if seconds is not None else None,
            process_id,
            asset_type,
            notes or None,
        ),
    )
    get_connection().commit()

__all__ = [name for name in list(globals()) if not name.startswith('_')]
