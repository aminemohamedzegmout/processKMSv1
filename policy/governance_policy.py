"""Formal Role–Action–State governance policy core.

This module is the single source of truth for KM governance decisions across
Process/ADR/KA entities. It separates:
1) Validation workflow actions (submit, approve/publish, request changes)
2) Periodic review action (mark_reviewed)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, Mapping, Tuple

from database import ROLES, normalize_role, normalize_status

ROLES_ALL = (ROLES['ADMIN'], ROLES['EDITOR'], ROLES['REVIEWER'], ROLES['VIEWER'])
ENTITY_KINDS = ('Process', 'ADR', 'KA')
LIFECYCLE_STATES = ('Draft', 'Under Review', 'Published', 'Superseded', 'Retired')
ACTIONS = (
    'view',
    'edit',
    'submit_for_review',
    'approve_publish',
    'request_changes',
    'create_new_version',
    'mark_reviewed',
    'retire',
    'delete',
)

QUEUE_NAMES = (
    'Validation Queue',
    'Review Calendar',
    'Overdue Reviews',
    'Recently Reviewed',
    'Returned for Changes',
    'Awaiting Reviewer',
    'Awaiting Editor',
    'Stuck / Exceptions',
    'Governance Gap',
)

ALLOW_ADMIN_MARK_REVIEWED_OVERRIDE = False
ALLOW_ADMIN_RETIRE_OVERRIDE = True


@dataclass(frozen=True)
class PolicyContext:
    actor: Mapping
    entity: Mapping

    @property
    def actor_id(self):
        return self.actor.get('id')

    @property
    def role(self):
        return normalize_role(self.actor.get('role'))

    @property
    def access_groups(self):
        return set(self.actor.get('access_groups') or [])

    @property
    def status(self):
        return normalize_status(self.entity.get('status'))

    @property
    def kind(self):
        kind = (self.entity.get('kind') or 'Process').strip() or 'Process'
        return kind if kind in ENTITY_KINDS else 'Process'


# Role + status matrix baseline for action gating. Dynamic checks (assignment,
# metadata completeness, access groups) are layered on top below.
_ACTION_MATRIX = {
    'edit': {
        'Draft': {ROLES['ADMIN'], ROLES['EDITOR']},
    },
    'submit_for_review': {
        'Draft': {ROLES['ADMIN'], ROLES['EDITOR']},
    },
    'approve_publish': {
        'Under Review': {ROLES['ADMIN'], ROLES['REVIEWER']},
    },
    'request_changes': {
        'Under Review': {ROLES['ADMIN'], ROLES['REVIEWER']},
    },
    'create_new_version': {
        'Published': {ROLES['ADMIN'], ROLES['EDITOR']},
    },
    # periodic review action (separate from validation)
    'mark_reviewed': {
        'Published': {ROLES['ADMIN'], ROLES['REVIEWER']},
    },
    'retire': {
        'Published': {ROLES['ADMIN']},
        'Superseded': {ROLES['ADMIN']},
    },
    'delete': {
        'Draft': {ROLES['ADMIN'], ROLES['EDITOR']},
    },
}


def _missing_publish_fields(entity: Mapping) -> list:
    missing = []
    if entity.get('owner_actor_id') is None:
        missing.append('owner')
    if entity.get('validator_actor_id') is None:
        missing.append('validator')
    if not entity.get('effective_date'):
        missing.append('effective_date')
    return missing


def _can_view_by_classification(ctx: PolicyContext) -> Tuple[bool, str]:
    if ctx.role == ROLES['ADMIN']:
        return True, 'Admin override: can view all entities.'

    classification = (ctx.entity.get('classification') or 'Internal').strip() or 'Internal'
    group_id = ctx.entity.get('access_group_id')

    if classification in ('Public', 'Internal'):
        return True, f'Classification {classification} is visible to all roles.'

    if classification == 'Confidential':
        if group_id and group_id in ctx.access_groups:
            return True, 'Confidential item is visible because actor is in required access group.'
        return False, 'Restricted item requires matching access group.'

    if classification == 'Restricted':
        if group_id and group_id in ctx.access_groups:
            return True, 'Restricted item is visible because actor is in required access group.'
        return False, 'Restricted item requires matching access group.'

    return False, f'Unknown classification {classification}; denied by default.'


def _ownership_or_assignment_view_override(ctx: PolicyContext, base_allowed: bool, base_reason: str):
    if base_allowed:
        return True, base_reason
    if ctx.role == ROLES['EDITOR'] and ctx.entity.get('owner_actor_id') == ctx.actor_id:
        return True, 'Editor can view owned entity.'
    if ctx.role == ROLES['REVIEWER'] and ctx.entity.get('validator_actor_id') == ctx.actor_id:
        return True, 'Reviewer can view assigned validation/review entity.'
    return False, base_reason


def can_actor_view_entity(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    return _ownership_or_assignment_view_override(ctx, *_can_view_by_classification(ctx))


def _check_matrix_action(ctx: PolicyContext, action: str) -> Tuple[bool, str]:
    status_roles = _ACTION_MATRIX.get(action, {})
    roles = status_roles.get(ctx.status)
    if not roles:
        return False, f'Action {action} is not allowed in status {ctx.status}.'
    if ctx.role not in roles:
        return False, f'Action {action} in status {ctx.status} requires role in {sorted(roles)}.'
    return True, 'Role/status baseline satisfied.'


def can_actor_edit_entity(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    visible, reason = can_actor_view_entity(actor, entity)
    if not visible:
        return False, reason
    allowed, base = _check_matrix_action(ctx, 'edit')
    if not allowed:
        return False, base
    if ctx.role == ROLES['EDITOR'] and ctx.entity.get('owner_actor_id') not in (None, ctx.actor_id):
        return False, 'Draft can only be edited by owner/editor.'
    return True, 'Draft can be edited by authorized actor.'


def can_actor_submit_for_review(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    editable, reason = can_actor_edit_entity(actor, entity)
    if not editable:
        return False, reason
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    allowed, base = _check_matrix_action(ctx, 'submit_for_review')
    if not allowed:
        return False, base
    return True, 'Draft is editable and eligible for review submission.'


def can_actor_approve_publish(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    allowed, base = _check_matrix_action(ctx, 'approve_publish')
    if not allowed:
        return False, base
    if ctx.role != ROLES['ADMIN'] and ctx.entity.get('validator_actor_id') != ctx.actor_id:
        return False, f'Publish is assigned to validator actor {ctx.entity.get("validator_actor_id")}, not current actor.'
    missing = _missing_publish_fields(ctx.entity)
    if missing:
        return False, f'Publish requires assigned reviewer and complete governance metadata: {", ".join(missing)}.'
    return True, 'Validation approval allowed for assigned reviewer with complete metadata.'


def can_actor_request_changes(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    allowed, base = _check_matrix_action(ctx, 'request_changes')
    if not allowed:
        return False, base
    if ctx.role != ROLES['ADMIN'] and ctx.entity.get('validator_actor_id') != ctx.actor_id:
        return False, f'Request changes is assigned to validator actor {ctx.entity.get("validator_actor_id")}, not current actor.'
    return True, 'Assigned validator can request changes for Under Review items.'


def can_actor_create_new_version(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    allowed, base = _check_matrix_action(ctx, 'create_new_version')
    if not allowed:
        return False, base
    if ctx.role == ROLES['EDITOR'] and ctx.entity.get('owner_actor_id') not in (None, ctx.actor_id):
        return False, 'Only the owning editor can create a new version.'
    return True, 'Published entity can be revised by authorized actor.'


def can_actor_mark_reviewed(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    """Periodic review action only (not validation approval)."""
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    visible, reason = can_actor_view_entity(actor, entity)
    if not visible:
        return False, reason
    allowed, base = _check_matrix_action(ctx, 'mark_reviewed')
    if not allowed:
        return False, base
    if not ctx.entity.get('next_review_date'):
        return False, 'Mark Reviewed requires next_review_date for periodic review workflow.'
    assignee = ctx.entity.get('periodic_reviewer_actor_id') or ctx.entity.get('validator_actor_id')
    if assignee is None:
        return False, 'Mark Reviewed requires assigned periodic reviewer.'
    if ctx.role == ROLES['ADMIN'] and ALLOW_ADMIN_MARK_REVIEWED_OVERRIDE:
        return True, 'Admin override permits Mark Reviewed.'
    if assignee != ctx.actor_id:
        return False, f'Periodic review assigned to actor {assignee}, not current actor.'
    return True, 'Actor is assigned periodic reviewer for this Published entity.'


def can_actor_retire(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    allowed, base = _check_matrix_action(ctx, 'retire')
    if not allowed:
        return False, base
    if ctx.role == ROLES['ADMIN'] and ALLOW_ADMIN_RETIRE_OVERRIDE:
        return True, 'Admin is authorized to retire this entity.'
    return False, 'Retire is restricted to governance authority.'


def can_actor_delete(actor: Mapping, entity: Mapping) -> Tuple[bool, str]:
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    allowed, base = _check_matrix_action(ctx, 'delete')
    if not allowed:
        return False, base
    if ctx.role == ROLES['ADMIN']:
        return True, 'Admin can delete Draft entity.'
    if ctx.role == ROLES['EDITOR'] and ctx.entity.get('owner_actor_id') == ctx.actor_id:
        return True, 'Owning editor can delete Draft entity.'
    return False, 'Draft delete requires owner/editor authority.'


def get_allowed_actions(actor: Mapping, entity: Mapping) -> Dict[str, Tuple[bool, str]]:
    return {
        'view': can_actor_view_entity(actor, entity),
        'edit': can_actor_edit_entity(actor, entity),
        'submit_for_review': can_actor_submit_for_review(actor, entity),
        'approve_publish': can_actor_approve_publish(actor, entity),
        'request_changes': can_actor_request_changes(actor, entity),
        'create_new_version': can_actor_create_new_version(actor, entity),
        'mark_reviewed': can_actor_mark_reviewed(actor, entity),
        'retire': can_actor_retire(actor, entity),
        'delete': can_actor_delete(actor, entity),
    }


def normalize_actor(actor_id, role, access_groups: Iterable[int] | None = None) -> Dict:
    return {
        'id': actor_id,
        'role': normalize_role(role),
        'access_groups': list(access_groups or []),
    }


def normalize_entity(kind: str, row: Mapping | None) -> Dict:
    row = dict(row or {})
    return {
        'kind': kind,
        'id': row.get('id'),
        'status': normalize_status(row.get('status')),
        'classification': row.get('classification') or 'Internal',
        'access_group_id': row.get('access_group_id'),
        'owner_actor_id': row.get('owner_actor_id'),
        'validator_actor_id': row.get('validator_actor_id'),
        'periodic_reviewer_actor_id': row.get('periodic_reviewer_actor_id'),
        'effective_date': row.get('effective_date'),
        'next_review_date': row.get('next_review_date'),
        'review_frequency_months': row.get('review_frequency_months'),
        'has_pending_feedback': row.get('has_pending_feedback', 0),
        'title': row.get('title'),
        'name': row.get('name'),
    }


def evaluate_queue_membership(actor: Mapping, entity: Mapping) -> Dict[str, Tuple[bool, str]]:
    """Return queue inclusion decisions for one actor/entity pair.

    This mapping is intentionally explicit and mirrors the governance operating
    model table in docs/governance_operating_model.md.
    """
    ctx = PolicyContext(actor=actor or {}, entity=entity or {})
    status = ctx.status
    owner = ctx.entity.get('owner_actor_id')
    validator = ctx.entity.get('validator_actor_id')
    has_feedback = int(ctx.entity.get('has_pending_feedback') or 0) == 1
    next_review = bool(ctx.entity.get('next_review_date'))
    periodic_assignee = ctx.entity.get('periodic_reviewer_actor_id') or validator

    out = {name: (False, 'not_applicable') for name in QUEUE_NAMES}

    if status == 'Under Review' and validator == ctx.actor_id:
        out['Validation Queue'] = (True, 'under_review_validator_match')
    elif status == 'Under Review':
        out['Validation Queue'] = (False, 'under_review_validator_mismatch')

    if status == 'Published' and next_review and periodic_assignee == ctx.actor_id:
        out['Review Calendar'] = (True, 'published_due_assignee_match')
        out['Overdue Reviews'] = (True, 'published_due_bucket_eval_needed')

    if status == 'Draft' and owner == ctx.actor_id and has_feedback:
        out['Returned for Changes'] = (True, 'draft_owner_pending_feedback')
        out['Awaiting Editor'] = (True, 'editor_action_required')
    elif status == 'Draft' and owner == ctx.actor_id:
        out['Awaiting Editor'] = (True, 'owner_draft_work_remaining')

    if status == 'Under Review' and owner == ctx.actor_id:
        out['Awaiting Reviewer'] = (True, 'submitted_waiting_validation_decision')

    if status == 'Published' and (validator is None or periodic_assignee is None):
        out['Governance Gap'] = (True, 'published_missing_reviewer_assignment')

    return out
