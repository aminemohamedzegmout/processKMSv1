"""Regression checks for the score, visible findings and isolated full example."""
from datetime import date
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from unittest.mock import Mock

import pytest

import database as db
from pages.knowledge_audit_page import KnowledgeAuditPageMixin
from services.knowledge_health import AuditFilters, HealthScore, evaluate_health
from ui_infra.localization import Localizer


DAY = date(2026, 6, 30)
ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'test.db'))
    db.init_db()
    conn = db.get_connection()
    owner = conn.execute("INSERT INTO actors(name, role) VALUES('Editor One','Editor')").lastrowid
    reviewer = conn.execute("INSERT INTO actors(name, role) VALUES('Reviewer One','Reviewer')").lastrowid
    meta = dict(status='Published', owner_actor_id=owner, validator_actor_id=reviewer,
                effective_date='2026-01-01', next_review_date='2027-01-01')
    yield conn, meta
    conn.close()
    db._conn = None


def health(conn, **kwargs):
    return evaluate_health(conn, reference_day=DAY, filters=AuditFilters(**kwargs))


def test_empty_selection_and_no_published_process_show_unavailable(fixture):
    conn, meta = fixture
    assert health(conn).score.points() is None
    db.insert_process('Draft', '', status='Draft')
    db.insert_knowledge_asset('A published article', asset_type='KA', **meta)
    assert health(conn).score.points() is None
    assert health(conn, item_type='KA').score.points() is None


def test_published_coverage_ignores_drafts_retired_and_superseded(fixture):
    conn, meta = fixture
    pid = db.insert_process('Check', '', **meta)
    for status in ('Draft', 'Under Review', 'Retired', 'Superseded'):
        for code in ('KA', 'ADR'):
            db.insert_knowledge_asset(status + code, asset_type=code, process_id=pid,
                                      **dict(meta, status=status))
    assert health(conn).score == HealthScore(1, 1, 0, 0)
    db.insert_knowledge_asset('Published KA', asset_type='KA', process_id=pid, **meta)
    assert health(conn).score.coverage == 1
    db.insert_knowledge_asset('Published ADR', asset_type='ADR', process_id=pid, **meta)
    assert health(conn, item_type='Process').score.points() == 100
    assert health(conn, status='Published').score.coverage == 0


def test_review_rows_are_separate_and_due_soon_is_advisory(fixture):
    conn, meta = fixture
    db.insert_process('Two omissions', '', **dict(meta, next_review_date=None, validator_actor_id=None))
    db.insert_process('Overdue', '', **dict(meta, next_review_date='2026-06-29'))
    db.insert_process('Due today', '', **dict(meta, next_review_date='2026-06-30'))
    db.insert_process('Due in 30 days', '', **dict(meta, next_review_date='2026-07-30'))
    db.insert_process('Due in 31 days', '', **dict(meta, next_review_date='2026-07-31'))
    snap = health(conn)
    assert snap.review_counts == dict(missing_schedule=1, missing_validator=1, overdue_review=1, due_soon=2)
    assert snap.score == HealthScore(5, 5, 1, 1, 1)
    assert snap.score.points() == 62
    assert HealthScore(30, 30, 2, 5).points() == 0


def test_governance_does_not_leak_across_status_type_or_department(fixture):
    conn, meta = fixture
    pid = db.insert_process('HR', '', institution='A', department='HR', **meta)
    db.insert_process('Other', '', institution='B', department='HR', **dict(meta, validator_actor_id=None))
    db.insert_knowledge_asset('Unlinked', asset_type='SOP')
    draft = db.insert_knowledge_asset('Draft', asset_type='KA', process_id=pid,
                                      **dict(meta, status='Draft', validator_actor_id=None))
    conn.execute("UPDATE knowledge_assets SET created_at='2026-05-01', updated_at='2026-05-01'")
    for text in ('Check detail.', 'Try again.'):
        db.add_review_comment('asset', draft, 'Under Review', 'Draft', meta['validator_actor_id'], text)
    conn.execute("UPDATE knowledge_assets SET updated_at='2026-05-01' WHERE id=?", (draft,))
    scope = dict(scope='Department', institution='A', department='HR')
    selected = health(conn, **scope)
    assert [a['title'] for a in selected.assets] == ['Draft']
    assert {reason for _, reason, _, _ in selected.governance} == {
        'stale_draft', 'orphan_metadata', 'repeat_changes',
    }
    assert health(conn, **scope, status='Published').score == HealthScore(1, 1, 0, 0)
    assert health(conn, **scope, item_type='Process').score.governance == 0
    assert health(conn, **scope, item_type='SOP').assets == []
    assert len(health(conn, item_type='SOP').assets) == 1


