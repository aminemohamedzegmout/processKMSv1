"""Literal user input for LIKE and FTS5. No query language is exposed by the UI."""


def like_term(query):
    return '%' + query.replace('!', '!!').replace('%', '!%').replace('_', '!_') + '%'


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


def asset_search(conn, query, limit, use_index):
    joins, terms, params = [], [], []
    if use_index:
        terms.append('ka.id IN (SELECT asset_id FROM knowledge_assets_search_fts '
                     'WHERE knowledge_assets_search_fts MATCH ?)')
        params.append(match_term(query))
    pattern = like_term(query)
    for table, fields in ASSET_FIELDS.items():
        alias = 'ka' if table == 'knowledge_assets' else table
        if alias != 'ka':
            joins.append(f'LEFT JOIN {table} ON {table}.asset_id = ka.id')
        for name in fields.split():
            terms.append(f"""{alias}."{name}" LIKE ? ESCAPE '!'""")
            params.append(pattern)
    sql = f"""
        SELECT ka.id AS asset_id, ka.asset_type, ka.title, ka.status, ka.version,
               ka.classification, ka.process_id
        FROM knowledge_assets ka {' '.join(joins)}
        WHERE {' OR '.join(terms)}
        ORDER BY ka.updated_at DESC, ka.id DESC LIMIT ?
    """
    cur = conn.execute(sql, (*params, int(limit)))
    fields = [c[0] for c in cur.description]
    return [dict(zip(fields, row)) for row in cur]
