import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_evidence.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def test_process_evidence_identity_and_metadata(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer','Reviewer')")
    reviewer = c.lastrowid
    conn.commit()

    pid = database.insert_process('P-Policy', 'desc', actor_id=editor, owner_actor_id=editor, validator_actor_id=reviewer)
    proc = database.get_process_by_id(pid)
    database.update_process(pid, proc['name'], proc.get('description') or '', actor_id=editor, effective_date='2026-01-01', next_review_date='2026-07-01')
    ev = database.build_item_evidence('Process', pid, actor_id=editor)

    assert ev['identity']['type'] == 'Process'
    assert ev['identity']['id'] == pid
    assert 'owner' in ev['ownership']
    assert ev['dates']['effective_date'] == '2026-01-01'


def test_adr_evidence_includes_request_changes(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer','Reviewer')")
    reviewer = c.lastrowid
    conn.commit()

    aid = database.insert_knowledge_asset('ADR One', actor_id=editor, asset_type='ADR', owner_actor_id=editor, validator_actor_id=reviewer)
    database.update_knowledge_asset_status(aid, 'Under Review', actor_id=editor)
    database.add_review_comment('asset', aid, 'Under Review', 'Draft', reviewer, 'Please justify the decision in more depth')
    database.update_knowledge_asset_status(aid, 'Draft', actor_id=reviewer)

    ev = database.build_item_evidence('ADR', aid, actor_id=editor)
    assert ev['review_feedback']['request_changes_history']


def test_ka_evidence_helpful_not_helpful(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Viewer','Viewer')")
    viewer = c.lastrowid
    conn.commit()

    aid = database.insert_knowledge_asset('KA One', actor_id=editor, asset_type='KA', owner_actor_id=editor, validator_actor_id=editor)
    database.insert_ka_feedback(viewer, aid, 'q1', 1, 'helpful')
    database.insert_ka_feedback(viewer, aid, 'q2', 0, 'not helpful')
    ev = database.build_item_evidence('KA', aid, actor_id=editor)

    assert len(ev['review_feedback']['ka_feedback']) == 2
    assert any(x['helpful'] for x in ev['review_feedback']['ka_feedback'])
    assert any(not x['helpful'] for x in ev['review_feedback']['ka_feedback'])


def test_export_and_queue_exports_and_visibility(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Admin','Admin')")
    admin = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer','Reviewer')")
    reviewer = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Viewer','Viewer')")
    viewer = c.lastrowid
    conn.commit()

    gid = database.create_access_group('Restricted')
    pid = database.insert_process('Restricted Proc', 'desc', actor_id=admin, owner_actor_id=admin, validator_actor_id=reviewer, access_group_id=gid, classification='Restricted')
    database.update_process_status(pid, 'Under Review', actor_id=admin)
    database.add_review_comment('process', pid, 'Under Review', 'Draft', reviewer, 'Need fixes before publish')
    database.update_process_status(pid, 'Draft', actor_id=reviewer)

    out = tmp_path / 'evidence.md'
    database.export_item_evidence('Process', pid, str(out), actor_id=admin)
    assert out.exists()

    qout = tmp_path / 'returned.csv'
    database.export_queue_evidence('Returned for Changes', str(qout), actor_id=admin)
    assert qout.exists()

    sout = tmp_path / 'snapshot.md'
    database.export_governance_compliance_snapshot(str(sout), actor_id=admin)
    assert sout.exists()

    try:
        database.build_item_evidence('Process', pid, actor_id=viewer)
        denied = False
    except PermissionError:
        denied = True
    assert denied


def test_evidence_actionability_uses_true_allowed_workflow_actions(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Viewer','Viewer')")
    viewer = c.lastrowid
    conn.commit()

    pid = database.insert_process('Viewer-visible draft', 'desc', actor_id=editor, owner_actor_id=editor, status='Draft', classification='Internal')

    ev = database.build_item_evidence('Process', pid, actor_id=viewer)
    assert ev['governance_snapshot']['is_actionable_by_current_actor'] is False
    assert ev['governance_snapshot']['not_actionable_reason']
    assert ev['current_position']['actionable_actions'] == {}


def test_evidence_queue_mapping_uses_canonical_governance_gap_label(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Admin','Admin')")
    admin = c.lastrowid
    conn.commit()

    pid = database.insert_process(
        'Published missing validator',
        'desc',
        actor_id=admin,
        owner_actor_id=admin,
        validator_actor_id=None,
        status='Published',
        next_review_date='2030-01-01',
        classification='Internal',
    )

    ev = database.build_item_evidence('Process', pid, actor_id=admin)
    assert ev['current_position']['queue'] == 'Governance Gap'
