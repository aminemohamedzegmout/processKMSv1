"""Regression checks for deadlines, activity clocks and return feedback."""
from datetime import date
from types import SimpleNamespace

import pytest

import database as db
from services import process_service
from services.knowledge_health import evaluate_health


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'activities.db'))
    db.init_db()
    conn = db.get_connection()
    editor = db.insert_employee('E', '', '', '', 'Editor')
    reviewer = db.insert_employee('R', '', '', '', 'Reviewer')
    meta = dict(owner_actor_id=editor, validator_actor_id=reviewer,
                effective_date='2026-02-01', next_review_date='2027-07-31', actor_id=editor)
    proc = db.insert_process('Accounts', '', **meta)
    db.insert_task(proc, editor, 'Task', 'Manual', 'Check invoice')
    asset = db.insert_knowledge_asset('Instructions', process_id=proc, **meta)
    yield SimpleNamespace(conn=conn, e=editor, r=reviewer, p=proc, a=asset, meta=meta)
    conn.close()
    db._conn = None


def snapshot(s):
    return evaluate_health(s.conn, reference_day=date(2026, 6, 30))


@pytest.mark.parametrize('table,key', [('processes', 'p'), ('knowledge_assets', 'a')])
def test_last_edit_and_current_submission_control_age(store, table, key):
    s = store
    ident = getattr(s, key)
    def flags():
        return [reason for row, reason, _, _ in snapshot(s).governance
                if (row['kind']=='Process') == (table=='processes') and row['id']==ident]
    s.conn.execute(f"UPDATE {table} SET created_at='2026-01-01', updated_at='2026-05-31' WHERE id=?", (ident,))
    assert flags() == []
    s.conn.execute(f"UPDATE {table} SET updated_at='2026-05-30' WHERE id=?", (ident,))
    assert flags() == ['stale_draft']
    if table == 'processes':
        db.update_process(s.p, 'Updated accounts', '', actor_id=s.e)
        assert db._get_process_row(s.p)['updated_at'] != '2026-05-30'
        process_service.update_process_status(s.p, 'Under Review', actor_id=s.e)
    else:
        db.update_adr_content(s.a, {'decision': 'Two signatures'}, actor_id=s.e)
        assert db._get_asset_row(s.a)['updated_at'] != '2026-05-30'
        db.update_knowledge_asset_status(s.a, 'Under Review', actor_id=s.e)
    assert s.conn.execute(f'SELECT submitted_at FROM {table} WHERE id=?', (ident,)).fetchone()[0]
    for since, expected in [('2026-06-16', []), ('2026-06-15', ['stuck_review']), (None, [])]:
        s.conn.execute(f"UPDATE {table} SET submitted_at=?, updated_at='2026-06-30' WHERE id=?", (since, ident))
        assert flags() == expected


@pytest.mark.parametrize('missing', [None, '', 'no-date', '2026-02-30'])
def test_deleting_overdue_date_cannot_increase_score(store, missing):
    s = store
    proc = db.insert_process('Published', '', status='Published', **s.meta)
    def score(due):
        s.conn.execute("UPDATE processes SET next_review_date=? WHERE id=?", (due, proc))
        return snapshot(s).score
    late, absent, timely = score('2026-06-29'), score(missing), score('2026-06-30')
    assert (late.overdue, late.missing_schedule) == (1, 0)
    assert (absent.overdue, absent.missing_schedule) == (0, 1)
    assert late.points() == absent.points() == timely.points() - 5


def test_governance_drilldown_preserves_multiple_findings(store):
    s = store
    db.insert_process('Published', '', status='Published', **s.meta)
    s.conn.execute("UPDATE knowledge_assets SET updated_at='2026-01-01', owner_actor_id=NULL")
    data = snapshot(s)
    assert {reason for _, reason, *_ in data.governance} == {'stale_draft','orphan_metadata'}
    assert data.score.governance == 1
    assert data.score.points() == 92


@pytest.mark.parametrize('entity', ['asset','process'])
def test_missing_and_reused_feedback_are_rejected(store,entity):
    s = store
    transition, key = ((db.update_knowledge_asset_status, s.a) if entity=='asset'
                       else (db.update_process_status, s.p))
    for i in range(2):
        transition(key, 'Under Review', actor_id=s.e)
        for bad in (None, '    ', 'no'):
            with pytest.raises(ValueError):
                transition(key, 'Draft', actor_id=s.r, feedback=bad)
        assert len(db.get_review_comments(entity, key)) == i
        transition(key, 'Draft', actor_id=s.r, feedback='Change number '+str(i))
    assert len(db.get_review_comments(entity, key)) == 2
