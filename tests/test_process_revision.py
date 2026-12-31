"""Regression checks for publication, retirement and process integrity."""
import json
import os
import sqlite3
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import database as db
from data.process_impact import (
    assess_impact, asset_has_open_impact, list_impact_reviews, process_is_referenced,
)
from pages.model.process_form_section import ProcessFormSectionMixin
from ui_infra.localization import Localizer


@pytest.fixture()
def sample(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'impact.db'))
    db.init_db()
    conn = db.get_connection()
    admin = conn.execute("SELECT id FROM actors WHERE role='Admin'").fetchone()[0]
    editor, assigned, other, viewer = (
        db.insert_employee(name, 'Staff', 'Office', 'Test', role=role)
        for name, role in [('Owner','Editor'), ('Assigned','Reviewer'),
                           ('Other','Reviewer'), ('Reader','Viewer')]
    )
    meta = dict(owner_actor_id=editor, validator_actor_id=assigned, actor_id=editor,
                effective_date='2026-04-11', review_frequency_months=12,
                next_review_date='2027-04-11', classification='Internal')
    pid = db.insert_process('Procurement', 'Check approval', status='Published',
                            institution='Test', department='Office', **meta)
    db.insert_task(pid, editor, 'Task', 'Manual', 'Authorise purchase', actor_id=editor)
    assets = [db.insert_knowledge_asset(kind, status='Published', process_id=pid, asset_type=kind, **meta)
              for kind in ('SOP', 'KA', 'ADR', 'CHECKLIST', 'FAQ', 'AAR')]
    yield SimpleNamespace(conn=conn, admin=admin, editor=editor, assigned=assigned, other=other,
                          viewer=viewer, pid=pid, meta=meta, assets=assets)
    conn.close()
    db._conn = None


class Form(ProcessFormSectionMixin):
    """Only replace widget plumbing. Use the real form callbacks and storage."""

    def __init__(self, pid, actor):
        self.current_user_actor_id = actor
        self.selected_process_id = pid
        self.is_draft_session = False
        self.lst = Mock()
        self.lst.get_children.return_value = []
        self.all_procs = db.get_process_catalog()
        self.tr = Localizer().tr
        self._ensure_selected_process_id = Mock(return_value=pid)
        self._invalidate_after_process_change = Mock()
        self._reload_current_process = Mock()
        self.refresh_list = Mock()
        self.refresh_all = Mock()
        self.load_process = Mock()
        self.refresh_permissions_ui = Mock()


def publish(s):
    nxt = db.clone_process_with_tasks(s.pid, actor_id=s.editor)
    db.update_process_status(nxt, 'Under Review', actor_id=s.editor)
    db.update_process_status(nxt, 'Published', actor_id=s.assigned)
    return nxt


def test_publish_replacement_preserves_six_original_links_and_raises_six_impacts(sample):
    s = sample
    before = [db.get_knowledge_asset(a) for a in s.assets]
    Form(s.pid, s.editor).create_new_version()
    nxt = s.conn.execute('SELECT id FROM processes WHERE supersedes_process_id=?', (s.pid,)).fetchone()[0]
    original = db.get_process_by_id(s.pid)
    draft = db.get_process_by_id(nxt)
    assert (original['status'], draft['status'], draft['version']) == ('Published','Draft','v1.1')
    for field in ('effective_date', 'review_frequency_months', 'next_review_date', 'owner_actor_id',
                  'validator_actor_id', 'classification', 'institution', 'department', 'access_group_id'):
        assert draft[field] == original[field]
    assert draft['approved_at'] is None
    assert [t['label'] for t in db.get_process_tasks_raw(nxt)] == ['Authorise purchase']
    assert not list_impact_reviews(s.admin)
    db.update_process(nxt, 'Revised procurement', 'Two signatures required', actor_id=s.editor)
    Form(nxt, s.editor).submit_for_review()
    assert db.get_process_by_id(s.pid)['status'] == 'Published'
    assert not list_impact_reviews(s.admin)
    with pytest.raises(PermissionError):
        db.update_process_status(nxt, 'Published', actor_id=s.other)
    Form(nxt, s.assigned).approve_publish()
    assert db.get_process_by_id(s.pid)['status'] == 'Superseded'
    assert db.get_process_by_id(nxt)['status'] == 'Published'
    assert before == [db.get_knowledge_asset(a) for a in s.assets]
    tasks = list_impact_reviews(s.assigned)
    assert [i['asset_id'] for i in tasks] == s.assets
    assert all(i['source_process_id'] == s.pid and i['target_process_id'] == nxt
               and i['status'] == 'Pending' and i['created_by'] == s.assigned for i in tasks)
    db.init_db()
    db.update_process_status(nxt, 'Published', actor_id=s.assigned)
    assert len(list_impact_reviews(s.admin)) == 6
    assert s.conn.execute("SELECT count(*) FROM audit_log WHERE action='IMPACT_OPENED'").fetchone() == (6,)
    assert s.conn.execute("SELECT count(*) FROM audit_log WHERE action='SUPERSEDE'").fetchone() == (1,)


