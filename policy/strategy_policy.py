"""KM Strategy governance policy helpers."""

from __future__ import annotations

from database import ROLES, normalize_role

STRATEGY_STATUSES = ('Draft', 'Under Review', 'Active', 'Superseded', 'Archived')


def can_view_strategy(role, strategy=None):
    del strategy
    return True, 'All roles can view strategy records.'


def can_edit_strategy(role, strategy):
    role = normalize_role(role)
    status = (strategy or {}).get('status', 'Draft')
    if status == 'Archived':
        return False, 'Archived strategies are read-only.'
    if status != 'Draft':
        return False, f'Only Draft strategies are editable (current: {status}).'
    if role in (ROLES['ADMIN'], ROLES['EDITOR']):
        return True, 'Role may edit draft strategy.'
    return False, 'Only Editor/Admin can edit draft strategy.'


def can_submit_for_review(role, strategy):
    allowed, reason = can_edit_strategy(role, strategy)
    if not allowed:
        return False, reason
    return True, 'Draft strategy can be submitted for review.'


def can_request_changes(role, strategy, actor_id=None):
    role = normalize_role(role)
    status = (strategy or {}).get('status', 'Draft')
    reviewer_id = (strategy or {}).get('reviewer_actor_id')
    if status != 'Under Review':
        return False, 'Request changes requires Under Review status.'
    if role == ROLES['ADMIN']:
        return True, 'Admin can request changes.'
    if role != ROLES['REVIEWER']:
        return False, 'Only Reviewer/Admin can request changes.'
    if reviewer_id and actor_id and reviewer_id != actor_id:
        return False, f'Review is assigned to actor {reviewer_id}.'
    return True, 'Assigned reviewer can request changes.'


def can_activate(role, strategy, actor_id=None):
    role = normalize_role(role)
    status = (strategy or {}).get('status', 'Draft')
    reviewer_id = (strategy or {}).get('reviewer_actor_id')
    if status != 'Under Review':
        return False, 'Activation requires Under Review status.'
    if role == ROLES['ADMIN']:
        return True, 'Admin can activate strategy.'
    if role != ROLES['REVIEWER']:
        return False, 'Only Reviewer/Admin can activate strategy.'
    if reviewer_id and actor_id and reviewer_id != actor_id:
        return False, f'Activation is assigned to reviewer actor {reviewer_id}.'
    return True, 'Assigned reviewer can activate strategy.'


def can_archive(role, strategy):
    role = normalize_role(role)
    status = (strategy or {}).get('status', 'Draft')
    if role != ROLES['ADMIN']:
        return False, 'Only Admin can archive strategy.'
    if status == 'Archived':
        return False, 'Strategy is already archived.'
    return True, 'Admin can archive strategy.'


def can_manage_children(role, strategy):
    return can_edit_strategy(role, strategy)
