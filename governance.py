"""Compatibility wrappers over governance_policy (single source of truth)."""

from database import (
    ROLES,
    get_employee_role,
    normalize_role,
    normalize_status,
    get_access_groups_for_actor,
    get_access_groups,
    log_audit,
)
from policy.governance_policy import (
    ALLOW_ADMIN_MARK_REVIEWED_OVERRIDE,
    can_actor_view_entity,
    can_actor_edit_entity,
    can_actor_submit_for_review,
    can_actor_approve_publish,
    can_actor_request_changes,
    can_actor_create_new_version,
    can_actor_mark_reviewed as policy_mark_reviewed,
    can_actor_retire,
    can_actor_delete,
    get_allowed_actions,
    normalize_actor,
    normalize_entity,
)

VALID_ROLES = tuple(ROLES.values())


def _actor(actor_id, role):
    return normalize_actor(actor_id, role, get_access_groups_for_actor(actor_id))


def _entity(kind, row):
    return normalize_entity(kind, row)


def _bool(policy_result):
    return policy_result[0]


def get_current_user(app):
    actor_id = getattr(app, 'current_user_actor_id', None)
    if actor_id is None:
        return None, ROLES['VIEWER']
    return actor_id, normalize_role(get_employee_role(actor_id))


def can_view_process(process, actor_id, role):
    return can_actor_view_entity(_actor(actor_id, role), _entity('Process', process))


def can_view_asset(asset, actor_id, role):
    kind = 'ADR' if (asset or {}).get('asset_type', 'ADR').upper() == 'ADR' else 'KA'
    return can_actor_view_entity(_actor(actor_id, role), _entity(kind, asset))


def can_view_task(task, actor_id, role):
    return can_view_process(task, actor_id, role)


def can_view_page_data(page_type, actor_id, role):
    del page_type
    return True, f"Allowed: page can render accessible data for role {normalize_role(role)}."


def filter_processes_for_view(process_list, actor_id, role):
    rows = []
    for process in process_list or []:
        allowed, reason = can_view_process(process, actor_id, role)
        item = dict(process)
        item['_can_view'] = allowed
        item['_view_reason'] = reason
        rows.append(item)
    return rows


def filter_tasks_for_view(task_list, actor_id, role):
    rows = []
    for task in task_list or []:
        allowed, reason = can_view_task(task, actor_id, role)
        if not allowed:
            continue
        item = dict(task)
        item['_view_reason'] = reason
        rows.append(item)
    return rows


def log_access_denied(actor_id, entity_type, entity_id, reason, context='UI Open'):
    log_audit(actor_id, 'ACCESS_DENIED', entity_type, entity_id, None, None, context=context, notes=reason)


def can_edit_process(process, actor_id, role):
    visible, _ = can_view_process(process, actor_id, role)
    if not visible:
        return False
    return _bool(can_actor_edit_entity(_actor(actor_id, role), _entity('Process', process)))


def can_submit_for_review(process, actor_id, role):
    return _bool(can_actor_submit_for_review(_actor(actor_id, role), _entity('Process', process)))


def can_approve_publish(process, actor_id, role):
    return _bool(can_actor_approve_publish(_actor(actor_id, role), _entity('Process', process)))


def can_create_new_version(process, actor_id, role):
    return _bool(can_actor_create_new_version(_actor(actor_id, role), _entity('Process', process)))


def can_delete_process(process, actor_id, role):
    return _bool(can_actor_delete(_actor(actor_id, role), _entity('Process', process)))


def can_save_process(process, actor_id, role):
    return can_edit_process(process, actor_id, role)


def can_edit_tasks(process, actor_id, role):
    visible, reason = can_view_process(process, actor_id, role)
    if not visible:
        return False, f'Blocked. {reason}'
    return can_actor_edit_entity(_actor(actor_id, role), _entity('Process', process))


def explain_submit_for_review(process, role, actor_id=None):
    return can_actor_submit_for_review(_actor(actor_id, role), _entity('Process', process))