def test_impact_permissions_and_decision_audit(sample):
    s = sample
    publish(s)
    impact = list_impact_reviews(s.assigned)[0]
    for actor in (s.editor, s.viewer, s.other, None):
        assert list_impact_reviews(actor) == []
        with pytest.raises(PermissionError):
            assess_impact(impact['id'], actor, 'Keep historical link', 'No change')
    with pytest.raises(ValueError):
        assess_impact(impact['id'], s.assigned, 'Keep historical link', '  ')
    with pytest.raises(ValueError):
        assess_impact(impact['id'], s.assigned, 'Revision verified', 'Premature')
    first = assess_impact(impact['id'], s.assigned, 'Revision required', 'Update signature clause')
    assert first['status'] == 'Revision required'
    assert asset_has_open_impact(impact['asset_id'])
    with pytest.raises(ValueError, match='approved, changed'):
        assess_impact(impact['id'], s.assigned, 'Revision verified', 'No actual correction')
    successor = db.clone_adr_asset_version(impact['asset_id'], actor_id=s.editor)
    db.update_sop_content(successor, {'procedure_steps': 'Require two signatures'}, actor_id=s.editor)
    db.update_knowledge_asset(successor, process_id=impact['target_process_id'], actor_id=s.editor)
    db.update_knowledge_asset_status(successor, 'Under Review', actor_id=s.editor)
    db.update_knowledge_asset_status(successor, 'Published', actor_id=s.assigned)
    second = assess_impact(impact['id'], s.assigned, 'Revision verified', 'Checked revised instruction',
                           corrected_asset_id=successor)
    assert second['corrected_asset_id'] == successor and second['corrected_version'] == 'v1.1'
    assert second['publication_audit_id'] and second['request_reason'] == 'Update signature clause'
    assert second['status'] == 'Reviewed' and second['reviewed_by'] == s.assigned
    assert not asset_has_open_impact(impact['asset_id'])
    assert len(list_impact_reviews(s.assigned)) == 5
    assert len(list_impact_reviews(s.assigned, include_reviewed=True)) == 6
    with pytest.raises(ValueError):
        assess_impact(impact['id'], s.admin, 'Keep historical link', 'Duplicate')
    logs = s.conn.execute(
        """SELECT actor_id,before_json,after_json FROM audit_log
           WHERE entity_type='process_impact' AND entity_id=? ORDER BY id""", (impact['id'],)
    ).fetchall()
    assert [json.loads(row[2])['status'] for row in logs] == ['Pending','Revision required','Reviewed']
    assert json.loads(logs[-1][1]) == first and json.loads(logs[-1][2]) == second
    assert logs[-1][0] == s.assigned
    historical = list_impact_reviews(s.admin)[0]
    assess_impact(historical['id'], s.admin, 'Keep historical link', 'Original decision still applies')
    assert db.get_knowledge_asset(historical['asset_id'])['process_id'] == s.pid


def test_impact_requires_visibility_of_the_new_procedure(sample):
    s = sample
    nxt = db.clone_process_with_tasks(s.pid, actor_id=s.editor)
    db.create_access_group('Review panel')
    group = next(i for i, name in db.get_access_groups() if name == 'Review panel')
    db.update_process(nxt, 'Restricted replacement', '', validator_actor_id=s.other,
                      actor_id=s.editor, classification='Restricted', access_group_id=group)
    db.update_process_status(nxt, 'Under Review', actor_id=s.editor)
    db.update_process_status(nxt, 'Published', actor_id=s.other)
    assert len(list_impact_reviews(s.admin)) == 6
    assert not list_impact_reviews(s.assigned)
    with pytest.raises(PermissionError):
        assess_impact(1, s.assigned, 'Keep historical link', 'Unseen target')
    db.set_actor_access_groups(s.assigned, [group])
    assert len(list_impact_reviews(s.assigned)) == 6


