"""Admin/audit service layer."""

from data.repositories.governance_repo import get_actors_for_filter, query_audit_logs


def load_audit_log_rows(entity_type=None, actor_id=None, days=None, text_query='', limit=500, offset=0):
    return query_audit_logs(
        entity_type=entity_type,
        actor_id=actor_id,
        days=days,
        text_query=text_query,
        limit=limit,
        offset=offset,
    )

__all__ = [name for name in list(globals()) if not name.startswith('_')]
