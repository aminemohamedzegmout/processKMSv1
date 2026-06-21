"""Search service layer for page-facing operations."""

from data.repositories.asset_repo import search_knowledge_assets
from data.repositories.search_repo import insert_retrieval_metric, insert_search_feedback, search_processes


def run_unified_search(query):
    """Return unified process + knowledge asset hits for Search page."""
    process_rows = [dict(r, result_type='Process') for r in search_processes(query)]
    asset_rows = [dict(r, result_type=(r.get('asset_type') or 'ADR')) for r in search_knowledge_assets(query)]
    return process_rows + asset_rows

__all__ = [name for name in list(globals()) if not name.startswith('_')]
