"""Knowledge asset repository functions extracted from legacy database monolith."""

from database import (
    clone_adr_asset_version,
    delete_knowledge_asset,
    get_ka_feedback_summary,
    get_knowledge_asset,
    get_knowledge_assets_by_ids,
    get_knowledge_assets_catalog,
    insert_ka_feedback,
    insert_knowledge_asset,
    mark_knowledge_asset_reviewed,
    search_knowledge_assets,
    update_adr_content,
    update_aar_content,
    update_checklist_content,
    update_faq_content,
    update_ka_content,
    update_knowledge_asset,
    update_knowledge_asset_status,
    update_sop_content,
)

__all__ = [name for name in list(globals()) if not name.startswith('_')]
