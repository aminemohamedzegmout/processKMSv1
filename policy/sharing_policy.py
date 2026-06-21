"""Sharing & Culture governance policy helpers."""

from __future__ import annotations

from database import ROLES, normalize_role


FEEDBACK_OPEN_STATUSES = ('Open', 'In Progress')


def can_view_sharing(role):
    del role
    return True, 'All roles can access Sharing & Culture.'


def can_manage_onboarding(role):
    role = normalize_role(role)
    if role == ROLES['ADMIN']:
        return True, 'Admin can manage onboarding modules.'
    return False, 'Only Admin can manage onboarding modules.'


def can_manage_routines(role):
    role = normalize_role(role)
    if role in (ROLES['ADMIN'], ROLES['EDITOR'], ROLES['REVIEWER']):
        return True, 'Editor/Reviewer/Admin can manage routines.'
    return False, 'Only Editor/Reviewer/Admin can manage routines.'


def can_manage_communities(role):
    role = normalize_role(role)
    if role in (ROLES['ADMIN'], ROLES['REVIEWER']):
        return True, 'Reviewer/Admin can manage communities.'
    return False, 'Only Reviewer/Admin can manage communities.'


def can_submit_feedback(role):
    del role
    return True, 'All roles can submit feedback.'


def can_resolve_feedback(role):
    role = normalize_role(role)
    if role in (ROLES['ADMIN'], ROLES['REVIEWER']):
        return True, 'Reviewer/Admin can assign and resolve feedback.'
    return False, 'Only Reviewer/Admin can assign and resolve feedback.'


def can_propose_feedback_promotion(role, promotion_type):
    role = normalize_role(role)
    ptype = (promotion_type or '').strip()
    if role == ROLES['ADMIN']:
        return True, 'Admin can propose any feedback promotion.'
    if role == ROLES['REVIEWER']:
        return True, 'Reviewer can propose any feedback promotion.'
    if role == ROLES['EDITOR'] and ptype in ('ImprovementAction', 'StrategyCandidate'):
        return True, 'Editor can propose improvement actions and strategy candidates.'
    return False, 'Role is not permitted to propose this promotion type.'


def can_review_feedback_promotion(role):
    role = normalize_role(role)
    if role in (ROLES['ADMIN'], ROLES['REVIEWER']):
        return True, 'Reviewer/Admin can approve or reject promotions.'
    return False, 'Only Reviewer/Admin can review promotion proposals.'


def can_manage_improvement_action(role):
    role = normalize_role(role)
    if role in (ROLES['ADMIN'], ROLES['REVIEWER']):
        return True, 'Reviewer/Admin can manage improvement action lifecycle.'
    return False, 'Only Reviewer/Admin can manage improvement action lifecycle.'


def can_issue_recognition(role):
    role = normalize_role(role)
    if role in (ROLES['ADMIN'], ROLES['REVIEWER']):
        return True, 'Reviewer/Admin can issue recognition.'
    return False, 'Only Reviewer/Admin can issue recognition.'
