"""Search repository with concrete query/telemetry ownership."""

from data.clock import utc_now

from data.search_terms import like_term, match_term
from database import _fts_table_exists, get_connection, normalize_status


def search_processes(query_text, limit=100):
    """Search processes by name/description/task labels with optional FTS."""
    query = (query_text or '').strip()
    if not query:
        return []

    c = get_connection().cursor()
    like_query = like_term(query)
    if _fts_table_exists('process_search_fts'):
        rows = c.execute(
            '''
            SELECT DISTINCT
                p.id,
                p.name,
                COALESCE(p.status, 'Draft') AS status,
                COALESCE(p.version, 'v1.0') AS version,
                COALESCE(p.classification, 'Internal') AS classification
            FROM processes p
            LEFT JOIN tasks t ON t.process_id = p.id
            WHERE p.id IN (
                    SELECT process_id
                      FROM process_search_fts
                     WHERE process_search_fts MATCH ?
                 )
               OR p.name LIKE ? ESCAPE '!'
               OR p.description LIKE ? ESCAPE '!'
               OR t.label LIKE ? ESCAPE '!'
            ORDER BY p.name COLLATE NOCASE ASC, p.id ASC
            LIMIT ?
            ''',
            (match_term(query), like_query, like_query, like_query, int(limit)),
        ).fetchall()
    else:
        rows = c.execute(
            '''
            SELECT DISTINCT
                p.id,
                p.name,
                COALESCE(p.status, 'Draft') AS status,
                COALESCE(p.version, 'v1.0') AS version,
                COALESCE(p.classification, 'Internal') AS classification
            FROM processes p
            LEFT JOIN tasks t ON t.process_id = p.id
            WHERE p.name LIKE ? ESCAPE '!'
               OR p.description LIKE ? ESCAPE '!'
               OR t.label LIKE ? ESCAPE '!'
            ORDER BY p.name COLLATE NOCASE ASC, p.id ASC
            LIMIT ?
            ''',
            (like_query, like_query, like_query, int(limit)),
        ).fetchall()

    return [
        {
            'process_id': row[0],
            'name': row[1] or '',
            'status': normalize_status(row[2]),
            'version': row[3] or 'v1.0',
            'classification': row[4] or 'Internal',
        }
        for row in rows
    ]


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
