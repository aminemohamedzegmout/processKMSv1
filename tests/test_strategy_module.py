import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database
from policy import strategy_policy
from services.evidence_service import build_strategy_evidence_payload


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_strategy.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def _seed_people(conn):
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer','Reviewer')")
    reviewer_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Admin','Admin')")
    admin_id = c.lastrowid
    conn.commit()
    return editor_id, reviewer_id, admin_id


def test_strategy_creation_and_children_persistence(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, _admin_id = _seed_people(conn)
    sid = database.create_strategy({'title': 'KM 2026', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)

    database.add_strategy_objective(sid, {'objective_title': 'Improve reuse', 'target_metric_name': 'reuse_rate', 'target_value': 75, 'status': 'In Progress'}, actor_id=editor_id)
    database.add_strategy_roadmap_item(sid, {'phase': 'Phase 1', 'title': 'Baseline audit', 'status': 'Planned'}, actor_id=editor_id)

    assert database.get_strategy(sid)['title'] == 'KM 2026'
    assert len(database.list_strategy_objectives(sid)) == 1
    assert len(database.list_strategy_roadmap_items(sid)) == 1


def test_strategy_lifecycle_and_single_active_rule(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, _admin_id = _seed_people(conn)

    sid1 = database.create_strategy({'title': 'S1', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)
    database.transition_strategy_status(sid1, 'Under Review', actor_id=editor_id)
    database.transition_strategy_status(sid1, 'Active', actor_id=reviewer_id)

    sid2 = database.create_strategy({'title': 'S2', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)
    database.transition_strategy_status(sid2, 'Under Review', actor_id=editor_id)
    database.transition_strategy_status(sid2, 'Active', actor_id=reviewer_id)

    s1 = database.get_strategy(sid1)
    s2 = database.get_strategy(sid2)
    assert s1['status'] == 'Superseded'
    assert s2['status'] == 'Active'


def test_strategy_permission_and_request_changes_behavior(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, admin_id = _seed_people(conn)
    sid = database.create_strategy({'title': 'S', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)
    strategy = database.get_strategy(sid)

    assert strategy_policy.can_edit_strategy('Editor', strategy)[0]
    assert not strategy_policy.can_edit_strategy('Viewer', strategy)[0]

    database.transition_strategy_status(sid, 'Under Review', actor_id=editor_id)
    review_item = database.get_strategy(sid)
    assert strategy_policy.can_request_changes('Reviewer', review_item, actor_id=reviewer_id)[0]
    assert strategy_policy.can_activate('Reviewer', review_item, actor_id=reviewer_id)[0]
    assert not strategy_policy.can_archive('Reviewer', review_item)[0]
    assert strategy_policy.can_archive('Admin', review_item)[0]

    database.transition_strategy_status(sid, 'Draft', actor_id=reviewer_id, comments='Need clearer roadmap')
    logs = database.list_strategy_review_log(sid)
    assert any('Need clearer roadmap' in (r.get('comments') or '') for r in logs)


def test_strategy_audit_evidence_payload(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, _admin_id = _seed_people(conn)
    sid = database.create_strategy({'title': 'Evidence Strategy', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)
    database.add_strategy_domain(sid, {'domain_or_process_name': 'Admissions', 'priority': 'High', 'status': 'Planned'}, actor_id=editor_id)
    database.add_strategy_kpi_target(sid, {'metric_name': 'review_cycle_days', 'target_value': 20, 'cadence': 'Monthly'}, actor_id=editor_id)
    database.transition_strategy_status(sid, 'Under Review', actor_id=editor_id)

    evidence = build_strategy_evidence_payload(sid)
    assert evidence['strategy']['id'] == sid
    assert len(evidence['priority_domains']) == 1
    assert len(evidence['kpi_targets']) == 1
    assert evidence['review_log']
    assert evidence['feedback_strategy_candidates'] == []

    audit_rows = database.query_audit_logs(entity_type='km_strategy', limit=50)
    assert any(r[5] == sid for r in audit_rows)


def test_strategy_candidate_from_feedback_incorporation(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, _admin_id = _seed_people(conn)
    sid = database.create_strategy({'title': 'Evidence Strategy', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)
    fid = database.create_feedback_entry({'title': 'Need stronger taxonomy strategy', 'category': 'findability', 'submitted_by_actor_id': editor_id}, actor_id=editor_id)
    pid = database.create_feedback_promotion(
        {
            'feedback_entry_id': fid,
            'promotion_type': 'StrategyCandidate',
            'created_by_actor_id': editor_id,
            'assigned_to_actor_id': reviewer_id,
            'rationale': 'Findability trend appears in multiple teams.',
        },
        actor_id=editor_id,
    )
    database.review_feedback_promotion(
        pid,
        decision='approve',
        actor_id=reviewer_id,
        execution_payload={'title': 'Taxonomy uplift objective', 'summary': 'Cross-institution taxonomy refinement', 'strategy_id': sid},
    )
    candidates = database.list_strategy_candidates(strategy_id=sid)
    assert len(candidates) == 1
    assert candidates[0]['disposition'] == 'Pending Strategy Review'
    database.set_strategy_candidate_disposition(candidates[0]['id'], 'Incorporated', actor_id=reviewer_id, strategy_id=sid)

    evidence = build_strategy_evidence_payload(sid)
    assert evidence['feedback_strategy_candidates'][0]['disposition'] == 'Incorporated'
