import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database
from services.evidence_service import (
    build_feedback_promotion_dossier_payload,
    build_framework_implementation_summary_payload,
    build_unified_governance_snapshot_payload,
)


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_framework_hardening.db'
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


def test_feedback_promotion_dossier_export_and_audit_input_disposition(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, _admin_id = _seed_people(conn)
    fid = database.create_feedback_entry({'title': 'Need audit trail for stale process', 'category': 'workflow', 'submitted_by_actor_id': editor_id}, actor_id=editor_id)
    pid = database.create_feedback_promotion(
        {
            'feedback_entry_id': fid,
            'promotion_type': 'AuditInput',
            'created_by_actor_id': editor_id,
            'assigned_to_actor_id': reviewer_id,
            'rationale': 'Recurring governance gap should be audited.',
        },
        actor_id=editor_id,
    )
    result = database.review_feedback_promotion(pid, decision='approve', actor_id=reviewer_id, review_notes='Capture as audit signal')
    assert result['linked_entity_type'] == 'km_audit_input'

    audit_input_id = result['linked_entity_id']
    database.set_audit_input_disposition(
        audit_input_id,
        disposition='Accepted into Audit Backlog',
        actor_id=reviewer_id,
        rationale='Meets recurring threshold and requires audit follow-up.',
    )
    ai = database.get_audit_input(audit_input_id)
    assert ai['disposition'] == 'Accepted into Audit Backlog'
    assert ai['status'] == 'Accepted'

    dossier = build_feedback_promotion_dossier_payload(feedback_entry_id=fid)
    assert dossier['feedback']['id'] == fid
    assert dossier['promotions'][0]['promotion_type'] == 'AuditInput'
    assert dossier['promotions'][0]['audit_input']['disposition'] == 'Accepted into Audit Backlog'


def test_strategy_candidate_rationale_and_improvement_closure_metadata(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, _admin_id = _seed_people(conn)
    sid = database.create_strategy({'title': 'Hardening Strategy', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)

    fid = database.create_feedback_entry({'title': 'Need stronger strategy objective mapping', 'category': 'findability', 'submitted_by_actor_id': editor_id}, actor_id=editor_id)
    pid = database.create_feedback_promotion(
        {
            'feedback_entry_id': fid,
            'promotion_type': 'StrategyCandidate',
            'created_by_actor_id': editor_id,
            'assigned_to_actor_id': reviewer_id,
            'rationale': 'Observed in repeated feedback loops.',
        },
        actor_id=editor_id,
    )
    database.review_feedback_promotion(
        pid,
        decision='approve',
        actor_id=reviewer_id,
        review_notes='Create candidate linked to active strategy.',
        execution_payload={'title': 'Objective taxonomy hardening', 'strategy_id': sid, 'disposition_rationale': 'Aligned to strategic objective gap.'},
    )
    candidate = database.list_strategy_candidates(strategy_id=sid)[0]
    database.set_strategy_candidate_disposition(candidate['id'], 'Incorporated', actor_id=reviewer_id, notes='Accepted into strategy refresh cycle.', strategy_id=sid)
    refreshed = database.list_strategy_candidates(strategy_id=sid)[0]
    assert refreshed['disposition'] == 'Incorporated'
    assert refreshed['disposition_rationale']
    assert refreshed['reviewed_at']

    fid2 = database.create_feedback_entry({'title': 'SOP outdated references', 'category': 'content quality', 'submitted_by_actor_id': editor_id}, actor_id=editor_id)
    pid2 = database.create_feedback_promotion(
        {
            'feedback_entry_id': fid2,
            'promotion_type': 'ImprovementAction',
            'created_by_actor_id': editor_id,
            'assigned_to_actor_id': reviewer_id,
            'rationale': 'Fix documents and verify closure evidence.',
        },
        actor_id=editor_id,
    )
    database.review_feedback_promotion(
        pid2,
        decision='approve',
        actor_id=reviewer_id,
        execution_payload={'title': 'Correct SOP references', 'owner_actor_id': editor_id, 'due_date': '2026-06-01'},
    )
    action = database.list_improvement_actions(owner_actor_id=editor_id)[0]
    database.set_improvement_action_status(
        action['id'],
        status='Closed',
        actor_id=reviewer_id,
        closure_notes='Resolved with publication update.',
        closure_category='resolved',
    )
    closed = database.list_improvement_actions(status='Closed', owner_actor_id=editor_id)[0]
    assert closed['closure_category'] == 'resolved'
    assert closed['closed_at']


def test_unified_snapshot_and_framework_summary(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    editor_id, reviewer_id, _admin_id = _seed_people(conn)
    sid = database.create_strategy({'title': 'Active Strategy', 'owner_actor_id': editor_id, 'reviewer_actor_id': reviewer_id}, actor_id=editor_id)
    database.transition_strategy_status(sid, 'Under Review', actor_id=editor_id)
    database.transition_strategy_status(sid, 'Active', actor_id=reviewer_id)

    snapshot = build_unified_governance_snapshot_payload(actor_id=reviewer_id)
    assert 'governance_compliance' in snapshot
    assert 'promotion_metrics' in snapshot
    assert 'sharing_culture' in snapshot

    summary = build_framework_implementation_summary_payload(actor_id=reviewer_id)
    assert 'strategy' in summary
    assert 'audit_improvement_loop' in summary
    assert 'evidence_traceability' in summary
