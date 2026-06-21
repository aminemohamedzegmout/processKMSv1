import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from types import SimpleNamespace

import governance


def test_normalize_role_variants():
    assert governance.normalize_role(None) == 'Viewer'
    assert governance.normalize_role('admin') == 'Admin'
    assert governance.normalize_role(' ADMIN ') == 'Admin'
    assert governance.normalize_role('editor') == 'Editor'
    assert governance.normalize_role('reviewer') == 'Reviewer'
    assert governance.normalize_role('viewer') == 'Viewer'
    assert governance.normalize_role('unknown') == 'Viewer'


def test_normalize_status_variants():
    assert governance.normalize_status(None) == 'Draft'
    assert governance.normalize_status('draft') == 'Draft'
    assert governance.normalize_status(' DRAFT ') == 'Draft'
    assert governance.normalize_status('under review') == 'Under Review'
    assert governance.normalize_status('UNDER   REVIEW') == 'Under Review'
    assert governance.normalize_status('published') == 'Published'
    assert governance.normalize_status('superseded') == 'Superseded'
    assert governance.normalize_status('retired') == 'Retired'
    assert governance.normalize_status('unknown') == 'Draft'


def test_get_current_user_reads_db_role(monkeypatch):
    monkeypatch.setattr(governance, 'get_employee_role', lambda actor_id: ' reviewer ')
    actor_id, role = governance.get_current_user(SimpleNamespace(current_user_actor_id=7))
    assert actor_id == 7
    assert role == 'Reviewer'


def test_submit_and_publish_permissions_messages_semantics():
    draft = {'status': 'Draft'}
    review = {'status': 'Under Review', 'owner_actor_id': 1, 'validator_actor_id': 2, 'effective_date': '2026-01-01'}

    assert governance.can_submit_for_review(draft, 1, 'Editor')
    assert governance.can_submit_for_review(draft, 1, 'Admin')
    assert not governance.can_submit_for_review(draft, 1, 'Reviewer')

    assert governance.can_approve_publish(review, 2, 'Reviewer')
    assert governance.can_approve_publish(review, 1, 'Admin')
    assert not governance.can_approve_publish(review, 1, 'Editor')


def test_admin_delete_only_draft():
    assert governance.can_delete_process({'status': 'Draft'}, 1, 'Admin')
    assert not governance.can_delete_process({'status': 'Published'}, 1, 'Admin')
    assert not governance.can_delete_process({'status': 'Draft'}, 1, 'Editor')


def test_explain_publish_missing_fields_message_contains_requirements():
    allowed, reason = governance.explain_approve_publish({'status': 'Under Review'}, 'Reviewer')
    assert not allowed
    assert 'complete governance metadata' in reason
    assert 'owner' in reason and 'validator' in reason and 'effective_date' in reason


def test_explain_delete_mentions_status_and_roles():
    allowed, reason = governance.explain_delete_process({'status': 'Published'}, 'Admin')
    assert not allowed
    assert 'Action delete is not allowed in status Published.' == reason


def test_explain_save_process_respects_actor_id_for_editor_owner():
    """Regression: when refresh_permissions_ui runs after Editor clicks New, the
    draft payload pre-fills owner_actor_id with the Editor's own id. Without
    actor_id, explain_save_process used to return False with reason
    'Draft can only be edited by owner/editor.' — disabling Save in the UI
    even though can_save_process(...) said True. The two helpers must agree."""
    process = {
        'id': None,
        'status': 'Draft',
        'owner_actor_id': 42,
        'classification': 'Internal',
    }

    # Without actor_id (legacy call): Editor cannot prove ownership, so the
    # explainer is conservative.
    allowed_no_actor, _ = governance.explain_save_process(process, 'Editor')
    assert not allowed_no_actor

    # With actor_id passed through, the explainer agrees with can_save_process.
    allowed_with_actor, reason_with_actor = governance.explain_save_process(
        process, 'Editor', actor_id=42
    )
    assert allowed_with_actor, reason_with_actor
    assert governance.can_save_process(process, 42, 'Editor')

    # Defensive: Viewer is still blocked even with their own owner id.
    viewer_allowed, _ = governance.explain_save_process(
        process, 'Viewer', actor_id=42
    )
    assert not viewer_allowed


