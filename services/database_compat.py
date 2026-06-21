"""Narrow transitional compatibility API.

This bridge intentionally exposes only the remaining symbols used by modules
that have not yet been rewired to direct service/repository boundaries.
"""

from database import ROLES, normalize_role, normalize_status
from data.repositories.activity_repo import log_audit
from data.repositories.task_repo import (
    create_access_group,
    delete_employee,
    get_access_groups,
    get_actor_access_group_ids,
    get_all_employees,
    insert_employee,
    set_actor_access_groups,
    update_employee,
)
from services.asset_service import (
    get_knowledge_asset,
    get_knowledge_assets_catalog,
    insert_knowledge_asset,
    search_knowledge_assets,
    update_adr_content,
    update_aar_content,
    update_checklist_content,
    update_faq_content,
    update_ka_content,
    update_knowledge_asset_status,
    update_sop_content,
)
from services.process_service import (
    clone_process_with_tasks,
    compute_next_review_date,
    get_connection,
    get_process_by_id,
    get_process_catalog,
    insert_process,
    insert_task,
    rewrite_process_tasks,
    update_process,
    update_process_status,
)

# Remaining legacy passthrough for pages pending direct migration.
from database import get_global_interactions

__all__ = [name for name in list(globals()) if not name.startswith('_')]
