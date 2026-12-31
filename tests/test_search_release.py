"""Behaviour of search across six content tables, with and without SQLite FTS5."""
from types import SimpleNamespace
from unittest.mock import Mock
import pytest
import database as db
from pages.search_page import SearchPageMixin
from pages.governance_page import GovernancePageMixin
from ui_infra.localization import Localizer
from services.search_service import run_unified_search


TYPES = ('ADR', 'KA', 'SOP', 'FAQ', 'CHECKLIST', 'AAR')


@pytest.fixture
def corpus(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'retrieval.sqlite'))
    db.init_db()
    conn = db.get_connection()
    viewer = db.insert_employee('reader', '', '', '', role='Viewer')
    other = db.insert_employee('guest', '', '', '', role='Viewer')
    group = conn.execute("INSERT INTO access_groups(name) VALUES('Registered')").lastrowid
    conn.execute('INSERT INTO actor_access(actor_id,group_id) VALUES(?,?)',(viewer, group))
    conn.commit()
    for kind in TYPES:
        table = kind.lower() + '_content'
        keys = [r[1] for r in conn.execute('PRAGMA table_info('+table+')') if r[1]!='asset_id']
        data = {k:'commonword family'+kind+' original' for k in keys}
        for version in ('v1.0','v1.1'):
            item = db.insert_knowledge_asset('Record '+kind, asset_type=kind, version=version,
                                             status='Published' if version=='v1.0' else 'Draft',
                                             classification='Restricted', access_group_id=group)
            conn.execute('UPDATE '+table+' SET '+','.join('"'+k+'"=?' for k in keys)+' WHERE asset_id=?',
                         [x.replace('original','updated') if version=='v1.1' else x for x in data.values()]+[item])
            db._sync_knowledge_asset_fts(item)
    conn.commit()
    return conn, viewer, other


@pytest.mark.parametrize('without_index',[False,True])
def test_all_types_overlapping_keywords_and_versions(corpus,without_index):
    conn, _, _ = corpus
    if without_index:
        conn.execute('DROP TABLE IF EXISTS knowledge_assets_search_fts')
    for query,count in [('commonword',12),('commonw',12),('original',6),('updated',6),('nonexistent',0)]:
        hits = db.search_knowledge_assets(query)
        assert len(hits)==count
        if count:
            assert {row['asset_type'] for row in hits} == set(TYPES)
    for kind in TYPES:
        assert {r['version'] for r in db.search_knowledge_assets('family'+kind)} == {'v1.0','v1.1'}
    assert len(db.search_knowledge_assets('commonword',limit=3)) == 3


def test_literal_search_terms(corpus):
    for query in ('%','_', '"', 'word:term','A-B','(missing', 'quoted"word'):
        assert run_unified_search(query) == []


class SearchView(SearchPageMixin):
    def __init__(self, actor, lang):
        self.current_user_actor_id = actor
        self._search_placeholder = ''
        self.tr = Localizer(lang).tr
        self.q_var = SimpleNamespace(get=lambda:'commonword', set=Mock())
        self._search_processes_by_id = {}
        self._get_search_process_catalog = Mock()
        self._render_preview_empty = self._hide_feedback_toast = Mock()
        self._populate_treeview = self._show_results_state = Mock()
        self._show_no_results_state = Mock()
        self._summary_label = self.feedback_row = self.search_results_summary_var = Mock()
        self.search_type_filter_var = SimpleNamespace(get=lambda:self.tr('search.v2.filter.type.checklists'))
        self.search_status_filter_var = SimpleNamespace(get=lambda:self.tr('search.v2.filter.status.published'))
        self.rows = []
        self._populate_treeview = self.rows.extend


@pytest.mark.parametrize('lang',['en','fr'])
def test_type_filter_and_permission_parity(corpus,lang):
    _, member, nonmember = corpus
    for actor,expected in [(member,True),(nonmember,False)]:
        page = SearchView(actor,lang)
        page.do_ask()
        assert len(page._search_filter_cache) == (12 if expected else 0)
        assert len(page.last_search_results) == (12 if expected else 0)
        assert all(row['can_view'] for row in page._search_filter_cache)
        assert [(row['result_type'],row['version']) for row in page.rows] == (
            [('CHECKLIST','v1.0')] if expected else [])
        if not expected:
            page._show_no_results_state.assert_called_once_with('commonword')


def test_governance_filter_roundtrip():
    page=GovernancePageMixin()
    loc=Localizer('fr')
    page.tr=loc.tr
    page.tr_status=loc.tr_status
    assert page._gov_label('Under Review') == 'En validation'
    assert page._gov_label('All') == 'Tous'
    for code in (*page._GOV_TYPES, *page._GOV_RANGES, 'Confidential','Restricted'):
        assert page._gov_code(page._gov_label(code)) == code
