import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_timeline.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def test_item_timeline_contains_normalized_governance_events(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Editor','Editor')")
    editor = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer','Reviewer')")
    reviewer = c.lastrowid
    conn.commit()

    pid = database.insert_process('P1', 'desc', actor_id=editor, owner_actor_id=editor, validator_actor_id=reviewer)
    database.update_process_status(pid, 'Under Review', actor_id=editor)
    database.add_review_comment('process', pid, 'Under Review', 'Draft', reviewer, 'Please add governance details')
    database.update_process_status(pid, 'Draft', actor_id=reviewer)
    database.update_process_status(pid, 'Published', actor_id=reviewer)
    database.mark_process_reviewed(pid, actor_id=reviewer)

    events = database.get_item_timeline('process', pid)
    types = [e['event_type'] for e in events]
    assert 'Created' in types
    assert 'Submitted for Review' in types
    assert 'Approved / Published' in types
    assert 'Marked Reviewed' in types
    assert 'Request Changes' in types
