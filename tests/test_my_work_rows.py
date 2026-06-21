import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    if database._conn is not None:
        database._conn.close()
    monkeypatch.setattr(database, 'DB_NAME', str(tmp_path / 'my_work_test.db'))
    database._conn = None
    database.init_db()


def test_get_my_work_rows_grouping(tmp_path, monkeypatch):
    _reset_db(tmp_path, monkeypatch)

    reviewer_id = database.insert_employee('Reviewer', 'reviewer@example.com', 'Dept', 'Inst', role='Reviewer')
    editor_id = database.insert_employee('Editor', 'editor@example.com', 'Dept', 'Inst', role='Editor')

    p_review = database.insert_process('Needs review', 'd', status='Under Review', owner_actor_id=editor_id, validator_actor_id=reviewer_id)
    p_draft = database.insert_process('My draft', 'd', status='Draft', owner_actor_id=reviewer_id, validator_actor_id=editor_id)
    p_fb = database.insert_process('Fix me', 'd', status='Draft', owner_actor_id=reviewer_id, validator_actor_id=editor_id, has_pending_feedback=1)

    a_review = database.insert_knowledge_asset('ADR review', '', asset_type='ADR', status='Under Review', owner_actor_id=editor_id, validator_actor_id=reviewer_id)
    a_draft = database.insert_knowledge_asset('ADR draft', '', asset_type='ADR', status='Draft', owner_actor_id=reviewer_id, validator_actor_id=editor_id)
    a_fb = database.insert_knowledge_asset('KA fix', '', asset_type='KA', status='Draft', owner_actor_id=reviewer_id, validator_actor_id=editor_id, has_pending_feedback=1)

    p_over = database.insert_process('Published stale', 'd', status='Published', owner_actor_id=editor_id, validator_actor_id=reviewer_id, next_review_date='2000-01-01')
    a_over = database.insert_knowledge_asset('ADR stale', '', asset_type='ADR', status='Published', owner_actor_id=editor_id, validator_actor_id=reviewer_id, next_review_date='2000-01-01')

    rows = database.get_my_work_rows(reviewer_id)

    assert {r['id'] for r in rows['waiting_review'] if r['item_type'] == 'process'} == {p_review}
    assert {r['id'] for r in rows['waiting_review'] if r['item_type'] == 'asset'} == {a_review}

    draft_process_ids = {r['id'] for r in rows['drafts'] if r['item_type'] == 'process'}
    assert p_draft in draft_process_ids
    assert p_fb in draft_process_ids

    feedback_ids = {r['id'] for r in rows['feedback']}
    assert p_fb in feedback_ids
    assert a_fb in feedback_ids

    overdue_ids = {(r['item_type'], r['id']) for r in rows['overdue']}
    assert ('process', p_over) in overdue_ids
    assert ('asset', a_over) in overdue_ids

    assert a_draft in {r['id'] for r in rows['drafts'] if r['item_type'] == 'asset'}


def test_bookmark_rows_and_lookup(tmp_path, monkeypatch):
    _reset_db(tmp_path, monkeypatch)

    actor_id = database.insert_employee('Viewer', 'viewer@example.com', 'Dept', 'Inst', role='Viewer')
    pid = database.insert_process('Bookmarked process', 'd')
    aid = database.insert_knowledge_asset('Bookmarked asset', '', asset_type='KA')

    assert database.bookmark_feature_enabled()
    assert not database.has_bookmark(actor_id, 'process', pid)

    database.add_bookmark(actor_id, 'process', pid)
    database.add_bookmark(actor_id, 'asset', aid)

    assert database.has_bookmark(actor_id, 'process', pid)
    assert database.has_bookmark(actor_id, 'asset', aid)

    rows = database.get_bookmark_rows(actor_id, limit=20)
    keys = {(r['item_type'], r['id']) for r in rows}
    assert ('process', pid) in keys
    assert ('asset', aid) in keys

    database.remove_bookmark(actor_id, 'process', pid)
    assert not database.has_bookmark(actor_id, 'process', pid)
