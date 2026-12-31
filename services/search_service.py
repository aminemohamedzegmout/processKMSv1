"""Search service layer for page-facing operations."""

from data.repositories.asset_repo import search_knowledge_assets
from data.repositories.process_repo import get_process_by_id
from data.repositories.search_repo import insert_retrieval_metric, insert_search_feedback, search_processes
from database import get_access_groups_for_actor, get_employee_role
from policy.governance_policy import can_actor_view_entity, normalize_actor, normalize_entity


def run_unified_search(query, *, actor_id=None):
    """Return only accessible matches, applying limits after authorisation."""
    actor = normalize_actor(actor_id, get_employee_role(actor_id), get_access_groups_for_actor(actor_id))

    def visible(kind, row):
        return can_actor_view_entity(actor, normalize_entity(kind, row))[0]

    process_rows = [dict(r, result_type='Process') for r in search_processes(query, visible=visible)]
    asset_rows = [dict(r, result_type=r.get('asset_type') or 'ADR')
                  for r in search_knowledge_assets(query, visible=visible)]
    # A readable asset may point to a process outside this account's scope.
    # Do not expose its ID in a result or carry it into the retrieval metric.
    readable = {}
    for row in asset_rows:
        pid = row.get('process_id')
        if pid is None:
            continue
        if pid not in readable:
            process = get_process_by_id(pid)
            readable[pid] = bool(process and visible('Process', process))
        if not readable[pid]:
            row['process_id'] = None
    return process_rows + asset_rows


__all__ = ['insert_retrieval_metric', 'insert_search_feedback', 'run_unified_search',
           'search_knowledge_assets', 'search_processes']
