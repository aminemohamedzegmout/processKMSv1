import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    if database._conn is not None:
        database._conn.close()
    monkeypatch.setattr(database, 'DB_NAME', str(tmp_path / 'processes_test.db'))
    database._conn = None
    database.init_db()


def test_insert_process_returns_new_row_id(tmp_path, monkeypatch):
    _reset_db(tmp_path, monkeypatch)

    pid1 = database.insert_process('Process A', 'desc a')
    pid2 = database.insert_process('Process B', 'desc b')

    assert isinstance(pid1, int)
    assert isinstance(pid2, int)
    assert pid2 != pid1


def test_cleanup_abandoned_untitled_drafts_deletes_only_old_default_drafts(tmp_path, monkeypatch):
    _reset_db(tmp_path, monkeypatch)

    old_pid = database.insert_process('Untitled process', '', status='Draft', version='v1.0', classification='Internal')
    keep_pid = database.insert_process('Untitled process 2', '', status='Draft', version='v1.0', classification='Internal')

    c = database.get_connection().cursor()
    c.execute(
        """
        UPDATE audit_log
           SET ts=datetime('now', '-8 days')
         WHERE entity_type='process' AND entity_id=? AND action='CREATE'
        """,
        (old_pid,),
    )
    database.get_connection().commit()

    database.cleanup_abandoned_untitled_drafts(days=7)

    assert database.get_process_by_id(old_pid) is None
    assert database.get_process_by_id(keep_pid) is not None