class HeadlessAudit(KnowledgeAuditPageMixin):
    """Use actual refresh and localisation with read-only rendering doubles."""
    def __init__(self, language, role='Admin', **criteria):
        self.audit_body = True
        loc = Localizer(language=language)
        self.tr, self.tr_status = loc.tr, loc.tr_status
        self._current_user_role = lambda: role
        self.audit_filter_labels = self._audit_filter_options()
        for key, val in criteria.items():
            label = self.audit_filter_labels.get(key, {}).get(val, val)
            setattr(self, 'audit_' + key + '_var', Mock(get=lambda v=label: v))
        self.audit_summary_vars = {k: Mock() for k in ('coverage', 'review', 'dependency', 'search', 'governance')}
        self.audit_review_detail = Mock()
        self.audit_institution_cb = Mock()
        self.audit_department_cb = Mock()
        self.tables = {}
        for key in [*self.audit_summary_vars, 'promoted_feedback']:
            setattr(self, 'audit_' + key + '_tree', key)

    def _audit_insert_rows(self, table, rows):
        self.tables[table] = rows

    def _render_audit_recommendations(self, recos):
        self.messages = [r['message'] for r in recos]

    def _render_audit_health_score(self, score):
        self.points = score


def test_french_filters_drilldown_and_singular_recommendations(fixture):
    conn, meta = fixture
    db.insert_process('Missing', '', **dict(meta, next_review_date=None, validator_actor_id=None))
    db.insert_process('Late', '', **dict(meta, next_review_date='2026-06-01'))
    db.insert_process('Hidden draft', '', status='Draft')
    ui = HeadlessAudit('fr', type='Process', status='Published')
    ui.refresh_knowledge_audit(reference_day=DAY)
    assert ui.points == 77
    assert len(ui.tables['review']) == 3
    assert len(ui.tables['governance']) == 1
    assert ui.tables['review'][0][0] == 'Processus'
    assert ui.audit_type_var.get() == 'Processus'
    assert ui.audit_status_var.get() == 'Publié'
    ui.audit_summary_vars['review'].set.assert_called_once_with('3')
    assert 'Retards 1' in ui.audit_review_detail.configure.call_args.kwargs['text']
    assert sum('1 élément publié' in msg for msg in ui.messages) == 3
    assert all('1 éléments' not in msg for msg in ui.messages)


def test_department_filters_tasks_search_and_restricted_records(fixture):
    conn, meta = fixture
    owner = meta['owner_actor_id']
    pid = db.insert_process('In scope', '', institution='A', department='Operations', **meta)
    other = db.insert_process('Outside', '', institution='A', department='HR', **meta)
    db.insert_process('Confidential', '', classification='Restricted',
                      institution='A', department='Operations', **meta)
    for process in (pid, other):
        db.insert_task(process, owner, 'Activity', 'Manual', 'Read form')
        db.insert_search_feedback(owner, 'test-' + str(process), False, process_id=process)
    db.insert_search_feedback(owner, 'unattributed', False)
    ui = HeadlessAudit('en', role='Editor', scope='Department', institution='A', department='Operations')
    ui.current_user_actor_id = 999
    ui.refresh_knowledge_audit(reference_day=DAY)
    assert ui.points == 95
    assert [r[1] for r in ui.tables['coverage']] == ['In scope']
    assert [r[0] for r in ui.tables['search']] == ['test-' + str(pid)]
    assert ui.tables['dependency'][0][1:3] == (1, 1)


def test_help_text_reports_fixed_counts_and_no_percentage_weights():
    for lang in ('en', 'fr'):
        text = Localizer(lang).tr('knowledge_audit.v2.help.health_score.body')
        assert '100 − 5C − 5O − 5S − 3G' in text and '%' not in text
        assert ('uncalibrated' if lang == 'en' else 'pas étalonnés') in text


def test_synthetic_example_is_deterministic_and_uses_only_disposable_storage(tmp_path):
    env = dict(os.environ, HOME=str(tmp_path), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    result = subprocess.run([sys.executable, '-m', 'scripts.health_example'], cwd=ROOT,
                            capture_output=True, text=True, check=True, env=env)
    data = json.loads(result.stdout)
    assert data['points'] == 40
    assert data['counts'] == dict(published_processes=4, coverage=4, overdue=1, governance=5, missing_schedule=4)
    assert [row['id'] for row in data['review'] if row['reason'] == 'missing_schedule'] == [1, 2, 4, 7]
    assert [row['id'] for row in data['review'] if row['reason'] == 'overdue_review'] == [14]
    assert [r['points'] for r in data['sensitivity']] == [44, 36, 45, 35, 45, 35]
    assert not list(tmp_path.rglob('*.db'))


def test_full_seeder_refuses_to_overwrite_and_reports_actual_counts(tmp_path):
    env = dict(os.environ, HOME=str(tmp_path), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    path = tmp_path / 'full.db'
    cmd = [sys.executable, '-m', 'scripts.seed_demo_data_full', '--all', '--db', str(path)]
    report = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, env=env, check=True)
    assert '4 Published' in report.stdout
    with sqlite3.connect(path) as conn:
        assert conn.execute("SELECT COUNT(*) FROM processes WHERE status='Published'").fetchone()[0] == 4
    original = path.read_bytes()
    assert subprocess.run(cmd, cwd=ROOT, capture_output=True, env=env).returncode != 0
    assert path.read_bytes() == original
    assert list(tmp_path.rglob('*.db')) == [path]
