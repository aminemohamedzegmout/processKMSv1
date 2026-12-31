"""Literal search with optional SQLite FTS5 and a Unicode-aware fallback."""

import re
import unicodedata


def _fold(value):
    """Case and accent folding for literal, accent-insensitive retrieval."""
    return ''.join(ch for ch in unicodedata.normalize('NFD', str(value or '').casefold())
                   if not unicodedata.combining(ch))


def _matches(query, *values):
    """Keep substring matches, and allow separated whole words in any field."""
    term = _fold(query)
    if not term:
        return False
    words = set(term.split())
    if not all(w.isalnum() for w in words):
        # Treat punctuation, wildcard characters and quotes as literal text.
        words.clear()
    for value in values:
        if not value:
            continue
        text = _fold(value)
        if term in text:
            return True
        if words:
            words.difference_update(re.findall(r'[^\W_]+', text))
            if not words:
                return True
    return False


def search_condition(conn, fields, query, index, id_column, id_expr):
    """Build one predicate for both engines using fixed identifiers only."""
    if not conn.execute("SELECT 1 FROM pragma_function_list WHERE name='kms_matches'").fetchone():
        conn.create_function('kms_matches', -1, _matches, deterministic=True)
    predicate = f'kms_matches(?, {fields})'
    words = query.split()
    if index and len(words) <= 64 and all(w.isalnum() for w in words):
        # FTS5 can resolve complete words first. Substrings and the non-indexed
        # path use the same Unicode-aware test, including across fields.
        predicate = (f'{id_expr} IN (SELECT {id_column} FROM {index} WHERE {index} MATCH ?) '
                     f'OR {predicate}')
        return predicate, [match_term(query), query]
    return predicate, [query]


def match_term(query):
    # Preserve the implicit AND between search words, including quoted punctuation.
    return ' AND '.join('"' + token.replace('"', '""') + '"' for token in query.split())


# Columns are fixed schema identifiers. No user input participates in SQL construction.
ASSET_FIELDS = {
    'knowledge_assets': 'title tags synonyms acronyms preferred_term_ar preferred_term_fr',
    'adr_content': 'context decision rationale options_considered consequences references',
    'ka_content': 'problem symptoms environment root_cause resolution_steps workarounds verification references',
    'sop_content': 'purpose scope responsibilities procedure_steps references',
    'faq_content': 'question answer category related_assets',
    'checklist_content': 'checklist_title checklist_items checklist_context references',
    'aar_content': 'event_description what_was_planned what_happened lessons_learned recommendations references',
}


def asset_search(conn, query, limit, use_index, visible=None):
    joins, columns = [], []
    for table, fields in ASSET_FIELDS.items():
        alias = 'ka' if table == 'knowledge_assets' else table
        if alias != 'ka':
            joins.append(f'LEFT JOIN {table} ON {table}.asset_id = ka.id')
        columns.extend(f'{alias}."{name}"' for name in fields.split())
    condition, params = search_condition(
        conn, ', '.join(columns), query,
        'knowledge_assets_search_fts' if use_index else None, 'asset_id', 'ka.id',
    )
    sql = f"""
        SELECT ka.id AS asset_id, ka.asset_type, ka.title, ka.status, ka.version,
               ka.classification, ka.process_id, ka.access_group_id,
               ka.owner_actor_id, ka.validator_actor_id, ka.effective_date
        FROM knowledge_assets ka {' '.join(joins)}
        WHERE {condition}
        ORDER BY ka.updated_at DESC, ka.id DESC
    """
    limit = int(limit)
    if not limit:
        return []
    cur = conn.execute(sql, params)
    fields = [c[0] for c in cur.description]
    hits = []
    for row in cur:
        meta = dict(zip(fields, row))
        if visible is not None and not visible(meta['asset_type'], meta):
            continue
        hits.append(meta if visible else dict(zip(fields[:7], row)))
        if len(hits) == limit:
            break
    return hits
