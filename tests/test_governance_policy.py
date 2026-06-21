import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from policy.governance_policy import (
    can_actor_edit_entity,
    can_actor_approve_publish,
    can_actor_mark_reviewed,
    can_actor_view_entity,
    can_actor_delete,
    can_actor_create_new_version,
    can_actor_request_changes,
    normalize_actor,
    normalize_entity,
    evaluate_queue_membership,
)


def _actor(actor_id, role, groups=None):
    return normalize_actor(actor_id, role, groups or [])


def _entity(kind='Process', **overrides):
    base = {
        'id': 25,
        'status': 'Draft',
        'classification': 'Internal',
        'access_group_id': None,
        'owner_actor_id': 2,
        'validator_actor_id': 3,
        'name': 'Entity',
        'title': 'Entity',
        'effective_date': '2026-01-01',
        'next_review_date': '2026-05-01',
    }
    base.update(overrides)
    return normalize_entity(kind, base)


def test_policy_table_driven_required_cases():
    cases = [
        ('draft editor owner can edit', can_actor_edit_entity, _actor(2, 'Editor'), _entity(status='Draft'), True),
        ('draft viewer cannot edit', can_actor_edit_entity, _actor(9, 'Viewer'), _entity(status='Draft'), False),
        ('under review assigned reviewer can approve', can_actor_approve_publish, _actor(3, 'Reviewer'), _entity(status='Under Review'), True),
        ('under review editor cannot approve', can_actor_approve_publish, _actor(2, 'Editor'), _entity(status='Under Review'), False),
        ('published reviewer not assigned cannot mark reviewed', can_actor_mark_reviewed, _actor(8, 'Reviewer'), _entity(status='Published'), False),
        ('published editor assigned validator cannot mark reviewed', can_actor_mark_reviewed, _actor(3, 'Editor'), _entity(status='Published'), False),
        ('adr published admin mark reviewed default denied', can_actor_mark_reviewed, _actor(1, 'Admin'), _entity(kind='ADR', status='Published'), False),
        ('restricted ka viewer without group cannot view', can_actor_view_entity, _actor(5, 'Viewer', []), _entity(kind='KA', classification='Restricted', access_group_id=10), False),
        ('restricted ka viewer with group can view', can_actor_view_entity, _actor(5, 'Viewer', [10]), _entity(kind='KA', classification='Restricted', access_group_id=10), True),
        ('draft delete by owner editor allowed', can_actor_delete, _actor(2, 'Editor'), _entity(status='Draft'), True),
        ('published cannot be deleted', can_actor_delete, _actor(1, 'Admin'), _entity(status='Published'), False),
        ('new version rules published editor owner allowed', can_actor_create_new_version, _actor(2, 'Editor'), _entity(status='Published'), True),
        ('new version rules draft denied', can_actor_create_new_version, _actor(2, 'Editor'), _entity(status='Draft'), False),
        ('request changes assigned reviewer allowed', can_actor_request_changes, _actor(3, 'Reviewer'), _entity(status='Under Review'), True),
        ('request changes unassigned reviewer denied', can_actor_request_changes, _actor(6, 'Reviewer'), _entity(status='Under Review'), False),
    ]

    for _name, fn, actor, entity, expected in cases:
        allowed, _reason = fn(actor, entity)
        assert allowed is expected


def test_queue_membership_mapping_core_cases():
    actor_reviewer = _actor(3, 'Reviewer')
    actor_editor = _actor(2, 'Editor')

    under_review = _entity(status='Under Review', owner_actor_id=2, validator_actor_id=3)
    q_reviewer = evaluate_queue_membership(actor_reviewer, under_review)
    assert q_reviewer['Validation Queue'][0] is True

    q_editor = evaluate_queue_membership(actor_editor, under_review)
    assert q_editor['Awaiting Reviewer'][0] is True

    returned = _entity(status='Draft', owner_actor_id=2, validator_actor_id=3, has_pending_feedback=1)
    q_returned = evaluate_queue_membership(actor_editor, returned)
    assert q_returned['Returned for Changes'][0] is True
    assert q_returned['Awaiting Editor'][0] is True
