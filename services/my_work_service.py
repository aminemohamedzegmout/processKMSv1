"""Role-adaptive My Work queue composition service."""

from data.queue_repo import (
    fetch_admin_queues,
    fetch_editor_queues,
    fetch_reviewer_queues,
    fetch_viewer_queues,
)
from database import ROLES, normalize_role


LIMIT_BY_ROLE = {
    ROLES['EDITOR']: 2000,
    ROLES['REVIEWER']: 2000,
    ROLES['ADMIN']: 3000,
    ROLES['VIEWER']: 100,
}


def build_role_work_queues(actor_id, role):
    normalized_role = normalize_role(role)
    if normalized_role == ROLES['EDITOR']:
        return fetch_editor_queues(actor_id, limit=LIMIT_BY_ROLE[normalized_role])
    if normalized_role == ROLES['REVIEWER']:
        return fetch_reviewer_queues(actor_id, limit=LIMIT_BY_ROLE[normalized_role])
    if normalized_role == ROLES['ADMIN']:
        return fetch_admin_queues(actor_id, limit=LIMIT_BY_ROLE[normalized_role])
    return fetch_viewer_queues(actor_id, limit=LIMIT_BY_ROLE[ROLES['VIEWER']])
