"""Audit-logging coverage for maturity assessment update / delete.

The new ``update_maturity_assessment`` and ``delete_maturity_assessment``
helpers must record an UPDATE / DELETE entry in the audit log so the
maturity history changes leave the same governance trail as the
``insert_maturity_assessment`` create event would (matching the pattern
used by ``update_disposal_record`` / ``update_legal_handling_entry``).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_maturity_audit.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def _seed_admin(conn):
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Admin','Admin')")
    admin_id = c.lastrowid
    conn.commit()
    return admin_id


def _seed_assessment(admin_id):
    database.insert_maturity_assessment({
        'assessment_date': '2026-04-01',
        'current_level': 1,
        'level_label': 'Level 1 - Repeatable (Controlled basics)',
        'evidence_summary': 'Initial baseline.',
        'risks_identified': 'Low engagement.',
        'next_focus': 'Establish governance.',
        'assessed_by_actor_id': admin_id,
    })
    c = database.get_connection().cursor()
    row = c.execute(
        'SELECT id FROM km_maturity_assessments ORDER BY id DESC LIMIT 1'
    ).fetchone()
    return row[0]


def _audit_rows_for_entity(entity_type, entity_id):
    c = database.get_connection().cursor()
    return c.execute(
        '''
        SELECT id, action, entity_type, entity_id, actor_id, before_json, after_json, notes
          FROM audit_log
         WHERE entity_type=? AND entity_id=?
         ORDER BY id DESC
        ''',
        (entity_type, entity_id),
    ).fetchall()


def test_update_maturity_assessment_logs_audit(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    admin_id = _seed_admin(conn)
    aid = _seed_assessment(admin_id)

    database.update_maturity_assessment(
        aid,
        {
            'assessment_date': '2026-05-01',
            'current_level': 2,
            'level_label': 'Level 2 - Defined (Operational)',
            'evidence_summary': 'Now operational.',
            'risks_identified': 'Sustainability.',
            'next_focus': 'Scale to full org.',
        },
        actor_id=admin_id,
    )

    rows = _audit_rows_for_entity('maturity_assessment', aid)
    update_rows = [r for r in rows if r[1] == 'UPDATE']
    assert update_rows, 'expected an UPDATE audit log entry for the maturity assessment'
    _id, action, etype, eid, actor_id, before_json, after_json, _notes = update_rows[0]
    assert action == 'UPDATE'
    assert actor_id == admin_id
    # Both before and after JSON payloads should be persisted so the
    # audit trail reflects the level change.
    assert before_json, 'before_json should be populated'
    assert after_json, 'after_json should be populated'
    assert '"current_level": 1' in before_json
    assert '"current_level": 2' in after_json

    # Confirm the row itself was actually updated.
    record = database.get_maturity_assessment(aid)
    assert record['current_level'] == 2
    assert record['evidence_summary'] == 'Now operational.'


def test_delete_maturity_assessment_logs_audit(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    admin_id = _seed_admin(conn)
    aid = _seed_assessment(admin_id)

    database.delete_maturity_assessment(aid, actor_id=admin_id)

    rows = _audit_rows_for_entity('maturity_assessment', aid)
    delete_rows = [r for r in rows if r[1] == 'DELETE']
    assert delete_rows, 'expected a DELETE audit log entry for the maturity assessment'
    _id, action, etype, eid, actor_id, before_json, after_json, _notes = delete_rows[0]
    assert actor_id == admin_id
    assert before_json, 'before_json should capture the deleted record'
    # after_json should reflect "no row left", which we serialize as None / null.
    assert not after_json or after_json in ('null',)

    # Confirm the record is actually gone.
    assert database.get_maturity_assessment(aid) is None


def test_update_maturity_assessment_without_actor_id_still_logs(tmp_path, monkeypatch):
    """Audit entry should be written even when no actor_id is supplied
    (matches the lenient ``log_audit`` contract used elsewhere)."""
    conn = _reset_db(tmp_path, monkeypatch)
    admin_id = _seed_admin(conn)
    aid = _seed_assessment(admin_id)

    database.update_maturity_assessment(
        aid,
        {
            'assessment_date': '2026-06-01',
            'current_level': 3,
            'level_label': 'Level 3 - Managed (Managed and improving)',
            'evidence_summary': '',
            'risks_identified': '',
            'next_focus': '',
        },
    )

    rows = _audit_rows_for_entity('maturity_assessment', aid)
    assert any(r[1] == 'UPDATE' for r in rows), \
        'expected UPDATE audit entry even without explicit actor_id'
