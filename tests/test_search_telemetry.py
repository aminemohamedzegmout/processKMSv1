import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_processes.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def test_search_processes_matches_name_description_and_task_label(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO processes(name, description, status, version, classification) VALUES(?,?,?,?,?)", (
        'Claims Intake', 'Handles claims submission', 'Published', 'v2.1', 'Internal'
    ))
    pid = c.lastrowid
    c.execute("INSERT INTO actors(name) VALUES('Alice')")
    actor_id = c.lastrowid
    c.execute(
        "INSERT INTO tasks(process_id, actor_id, category, subtype, label, classification) VALUES(?,?,?,?,?,?)",
        (pid, actor_id, 'Task', 'User Task', 'Escalation Review', 'Internal'),
    )
    conn.commit()

    by_name = database.search_processes('Claims')
    by_desc = database.search_processes('submission')
    by_task = database.search_processes('Escalation')

    assert by_name and by_name[0]['process_id'] == pid
    assert by_desc and by_desc[0]['process_id'] == pid
    assert by_task and by_task[0]['process_id'] == pid


def test_feedback_and_retrieval_persist_rows(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name) VALUES('Bob')")
    actor_id = c.lastrowid
    c.execute("INSERT INTO processes(name, description) VALUES(?,?)", ('Onboarding', 'HR onboarding flow'))
    process_id = c.lastrowid
    conn.commit()

    database.insert_retrieval_metric(actor_id, 'onboard', 1.23, process_id, asset_type='process')
    database.insert_search_feedback(actor_id, 'onboard', 1, process_id=process_id)

    retrieval = c.execute(
        "SELECT actor_id, query, seconds_to_open, process_id, asset_type, ts FROM retrieval_metrics"
    ).fetchone()
    feedback = c.execute(
        "SELECT actor_id, query, solved, process_id, ts FROM search_feedback"
    ).fetchone()

    assert retrieval[:5] == (actor_id, 'onboard', 1.23, process_id, 'process')
    assert 'T' in retrieval[5]
    assert feedback[:4] == (actor_id, 'onboard', 1, process_id)
    assert 'T' in feedback[4]