def test_hard_mode_view_rules_confidential_and_restricted(monkeypatch):
    monkeypatch.setattr(governance, 'get_access_groups_for_actor', lambda actor_id: {2} if actor_id == 7 else set())
    monkeypatch.setattr(governance, 'get_access_groups', lambda: [(2, 'Finance')])

    confidential = {'classification': 'Confidential', 'access_group_id': 2}
    restricted = {'classification': 'Restricted', 'access_group_id': 2}

    assert governance.can_view_process(confidential, 1, 'Admin')[0]
    assert governance.can_view_process(confidential, 7, 'Viewer')[0]
    denied_conf, denied_conf_reason = governance.can_view_process(confidential, 8, 'Viewer')
    assert not denied_conf
    assert 'matching access group' in denied_conf_reason

    assert governance.can_view_process(restricted, 1, 'Admin')[0]
    assert governance.can_view_process(restricted, 7, 'Reviewer')[0]
    allowed_editor, reason_editor = governance.can_view_process(restricted, 7, 'Editor')
    assert allowed_editor
    assert 'required access group' in reason_editor


def test_edit_requires_view_permission(monkeypatch):
    monkeypatch.setattr(governance, 'can_view_process', lambda process, actor_id, role: (False, 'Restricted'))
    assert not governance.can_edit_process({'status': 'Draft'}, 1, 'Admin')
    assert not governance.can_edit_tasks({'status': 'Draft'}, 1, 'Editor')[0]
    assert not governance.can_save_process({'status': 'Draft'}, 1, 'Editor')


def test_task_edit_permissions_status_and_role_matrix():
    assert governance.can_edit_tasks({'status': 'draft'}, 1, ' editor ')[0]
    assert governance.can_edit_tasks({'status': 'DRAFT'}, 1, 'Admin')[0]
    assert not governance.can_edit_tasks({'status': 'Under Review'}, 1, 'Editor')[0]
    assert not governance.can_edit_tasks({'status': 'Published'}, 1, 'Editor')[0]
    assert not governance.can_edit_tasks({'status': 'Draft'}, 1, 'Viewer')[0]


def test_can_edit_tasks_returns_tuple_and_checks_view(monkeypatch):
    monkeypatch.setattr(governance, 'can_view_process', lambda process, actor_id, role: (True, 'Allowed'))
    allowed, reason = governance.can_edit_tasks({'status': 'Draft'}, 1, 'Editor')
    assert isinstance(allowed, bool)
    assert isinstance(reason, str)
    assert allowed

    monkeypatch.setattr(governance, 'can_view_process', lambda process, actor_id, role: (False, 'Restricted'))
    denied, denied_reason = governance.can_edit_tasks({'status': 'Draft'}, 1, 'Editor')
    assert not denied
    assert 'Restricted' in denied_reason


def test_can_actor_mark_reviewed_assignment_matrix(monkeypatch):
    monkeypatch.setattr(governance, 'can_view_process', lambda process, actor_id, role: (True, 'ok'))
    monkeypatch.setattr(governance, 'can_view_asset', lambda asset, actor_id, role: (True, 'ok'))

    process = {
        'id': 1,
        'status': 'Published',
        'owner_actor_id': 3,
        'validator_actor_id': 3,
        'next_review_date': '2026-04-13',
        'classification': 'Internal',
    }
    denied, denied_reason = governance.can_actor_mark_reviewed(4, 'Reviewer', 'Process', process)
    assert not denied
    assert denied_reason == 'assigned_validator_is_different_actor'

    allowed_editor, reason_editor = governance.can_actor_mark_reviewed(3, 'Editor', 'Process', process)
    assert not allowed_editor
    assert reason_editor == 'role_not_allowed_for_mark_reviewed'

    denied_admin, reason_admin = governance.can_actor_mark_reviewed(9, 'Admin', 'Process', process)
    assert not denied_admin
    assert reason_admin == 'assigned_validator_is_different_actor'

    allow_admin_override, override_reason = governance.can_actor_mark_reviewed(9, 'Admin', 'Process', process, allow_admin_override=True)
    assert allow_admin_override
    assert override_reason in ('admin_override', 'assigned_validator_match')

    draft = dict(process, status='Draft')
    under_review = dict(process, status='Under Review')
    assert governance.can_actor_mark_reviewed(3, 'Editor', 'Process', draft)[1] == 'status_not_published'
    assert governance.can_actor_mark_reviewed(3, 'Editor', 'Process', under_review)[1] == 'status_not_published'

    adr = dict(process, asset_type='ADR')
    ka = dict(process, asset_type='KA')
    assert governance.can_actor_mark_reviewed(4, 'Reviewer', 'ADR', adr)[1] == 'assigned_validator_is_different_actor'
    assert governance.can_actor_mark_reviewed(3, 'Reviewer', 'KA', ka)[0]
