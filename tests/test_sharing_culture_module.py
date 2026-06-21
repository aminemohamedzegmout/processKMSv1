import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database
from policy import sharing_policy


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_sharing.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def _seed_people(conn):
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Viewer','Viewer')")
    viewer_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer','Reviewer')")
    reviewer_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Admin','Admin')")
    admin_id = c.lastrowid
    conn.commit()
    return viewer_id, editor_id, reviewer_id, admin_id


def test_onboarding_visibility_and_completion_tracking(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    viewer_id, _editor_id, _reviewer_id, admin_id = _seed_people(conn)
    database.create_onboarding_item({'title': 'Start with Search', 'target_roles': 'Viewer', 'display_order': 1}, actor_id=admin_id)
    database.create_onboarding_item({'title': 'Editor-only routine', 'target_roles': 'Editor', 'display_order': 2}, actor_id=admin_id)

    viewer_items = database.list_onboarding_items_for_actor(actor_id=viewer_id, role='Viewer')
    assert len(viewer_items) == 1
    assert viewer_items[0]['title'] == 'Start with Search'

    database.mark_onboarding_complete(viewer_id, viewer_items[0]['id'])
    viewer_items_after = database.list_onboarding_items_for_actor(actor_id=viewer_id, role='Viewer')
    assert viewer_items_after[0]['is_completed'] == 1


def test_routine_visibility_and_community_membership_persistence(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    viewer_id, editor_id, reviewer_id, _admin_id = _seed_people(conn)

    database.create_contribution_routine({'title': 'All staff routine', 'scope_type': 'All', 'status': 'Active'}, actor_id=editor_id)
    routine_id = database.create_contribution_routine({'title': 'Reviewer routine', 'scope_type': 'Role', 'scope_value': 'Reviewer', 'status': 'Active'}, actor_id=editor_id)

    viewer_rows = database.list_active_routines_for_actor(actor_id=viewer_id, role='Viewer')
    reviewer_rows = database.list_active_routines_for_actor(actor_id=reviewer_id, role='Reviewer')
    assert len(viewer_rows) == 1
    assert len(reviewer_rows) == 2

    database.add_routine_participant(routine_id, reviewer_id)
    community_id = database.create_community_group({'title': 'Procurement CoP', 'domain_theme': 'Procurement', 'facilitator_actor_id': reviewer_id}, actor_id=reviewer_id)
    database.add_community_member(community_id, reviewer_id)
    communities = database.list_communities(active_only=True)
    assert communities[0]['member_count'] == 1


def test_feedback_resolution_and_recognition(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    viewer_id, _editor_id, reviewer_id, _admin_id = _seed_people(conn)

    fid = database.create_feedback_entry({'title': 'Search tags are unclear', 'category': 'findability', 'submitted_by_actor_id': viewer_id}, actor_id=viewer_id)
    rows = database.list_feedback_entries(role='Viewer', actor_id=viewer_id)
    assert len(rows) == 1

    database.set_feedback_status(fid, status='Resolved', assigned_to_actor_id=reviewer_id, resolution_notes='Added synonym guidance', actor_id=reviewer_id)
    reviewer_rows = database.list_feedback_entries(role='Reviewer', actor_id=reviewer_id, status='Resolved')
    assert reviewer_rows[0]['status'] == 'Resolved'

    rid = database.create_recognition_entry({'actor_id': viewer_id, 'title': 'Helpful feedback', 'reason': 'Improved search ontology', 'created_by_actor_id': reviewer_id}, actor_id=reviewer_id)
    recognition = database.list_recognition_entries(limit=5)
    assert recognition[0]['id'] == rid


def test_sharing_policy_permissions():
    assert sharing_policy.can_manage_onboarding('Admin')[0]
    assert not sharing_policy.can_manage_onboarding('Editor')[0]
    assert sharing_policy.can_manage_routines('Editor')[0]
    assert not sharing_policy.can_manage_routines('Viewer')[0]
    assert sharing_policy.can_resolve_feedback('Reviewer')[0]
    assert not sharing_policy.can_issue_recognition('Viewer')[0]
    assert sharing_policy.can_propose_feedback_promotion('Editor', 'ImprovementAction')[0]
    assert not sharing_policy.can_propose_feedback_promotion('Viewer', 'StrategyCandidate')[0]
    assert sharing_policy.can_review_feedback_promotion('Reviewer')[0]


def test_feedback_promotion_and_improvement_action_flow(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    viewer_id, editor_id, reviewer_id, _admin_id = _seed_people(conn)

    fid = database.create_feedback_entry(
        {
            'title': 'Outdated SOP references',
            'description': 'Multiple broken references in onboarding SOP',
            'category': 'content quality',
            'submitted_by_actor_id': viewer_id,
        },
        actor_id=viewer_id,
    )

    pid = database.create_feedback_promotion(
        {
            'feedback_entry_id': fid,
            'promotion_type': 'ImprovementAction',
            'created_by_actor_id': editor_id,
            'assigned_to_actor_id': reviewer_id,
            'rationale': 'Repeated issue observed in onboarding.',
        },
        actor_id=editor_id,
    )

    result = database.review_feedback_promotion(
        pid,
        decision='approve',
        actor_id=reviewer_id,
        review_notes='Create corrective action and track to closure.',
        execution_payload={
            'title': 'Fix SOP references',
            'description': 'Correct link catalog and validate screenshots.',
            'owner_actor_id': editor_id,
            'due_date': '2026-06-01',
        },
    )
    assert result['linked_entity_type'] == 'km_improvement_action'

    promotions = database.list_feedback_promotions(feedback_entry_id=fid)
    assert promotions[0]['status'] == 'Executed'
    assert promotions[0]['linked_entity_id'] == result['linked_entity_id']

    actions = database.list_improvement_actions(owner_actor_id=editor_id)
    assert actions[0]['feedback_entry_id'] == fid
    assert actions[0]['status'] == 'Open'

    database.set_improvement_action_status(actions[0]['id'], 'Closed', actor_id=reviewer_id, closure_notes='Validated in production.')
    closed_actions = database.list_improvement_actions(status='Closed')
    assert closed_actions[0]['closed_at']

    audit_rows = database.query_audit_logs(entity_type='km_feedback_promotion', limit=50)
    assert any(r[5] == pid for r in audit_rows)