def explain_approve_publish(process, role, actor_id=None):
    return can_actor_approve_publish(_actor(actor_id, role), _entity('Process', process))


def explain_create_new_version(process, role, actor_id=None):
    return can_actor_create_new_version(_actor(actor_id, role), _entity('Process', process))


def explain_delete_process(process, role, actor_id=None):
    return can_actor_delete(_actor(actor_id, role), _entity('Process', process))


def explain_save_process(process, role, actor_id=None):
    return can_actor_edit_entity(_actor(actor_id, role), _entity('Process', process))


def explain_edit_tasks(process, role, actor_id=None):
    return explain_save_process(process, role, actor_id=actor_id)


def can_edit_asset(asset, actor_id, role):
    kind = 'ADR' if (asset or {}).get('asset_type', 'ADR').upper() == 'ADR' else 'KA'
    return can_actor_edit_entity(_actor(actor_id, role), _entity(kind, asset))


def can_submit_asset_for_review(asset, actor_id, role):
    kind = 'ADR' if (asset or {}).get('asset_type', 'ADR').upper() == 'ADR' else 'KA'
    return can_actor_submit_for_review(_actor(actor_id, role), _entity(kind, asset))


def can_publish_asset(asset, actor_id, role):
    kind = 'ADR' if (asset or {}).get('asset_type', 'ADR').upper() == 'ADR' else 'KA'
    return can_actor_approve_publish(_actor(actor_id, role), _entity(kind, asset))


def can_create_new_asset_version(asset, actor_id, role):
    kind = 'ADR' if (asset or {}).get('asset_type', 'ADR').upper() == 'ADR' else 'KA'
    return can_actor_create_new_version(_actor(actor_id, role), _entity(kind, asset))


def can_actor_mark_reviewed(actor_id, actor_role, entity_kind, entity_row, allow_admin_override=ALLOW_ADMIN_MARK_REVIEWED_OVERRIDE):
    actor = _actor(actor_id, actor_role)
    entity = _entity(entity_kind, entity_row)
    used_override = False
    if allow_admin_override and actor.get('role') == ROLES['ADMIN']:
        entity = dict(entity)
        entity['periodic_reviewer_actor_id'] = actor_id
        used_override = True
    allowed, reason = policy_mark_reviewed(actor, entity)
    mapping = {
        'Selected item could not be loaded.': 'entity_not_found',
        'Mark Reviewed requires next_review_date for periodic review workflow.': 'next_review_date_missing',
        'Mark Reviewed requires assigned periodic reviewer.': 'assigned_validator_missing',
    }
    if reason.startswith('Action mark_reviewed is not allowed in status '):
        return allowed, 'status_not_published'
    if reason.startswith('Action mark_reviewed in status Published requires role in '):
        return allowed, 'role_not_allowed_for_mark_reviewed'
    if reason.startswith('Periodic review assigned to actor '):
        return allowed, 'assigned_validator_is_different_actor'
    if reason == 'Actor is assigned periodic reviewer for this Published entity.':
        return allowed, 'admin_override' if used_override else 'assigned_validator_match'
    if reason == 'Admin override permits Mark Reviewed.':
        return allowed, 'admin_override'
    return allowed, mapping.get(reason, reason)


def can_request_changes_entity(entity_kind, row, actor_id, role):
    return can_actor_request_changes(_actor(actor_id, role), _entity(entity_kind, row))


def can_retire_entity(entity_kind, row, actor_id, role):
    return can_actor_retire(_actor(actor_id, role), _entity(entity_kind, row))


def can_delete_entity(entity_kind, row, actor_id, role):
    return can_actor_delete(_actor(actor_id, role), _entity(entity_kind, row))


def allowed_actions_for_entity(entity_kind, row, actor_id, role):
    return get_allowed_actions(_actor(actor_id, role), _entity(entity_kind, row))
