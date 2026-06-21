import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_km_risk_delete.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def test_delete_km_risk_register_entry_without_status_history(tmp_path, monkeypatch):
    """Regression: delete must succeed even when no status history rows exist.

    Before the fix, km_audit_risk_status_changes was created lazily inside
    insert_km_risk_status_change / list_km_risk_status_history, so a fresh DB
    that only saw insert_km_risk_register_entry followed by
    delete_km_risk_register_entry would raise
    sqlite3.OperationalError: no such table: km_audit_risk_status_changes.
    """
    _reset_db(tmp_path, monkeypatch)
    risk_id = database.insert_km_risk_register_entry(
        knowledge_domain='X',
        risk_description='r',
        risk_type='t',
        likelihood='Low',
        impact='Low',
        mitigation='m',
        owner_actor_id=None,
        status='Open',
        linked_process_id=None,
        created_by_actor_id=None,
    )
    assert risk_id

    assert database.delete_km_risk_register_entry(risk_id) is True
