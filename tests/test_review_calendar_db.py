import sys
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_review_calendar.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def test_review_calendar_queries_and_mark_reviewed_rolls_next_date(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Owner','Editor')")
    owner_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Validator','Reviewer')")
    validator_id = c.lastrowid
    conn.commit()

    pid = database.insert_process(
        'Claims Intake',
        'desc',
        owner_actor_id=owner_id,
        validator_actor_id=validator_id,
        status='Published',
        review_frequency_months=1,
        next_review_date='2020-01-01',
    )
    aid = database.insert_knowledge_asset(
        'ADR-1',
        actor_id=owner_id,
        asset_type='ADR',
        owner_actor_id=owner_id,
        validator_actor_id=validator_id,
        status='Published',
        review_frequency_months=3,
        next_review_date='2030-01-01',
    )

    proc_rows = database.get_review_calendar_process_rows(status='Published', validator_actor_id=validator_id)
    assert any(r['id'] == pid for r in proc_rows)
    assert all(r['status'] == 'Published' for r in proc_rows)

    asset_rows = database.get_review_calendar_asset_rows(status='Published', validator_actor_id=validator_id)
    assert any(r['id'] == aid for r in asset_rows)
    assert all(r['status'] == 'Published' for r in asset_rows)
    assert database.get_review_calendar_process_rows(status='Under Review', validator_actor_id=validator_id) == []
    assert database.get_review_calendar_asset_rows(status='Under Review', validator_actor_id=validator_id) == []

    database.mark_process_reviewed(pid, actor_id=validator_id, context='test')
    proc = database.get_process_by_id(pid)
    assert proc['last_reviewed_at']
    assert proc['next_review_date'] >= date.today().strftime('%Y-%m-%d')

    database.mark_knowledge_asset_reviewed(aid, actor_id=validator_id, context='test')
    asset = database.get_knowledge_asset(aid)
    assert asset['last_reviewed_at']
    assert asset['next_review_date'] >= date.today().strftime('%Y-%m-%d')


def test_build_review_calendar_rows_role_scope_and_windows(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Admin','Admin')")
    admin_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer A','Reviewer')")
    reviewer_a = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer B','Reviewer')")
    reviewer_b = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor_id = c.lastrowid
    conn.commit()

    p_over = database.insert_process(
        'Process overdue', 'desc', owner_actor_id=editor_id, validator_actor_id=reviewer_a,
        status='Published', next_review_date='2000-01-01'
    )
    p_future = database.insert_process(
        'Process upcoming', 'desc', owner_actor_id=editor_id, validator_actor_id=reviewer_a,
        status='Published', next_review_date='2999-01-01'
    )
    p_draft = database.insert_process(
        'Process draft', 'desc', owner_actor_id=editor_id, validator_actor_id=reviewer_a,
        status='Draft', next_review_date='2000-01-01'
    )
    a_over = database.insert_knowledge_asset(
        'ADR overdue', actor_id=admin_id, asset_type='ADR', owner_actor_id=editor_id,
        validator_actor_id=reviewer_b, status='Published', next_review_date='2000-01-01'
    )

    admin_rows = database.build_review_calendar_rows(actor_id=admin_id, role='Admin', scope='global', window='all')
    keys = {(r['entity_kind'], r['entity_id']) for r in admin_rows}
    assert ('Process', p_over) in keys
    assert ('Process', p_future) in keys
    assert ('ADR', a_over) in keys
    assert ('Process', p_draft) not in keys

    reviewer_a_rows = database.build_review_calendar_rows(actor_id=reviewer_a, role='Reviewer', scope='global', window='all')
    reviewer_a_keys = {(r['entity_kind'], r['entity_id']) for r in reviewer_a_rows}
    assert ('Process', p_over) in reviewer_a_keys
    assert ('Process', p_future) in reviewer_a_keys
    assert ('ADR', a_over) not in reviewer_a_keys

    reviewer_overdue = database.build_review_calendar_rows(actor_id=reviewer_a, role='Reviewer', scope='assigned', window='overdue')
    overdue_keys = {(r['entity_kind'], r['entity_id']) for r in reviewer_overdue}
    assert ('Process', p_over) in overdue_keys
    assert ('Process', p_future) not in overdue_keys

    editor_rows = database.build_review_calendar_rows(actor_id=editor_id, role='Editor', scope='assigned', window='all')
    assert editor_rows == []