def test_failed_publication_rolls_back_status_impacts_and_audit(sample):
    s = sample
    nxt = db.clone_process_with_tasks(s.pid, actor_id=s.editor)
    db.update_process_status(nxt, 'Under Review', actor_id=s.editor)
    before = s.conn.execute('SELECT count(*) FROM audit_log').fetchone()
    s.conn.execute("""CREATE TRIGGER fail_log BEFORE INSERT ON audit_log WHEN NEW.action='PUBLISH'
                      BEGIN SELECT RAISE(ABORT,'test rollback'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        db.update_process_status(nxt, 'Published', actor_id=s.assigned)
    assert db.get_process_by_id(nxt)['status'] == 'Under Review'
    assert db.get_process_by_id(s.pid)['status'] == 'Published'
    assert not list_impact_reviews(s.admin)
    assert s.conn.execute('SELECT count(*) FROM audit_log').fetchone() == before


def test_discard_successor_cannot_retire_or_replace_the_published_version(sample, monkeypatch):
    s = sample
    nxt = db.clone_process_with_tasks(s.pid, bump_type='major', actor_id=s.editor)
    assert db.get_process_by_id(nxt)['version'] == 'v2.0'
    with pytest.raises(ValueError):
        db.clone_process_with_tasks(s.pid, actor_id=s.editor)
    with pytest.raises(ValueError):
        db.update_process_status(s.pid, 'Retired', actor_id=s.admin)
    monkeypatch.setattr('tkinter.messagebox.askyesno', lambda *a: True)
    Form(nxt, s.editor).delete_process()
    assert db.get_process_by_id(nxt) is None
    assert not db.get_process_tasks_raw(nxt)
    assert db.get_process_by_id(s.pid)['status'] == 'Published'
    assert not list_impact_reviews(s.assigned)


@pytest.mark.parametrize('actor', ('editor', 'admin'))
def test_owner_and_administrator_cannot_delete_linked_draft(sample, monkeypatch, actor):
    s = sample
    pid = db.insert_process('Linked draft', '', **s.meta)
    db.insert_task(pid, s.editor, 'Task', 'Manual', 'Keep this task')
    asset = db.insert_knowledge_asset('Decision', process_id=pid, **s.meta)
    who = getattr(s, actor)
    warn = Mock()
    monkeypatch.setattr('tkinter.messagebox.showwarning', warn)
    Form(pid, who).delete_process()
    assert warn.called
    with pytest.raises(sqlite3.IntegrityError):
        db.delete_process_cascade(pid, actor_id=who)
    assert db.get_process_by_id(pid) and db.get_process_tasks_raw(pid)
    assert db.get_knowledge_asset(asset)['process_id'] == pid


def test_cleanup_discard_and_direct_sql_protect_links(sample, monkeypatch):
    s = sample
    pid = db.insert_process('Untitled process', '', **s.meta)
    aid = db.insert_knowledge_asset('Procedure', process_id=pid, **s.meta)
    assert process_is_referenced(pid)
    form = Form(pid, s.editor)
    assert not form._can_discard_draft(db.get_process_by_id(pid))[0]
    monkeypatch.setattr('tkinter.messagebox.showwarning', Mock())
    form.discard_draft()
    s.conn.execute("UPDATE audit_log SET ts=datetime('now','-8 days') WHERE entity_type='process' AND entity_id=?", (pid,))
    s.conn.commit()
    db.cleanup_abandoned_untitled_drafts()
    assert db.get_process_by_id(pid)
    with pytest.raises(sqlite3.IntegrityError), s.conn:
        s.conn.execute('DELETE FROM processes WHERE id=?', (pid,))
    with pytest.raises(sqlite3.IntegrityError), s.conn:
        s.conn.execute("INSERT INTO knowledge_assets(title,process_id) VALUES('Invalid',999999)")
    with pytest.raises(sqlite3.IntegrityError), s.conn:
        s.conn.execute('UPDATE knowledge_assets SET process_id=999999 WHERE id=?', (aid,))
    assert db.get_knowledge_asset(aid)['process_id'] == pid
    db.update_knowledge_asset(aid, actor_id=s.editor, process_id=None)
    db.cleanup_abandoned_untitled_drafts()
    assert not db.get_process_by_id(pid)


def test_retirement_is_admin_only_and_keeps_active_references(sample, monkeypatch):
    s = sample
    warn = Mock()
    monkeypatch.setattr('tkinter.messagebox.showwarning', warn)
    monkeypatch.setattr('tkinter.messagebox.askyesno', lambda *a: True)
    for actor in (s.editor, s.assigned, s.viewer):
        Form(s.pid, actor).retire_process()
        with pytest.raises(PermissionError):
            db.update_process_status(s.pid, 'Retired', actor_id=actor)
    assert warn.call_count == 3
    assert db.get_process_by_id(s.pid)['status'] == 'Published'
    Form(s.pid, s.admin).retire_process()
    assert db.get_process_by_id(s.pid)['status'] == 'Retired'
    assert db.get_process_by_id(s.pid)['retired_at']
    assert all(db.get_knowledge_asset(a)['process_id'] == s.pid for a in s.assets)
    work = list_impact_reviews(s.assigned)
    assert len(work) == 6 and all(item['target_process_id'] is None for item in work)
    with pytest.raises(sqlite3.IntegrityError), s.conn:
        s.conn.execute('DELETE FROM knowledge_assets WHERE id=?', (s.assets[0],))


def test_process_comments_survive_edit_and_resubmit(sample):
    s = sample
    nxt = db.clone_process_with_tasks(s.pid, actor_id=s.editor)
    db.update_process_status(nxt, 'Under Review', actor_id=s.editor)
    db.add_review_comment('process', nxt, 'Under Review', 'Draft', s.assigned, 'Add a second signature')
    db.update_process_status(nxt, 'Draft', actor_id=s.assigned)
    db.update_process(nxt, 'Updated', 'Add another reviewer', actor_id=s.editor)
    row = db.get_process_by_id(nxt)
    assert row['has_pending_feedback'] and row['last_feedback_message'] == 'Add a second signature'
    Form(nxt, s.editor).submit_for_review()
    assert not db.get_process_by_id(nxt)['has_pending_feedback']
    events = [i['event_type'] for i in db.get_item_timeline('process', nxt)]
    assert 'Changes Requested' in events and 'Resubmitted' in events
    assert db.get_review_comments('process', nxt)[0]['message'] == 'Add a second signature'


@pytest.mark.skipif(os.name != 'nt' and not os.environ.get('DISPLAY'), reason='Tk display required')
def test_live_impact_dialog_records_a_decision_in_french(sample, monkeypatch):
    import tkinter as tk
    from tkinter import ttk
    from ui_components.process_impact_dialog import open_impact_reviews
    s = sample
    publish(s)
    # ttkbootstrap 1.x caches the first Tcl interpreter even when an earlier
    # independent widget test destroyed its root. Give this root its own style.
    import ttkbootstrap as tb
    if hasattr(tb.Style, 'instance') and not hasattr(tb, 'enable_global_api'):
        monkeypatch.setattr(tb.Style, 'instance', None)
    root = tk.Tk()
    try:
        root.current_user_actor_id = s.assigned
        root.tr = Localizer('fr').tr
        root._refresh_impact_button = Mock()
        dialog = open_impact_reviews(root)
        dialog.update()
        assert dialog.title() == 'Analyse des impacts'
        def find(parent, cls):
            for w in parent.winfo_children():
                if isinstance(w, cls):
                    yield w
                yield from find(w, cls)
        tree = next(find(dialog, ttk.Treeview))
        assert len(tree.get_children()) == 6
        next(find(dialog, tk.Text)).insert('1.0', 'Référence historique')
        button = next(b for b in find(dialog, ttk.Button) if b.cget('text') == root.tr('impact.keep'))
        button.invoke()
        assert len(tree.get_children()) == len(list_impact_reviews(s.assigned)) == 5
    finally:
        root.destroy()


def test_initial_publication_cannot_skip_submission_or_assignment_in_app(sample):
    from services import process_service as app
    s = sample
    with pytest.raises(ValueError):
        app.insert_process('Premature', '', status='Published', **s.meta)
    with pytest.raises(PermissionError):
        app.insert_process('Unassigned', '', actor_id=s.viewer)
    pid = app.insert_process('First release', '', **s.meta)
    with pytest.raises(ValueError):
        app.update_process(pid, 'Early', '', actor_id=s.editor, status='Published')
    for actor_id in (s.assigned, s.admin, s.editor, s.other, s.viewer):
        with pytest.raises(PermissionError):
            app.update_process_status(pid, 'Published', actor_id=actor_id)
    for actor_id in (s.other, s.viewer, s.editor):
        with pytest.raises(PermissionError):
            db.update_process_status(pid, 'Published', actor_id=actor_id)
    app.update_process_status(pid, 'Under Review', actor_id=s.editor)
    for actor_id in (s.other, s.viewer, s.editor):
        with pytest.raises(PermissionError):
            app.update_process_status(pid, 'Published', actor_id=actor_id)
    app.update_process_status(pid, 'Published', actor_id=s.assigned)
    with pytest.raises(PermissionError):
        app.update_process_status(pid, 'Draft', actor_id=s.editor, feedback='Old publication')
    with pytest.raises(PermissionError):
        app.update_process(pid, 'Stale edit', '', actor_id=s.editor)
    with pytest.raises(PermissionError):
        app.update_process_name(pid, 'Stale autosave', actor_id=s.editor)
    assert db.get_process_by_id(pid)['name'] == 'First release'
    with pytest.raises(PermissionError):
        app.mark_process_reviewed(pid, actor_id=s.other)
    assert db.get_process_by_id(pid)['status'] == 'Published'


def test_review_queue_return_is_atomic_and_consecutive_comments_survive(sample):
    from pages.governance_page import GovernancePageMixin
    s = sample
    pid = db.clone_process_with_tasks(s.pid, actor_id=s.editor)
    row = {'type': 'Process', 'id': pid}
    queue = GovernancePageMixin()
    queue.current_user_actor_id = s.assigned
    queue._current_user_role = lambda: 'Reviewer'
    queue._prompt_request_changes_note = lambda: 'First review'
    Form(pid, s.editor).submit_for_review()
    s.conn.execute("""CREATE TRIGGER fail_return BEFORE UPDATE OF status ON processes
                      WHEN NEW.status='Draft'
                      BEGIN SELECT RAISE(ABORT,'test rollback'); END""")
    with pytest.raises(sqlite3.IntegrityError):
        queue._governance_request_changes_row(row)
    assert not db.get_review_comments('process', pid)
    assert not db.get_process_by_id(pid)['has_pending_feedback']
    s.conn.execute('DROP TRIGGER fail_return')
    queue._governance_request_changes_row(row)
    Form(pid, s.editor).submit_for_review()
    queue._prompt_request_changes_note = lambda: 'Second review'
    queue._governance_request_changes_row(row)
    Form(pid, s.editor).submit_for_review()
    queue._governance_publish_row(row)
    assert [c['message'] for c in db.get_review_comments('process', pid)] == ['Second review', 'First review']
    assert db.get_process_by_id(pid)['status'] == 'Published'
    assert len(list_impact_reviews(s.assigned)) == 6


def test_conflicting_successor_and_retirement_show_warnings(sample, monkeypatch):
    from pages.governance_page import GovernancePageMixin
    s = sample
    warn = Mock()
    monkeypatch.setattr('tkinter.messagebox.showwarning', warn)
    pid = db.clone_process_with_tasks(s.pid, actor_id=s.editor)
    Form(s.pid, s.admin).retire_process()
    assert warn.called and db.get_process_by_id(s.pid)['status'] == 'Published'
    warn.reset_mock()
    Form(pid, s.editor).submit_for_review()
    # Simulate an external import changing the predecessor while the form is open.
    s.conn.execute("UPDATE processes SET status='Retired' WHERE id=?", (s.pid,))
    s.conn.commit()
    Form(pid, s.assigned).approve_publish()
    queue = GovernancePageMixin()
    queue.current_user_actor_id = s.assigned
    queue._current_user_role = lambda: 'Reviewer'
    queue.tr = Localizer().tr
    queue._governance_publish_row({'type': 'Process', 'id': pid})
    assert warn.call_count == 2
    assert db.get_process_by_id(pid)['status'] == 'Under Review'
    assert not list_impact_reviews(s.admin)


def test_impact_inbox_scopes_request_to_current_owner_and_preserves_review_authority(sample):
    s = sample
    publish(s)
    request = list_impact_reviews(s.assigned)[0]
    other_editor = db.insert_employee('Second editor', 'Staff', 'Office', 'Test', role='Editor')
    assess_impact(request['id'], s.assigned, 'Revision required', 'Correct the approval instructions')
    [item] = list_impact_reviews(s.editor)
    assert item['id'] == request['id'] and item['request_reason'] == 'Correct the approval instructions'
    for who in (other_editor, s.viewer, s.other):
        assert not list_impact_reviews(who, include_reviewed=True)
    for action in ('Keep historical link', 'Revision required', 'Revision verified'):
        with pytest.raises(PermissionError):
            assess_impact(item['id'], s.editor, action, 'Can edit, cannot assess')
    db.update_knowledge_asset(item['asset_id'], owner_actor_id=other_editor, actor_id=s.admin)
    assert not list_impact_reviews(s.editor)
    assert [r['id'] for r in list_impact_reviews(other_editor)] == [item['id']]
    assess_impact(item['id'], s.assigned, 'Keep historical link', 'Original decision still applies')
    assert not list_impact_reviews(other_editor, include_reviewed=True)


def _approve_sop(s, aid):
    db.update_knowledge_asset_status(aid, 'Under Review', actor_id=s.editor)
    db.update_knowledge_asset_status(aid, 'Published', actor_id=s.assigned)


@pytest.mark.parametrize('case', ['unchanged', 'spacing', 'wrong_process', 'draft', 'unrelated',
                                  'before_request', 'unpublished_edit', 'late_relink', 'hidden'])
def test_verification_rejects_non_evidence(sample, case):
    s = sample
    aid = s.assets[0]
    db.update_sop_content(aid, {'procedure_steps': 'One signature'}, actor_id=s.editor)
    target = publish(s)
    rid = list_impact_reviews(s.assigned)[0]['id']
    if case != 'before_request':
        assess_impact(rid, s.assigned, 'Revision required', 'Check signatures')
    child = (db.insert_knowledge_asset('Different', asset_type='SOP', **s.meta) if case == 'unrelated'
             else db.clone_adr_asset_version(aid, actor_id=s.editor))
    if case not in ('wrong_process', 'late_relink'):
        db.update_knowledge_asset(child, process_id=target, actor_id=s.editor)
    if case != 'unchanged':
        text = ' One  signature   ' if case == 'spacing' else 'Two signatures'
        db.update_sop_content(child, {'procedure_steps': text}, actor_id=s.editor)
    if case == 'hidden':
        db.create_access_group('Other panel')
        group = next(i for i, name in db.get_access_groups() if name == 'Other panel')
        db.update_knowledge_asset(child, classification='Restricted', access_group_id=group,
                                  validator_actor_id=s.other, actor_id=s.editor)
        db.update_knowledge_asset_status(child, 'Under Review', actor_id=s.editor)
        db.update_knowledge_asset_status(child, 'Published', actor_id=s.other)
    elif case != 'draft':
        _approve_sop(s, child)
    if case == 'before_request':
        assess_impact(rid, s.assigned, 'Revision required', 'Check signatures')
    if case == 'late_relink':
        db.update_knowledge_asset(child, process_id=target, actor_id=s.editor)
    if case == 'unpublished_edit':
        # Simulate an out-of-band alteration after approval in the disposable fixture.
        db.update_sop_content(child, {'procedure_steps': 'Three signatures'}, actor_id=s.editor)
    count = s.conn.execute('SELECT COUNT(*) FROM audit_log').fetchone()
    assert list_impact_reviews(s.assigned)[0]['correction'] is None
    with pytest.raises(ValueError, match='approved, changed'):
        assess_impact(rid, s.assigned, 'Revision verified', 'Insufficient proof', corrected_asset_id=child)
    assert asset_has_open_impact(aid)
    assert count == s.conn.execute('SELECT COUNT(*) FROM audit_log').fetchone()


@pytest.mark.parametrize('retire', [False, True])
@pytest.mark.parametrize('submitted', [False, True])
def test_draft_or_submission_corrected_in_place_after_request(sample, retire, submitted):
    s = sample
    aid = db.insert_knowledge_asset('Instructions', asset_type='SOP', process_id=s.pid, **s.meta)
    db.update_sop_content(aid, {'procedure_steps': 'Original wording'}, actor_id=s.editor)
    if submitted:
        db.update_knowledge_asset_status(aid, 'Under Review', actor_id=s.editor)
    if retire:
        db.update_process_status(s.pid, 'Retired', actor_id=s.admin)
        target = None
    else:
        target = publish(s)
    rid = next(r['id'] for r in list_impact_reviews(s.assigned) if r['asset_id'] == aid)
    assess_impact(rid, s.assigned, 'Revision required', 'Correct the instructions')
    if submitted:
        db.update_knowledge_asset_status(aid, 'Draft', actor_id=s.assigned, feedback='Please amend wording')
    db.update_knowledge_asset(aid, process_id=target, actor_id=s.editor)
    db.update_sop_content(aid, {'procedure_steps': 'Corrected wording'}, actor_id=s.editor)
    _approve_sop(s, aid)
    db.init_db()
    with pytest.raises(ValueError):
        assess_impact(rid, s.assigned, 'Revision verified', 'Wrong ID', corrected_asset_id=s.assets[0])
    record = assess_impact(rid, s.assigned, 'Revision verified', 'Checked changes', corrected_asset_id=aid)
    assert record['corrected_asset_id'] == aid and record['publication_audit_id']
    assert record['corrected_version'] == 'v1.0' and record['target_process_id'] == target


def test_deleted_draft_history_is_recoverable_only_by_authorised_roles(sample):
    s = sample
    aid = db.insert_knowledge_asset('Non-public memo', asset_type='FAQ', process_id=s.pid, **s.meta)
    publish(s)
    rid = next(r['id'] for r in list_impact_reviews(s.assigned) if r['asset_id'] == aid)
    with pytest.raises(sqlite3.IntegrityError):
        db.delete_knowledge_asset(aid, actor_id=s.editor)
    assess_impact(rid, s.assigned, 'Keep historical link', 'Obsolete draft')
    db.delete_knowledge_asset(aid, actor_id=s.editor)
    for legacy in (False, True):
        if legacy:
            # A draft deleted before this migration has only the DELETE audit entry.
            s.conn.execute('DELETE FROM impact_deleted_assets WHERE asset_id=?', (aid,))
            s.conn.commit()
        db.init_db()
        for who in (s.assigned, s.admin):
            row = next(r for r in list_impact_reviews(who, include_reviewed=True) if r['id'] == rid)
            assert row['asset']['deleted'] and not row['asset']['title']
            assert row['reason'] == 'Obsolete draft' and row['asset_id'] == aid
        for who in (s.viewer, s.other, s.editor):
            assert not list_impact_reviews(who, include_reviewed=True)


def test_v110_request_migrates_once_and_requires_new_evidence(sample):
    s = sample
    original = s.assets[0]
    replacement = publish(s)
    rid = list_impact_reviews(s.assigned)[0]['id']
    request = 'Please update both approval steps'
    assess_impact(rid, s.assigned, 'Revision required', request)
    # Recreate the old table shape with the existing request and audit events.
    for name in ('request_reason', 'request_digest', 'corrected_asset_id', 'corrected_version',
                 'publication_audit_id', 'request_after_id'):
        s.conn.execute('ALTER TABLE process_impact_reviews DROP COLUMN ' + name)
    s.conn.commit()
    db.init_db()
    [item] = list_impact_reviews(s.editor)
    assert item['request_reason'] == item['reason'] == request
    assert item['request_digest'] and item['request_after_id']
    assert item['reviewed_by'] == s.assigned
    with pytest.raises(ValueError, match='approved, changed'):
        assess_impact(rid, s.assigned, 'Revision verified', 'Nothing changed', corrected_asset_id=original)
    child = db.clone_adr_asset_version(original, actor_id=s.editor)
    db.update_sop_content(child, {'procedure_steps': 'Collect two signatures'}, actor_id=s.editor)
    db.update_knowledge_asset(child, process_id=replacement, actor_id=s.editor)
    _approve_sop(s, child)
    db.init_db()
    [updated] = list_impact_reviews(s.editor)
    assert updated['request_after_id'] == item['request_after_id']
    assert updated['request_digest'] == item['request_digest']
    decision = assess_impact(rid, s.assigned, 'Revision verified', 'Reviewed new instructions',
                             corrected_asset_id=child)
    assert decision['corrected_asset_id'] == child and decision['request_reason'] == request
