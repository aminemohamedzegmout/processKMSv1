"""Release regression cases for privacy, Unicode retrieval and six-type reading."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import database as db
from pages.search_page import SearchPageMixin
from pages.visualize_page import VisualizePageMixin
from services.search_service import run_unified_search
from ui_infra.localization import Localizer


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'consultation.db'))
    db.init_db()
    conn = db.get_connection()
    owner = db.insert_employee('Author', '', '', '', role='Editor')
    assigned = db.insert_employee('Validator', '', '', '', role='Reviewer')
    viewer = db.insert_employee('Visitor', '', '', '', role='Viewer')
    group = conn.execute("INSERT INTO access_groups(name) VALUES('Records')").lastrowid
    conn.commit()
    return SimpleNamespace(conn=conn, owner=owner, assigned=assigned, viewer=viewer, group=group)


@pytest.mark.parametrize('indexed', [False, True])
def test_word_accent_and_literal_parity(store, indexed):
    if not indexed:
        for table in ('knowledge_assets_search_fts', 'process_search_fts'):
            store.conn.execute('DROP TABLE IF EXISTS ' + table)
    a = db.insert_knowledge_asset('Contrôle qualité', asset_type='CHECKLIST', actor_id=store.owner)
    db.update_checklist_content(a, {'checklist_items': 'Two new signatures at 50% of A_B.'}, actor_id=store.owner)
    p = db.insert_process('Contrôle qualité', 'Two new signatures at 50% of A_B.', actor_id=store.owner)
    for q in ['controle', 'CONTRÔLE', 'contro\u0302le', 'controle signatures', 'trole', '50%', 'A_B']:
        hits = run_unified_search(q, actor_id=store.viewer)
        assert [(r['result_type'],r.get('asset_id', r.get('process_id'))) for r in hits] == [
            ('Process',p), ('CHECKLIST',a)]
    for q in ['51%', 'a_b_missing', 'Two signatures?', 'controlled', 'controle - signatures', 'AND']:
        assert run_unified_search(q, actor_id=store.viewer) == []


@pytest.mark.parametrize('classification', ['Confidential','Restricted'])
def test_search_membership_owner_assignment_and_revocation(store, classification):
    args = dict(owner_actor_id=store.owner, validator_actor_id=store.assigned,
                access_group_id=store.group, classification=classification)
    a = db.insert_knowledge_asset('Hidden record', asset_type='SOP', actor_id=store.owner, **args)
    db.update_sop_content(a, {'procedure_steps':'alpha hideword'}, actor_id=store.owner)
    p = db.insert_process('Concealed procedure', 'hideword', actor_id=store.owner, **args)
    other = db.insert_process('Available', 'Public text', actor_id=store.owner)
    db.insert_task(other,store.owner,'Task','Manual','hideword',classification=classification,
                   access_group_id=store.group,actor_id=store.owner)
    assert run_unified_search('hideword', actor_id=store.viewer) == []
    expected = [('Process',p), ('SOP',a)]
    for who in (store.owner, store.assigned):
        hits = run_unified_search('hideword', actor_id=who)
        assert [(r['result_type'],r.get('asset_id',r.get('process_id'))) for r in hits] == expected
    db.set_actor_access_groups(store.viewer,[store.group])
    assert len(run_unified_search('hideword', actor_id=store.viewer)) == 3
    db.set_actor_access_groups(store.viewer,[])
    assert run_unified_search('hideword', actor_id=store.viewer) == []


def test_forbidden_hits_do_not_displace_visible_entries(store):
    public = db.insert_knowledge_asset('Budget',actor_id=store.owner)
    store.conn.executemany(
        "INSERT INTO knowledge_assets(asset_type,title,classification,access_group_id,created_at,updated_at) "
        "VALUES('ADR','Budget','Restricted',?,'2099-01-01','2099-01-01')", [(store.group,)] * 101)
    store.conn.commit()
    assert [r['asset_id'] for r in run_unified_search('budget', actor_id=store.viewer)] == [public]


class Reader(VisualizePageMixin):
    """Capture exactly what the release reader passes to its rendering functions."""
    def __init__(self, actor, language):
        self.current_user_actor_id = actor
        loc = Localizer(language)
        self.tr = loc.tr
        self.tr_status = loc.tr_status
        self._ensure_read_article_frame = Mock(return_value='body')
        self._clear_read_body = Mock()
        self._render_read_title = Mock()
        self._render_read_section_header = Mock()
        self._render_read_subsection = Mock()
        self._render_read_paragraph = Mock()
        self._render_read_kv_list = Mock()
        self._asset_governance_kv_items = Mock(return_value=[])
        self._render_process_visual_section = Mock()


@pytest.mark.parametrize('lang',['en','fr'])
def test_reader_displays_each_schema_field_and_respects_linked_procedure(store, lang):
    pid = db.insert_process('Protected procedure', 'Private instructions', actor_id=store.owner,
                            classification='Restricted', access_group_id=store.group)
    total = 0
    for kind in ('ADR','KA','SOP','FAQ','CHECKLIST','AAR'):
        table = kind.lower() + '_content'
        fields = [row[1] for row in store.conn.execute('PRAGMA table_info('+table+')') if row[1]!='asset_id']
        values = {key:'Value for '+key for key in fields}
        reader=Reader(store.viewer,lang)
        asset = dict(values, id=101, title='Checklist', asset_type=kind, process_id=pid)
        reader._render_asset_read(asset)
        body = [call.args[1] for call in reader._render_read_paragraph.call_args_list]
        assert set(values.values()).issubset(body)
        assert 'Private instructions' not in str(body) and 'Protected procedure' not in str(body)
        reader._render_process_visual_section.assert_not_called()
        total += len(fields)
    assert total == 33
    db.set_actor_access_groups(store.viewer, [store.group])
    reader._render_asset_read(asset)
    reader._render_process_visual_section.assert_called_once()
    assert 'Private instructions' in str(reader._render_read_paragraph.call_args_list)


def test_cached_selection_cannot_reveal_or_open_revoked_record(store, monkeypatch):
    aid = db.insert_knowledge_asset('Private document', actor_id=store.owner,
                                    classification='Restricted', access_group_id=store.group)
    db.set_actor_access_groups(store.viewer,[store.group])
    view=SearchPageMixin()
    view.tr=Localizer('en').tr
    view.current_user_actor_id=store.viewer
    iid='asset:'+str(aid)
    view._search_row_meta={iid:dict(item_id=aid,result_type='ADR',can_view=True)}
    view.search_results_tv=Mock()
    view.search_results_tv.selection.return_value=[iid]
    view._discard_stale_results=Mock()
    view.open_asset_read_view=Mock()
    assert view._search_row_access(iid)
    db.set_actor_access_groups(store.viewer,[])
    view._render_preview_for_row(iid)
    view._discard_stale_results.assert_called_once()
    warning=Mock()
    monkeypatch.setattr('tkinter.messagebox.showwarning',warning)
    view._on_search_result_open()
    warning.assert_called_once()
    view.open_asset_read_view.assert_not_called()
    assert store.conn.execute('SELECT count(*) FROM retrieval_metrics').fetchone()==(0,)

def test_hidden_process_link_masked_in_visible_asset(store):
    pid = db.insert_process('Hidden reference', 'Classified', actor_id=store.owner,
                            classification='Restricted', access_group_id=store.group)
    db.insert_knowledge_asset('Public question', actor_id=store.owner, process_id=pid)
    assert run_unified_search('question', actor_id=store.viewer)[0]['process_id'] is None
    db.set_actor_access_groups(store.viewer, [store.group])
    assert run_unified_search('question', actor_id=store.viewer)[0]['process_id'] == pid


def test_language_switch_keeps_unsubmitted_search_for_same_account_only(store):
    view = SearchPageMixin()
    view.current_user_actor_id = store.viewer
    loc = Localizer('en')
    view.tr = loc.tr
    view.search_entry = Mock()
    view._search_has_run = False
    view._search_placeholder = 'Placeholder'
    view.q_var = Mock()
    view.q_var.get.return_value = 'pending query'
    view.search_type_filter_var = Mock()
    view.search_status_filter_var = Mock()
    view.search_type_filter_var.get.return_value = loc.tr('search.v2.filter.type.checklists')
    view.search_status_filter_var.get.return_value = loc.tr('search.v2.filter.status.published')
    state = view._capture_search_state()
    loc.set_language('fr')
    view._restore_search_state(state)
    view.q_var.set.assert_called_once_with('pending query')
    view.search_type_filter_var.set.assert_called_once_with(loc.tr('search.v2.filter.type.checklists'))
    view.search_status_filter_var.set.assert_called_once_with(loc.tr('search.v2.filter.status.published'))
    view.current_user_actor_id = store.owner
    view._restore_search_state(state)
    assert view.q_var.set.call_count == 1
