"""Regression tests for review, versioning and attribution across all six asset types.

Only display plumbing is replaced. Calls execute the release callbacks, policy,
SQLite writes, queues and evidence queries against per-test temporary stores.
"""
import json
import sqlite3
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import database as db
from pages.governance_page import GovernancePageMixin
from pages.model.capture_wizard_section import CaptureWizardSectionMixin
from pages.model.knowledge_assets_section import KnowledgeAssetsSectionMixin


FIELD_COUNTS = {'ADR': 6, 'KA': 8, 'SOP': 5, 'FAQ': 4, 'CHECKLIST': 4, 'AAR': 6}


@pytest.fixture
def records(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'assets.db'))
    db.init_db()
    conn = db.get_connection()

    def actor(name, role):
        return conn.execute('INSERT INTO actors(name, role) VALUES(?,?)', (name, role)).lastrowid

    result = SimpleNamespace(
        conn=conn,
        editor=actor('Owner', 'Editor'),
        reviewer=actor('Assigned', 'Reviewer'),
        other=actor('Other', 'Reviewer'),
        admin=actor('Supervisor', 'Admin'),
        process=conn.execute("INSERT INTO processes(name) VALUES('Claims')").lastrowid,
        group=conn.execute("INSERT INTO access_groups(name) VALUES('Casework')").lastrowid,
    )
    conn.commit()
    return result


class Form(CaptureWizardSectionMixin, KnowledgeAssetsSectionMixin, GovernancePageMixin):
    ka_is_draft_session = False

    def __init__(self, actor):
        self.current_user_actor_id = actor
        self.wizard_error_var = Mock()
        self.refresh_knowledge_assets_list = Mock()
        self.refresh_adr_permissions_ui = Mock()
        self.show_model = Mock()

    def _current_user_role(self):
        return db.get_employee_role(self.current_user_actor_id)

    def tr(self, key, default='', **values):
        return default.format(**values)

    def open_knowledge_asset(self, aid):
        self.current_asset_id = aid

    def _prompt_request_changes_note(self):
        return self.comment

    def edit(self, payload):
        record = db.get_knowledge_asset(self.current_asset_id)
        for field, column in (
            ('process', 'process_id'), ('owner', 'owner_actor_id'), ('validator', 'validator_actor_id'),
            ('effective', 'effective_date'), ('review_freq', 'review_frequency_months'),
            ('next_review', 'next_review_date'), ('classification', 'classification'),
            ('access_group', 'access_group_id'), ('ar', 'preferred_term_ar'), ('fr', 'preferred_term_fr'),
            ('title', 'title'), ('tags', 'tags'), ('synonyms', 'synonyms'), ('acronyms', 'acronyms'),
        ):
            setattr(self, f'ka_{field}_var', Mock(get=Mock(return_value=str(record[column] or ''))))
        self.ka_text_widgets = {k: Mock(get=Mock(return_value=v)) for k, v in payload.items()}
        self.save_adr()


def assert_content(aid, payload, status):
    item = db.get_knowledge_asset(aid)
    assert item['status'] == status
    assert {k: item[k] for k in payload} == payload
    return item


def create(records, kind='ADR', status='Published'):
    return db.insert_knowledge_asset(
        'Claims', actor_id=records.editor, asset_type=kind, process_id=records.process,
        status=status, owner_actor_id=records.editor, validator_actor_id=records.reviewer,
        effective_date='2026-01-01', next_review_date='2026-07-01', review_frequency_months=6,
        tags='priority', classification='Restricted', access_group_id=records.group,
        preferred_term_fr='dossier', preferred_term_ar='ملف', synonyms='file', acronyms='ABC',
    )


@pytest.mark.parametrize('kind', FIELD_COUNTS)
def test_periodic_review_is_repeatable_and_preserves_metadata(records, kind):
    aid = create(records, kind)
    before = db.get_knowledge_asset(aid)
    for _ in range(2):
        db.mark_knowledge_asset_reviewed(aid, records.reviewer)
        item = db.get_knowledge_asset(aid)
        assert item['last_reviewed_at']
        assert item['next_review_date'] == db.compute_next_review_date(db.date.today().isoformat(), 6)
        assert {k for k in item if item[k] != before[k]} <= {'updated_at', 'next_review_date', 'last_reviewed_at'}
    rows = db.get_review_calendar_asset_rows(validator_actor_id=records.reviewer)
    assert [(row['id'], row['entity_kind'], row['asset_type']) for row in rows] == [(aid, kind, kind)]
    images = records.conn.execute(
        "SELECT before_json, after_json FROM audit_log WHERE action='MARK_REVIEWED' AND entity_id=?", (aid,)
    ).fetchall()
    assert len(images) == 2
    for pair in images:
        for image in pair:
            data = json.loads(image)
            assert (data['version'], data['process_id'], data['validator_actor_id']) == ('v1.0', records.process, records.reviewer)
    with pytest.raises(PermissionError):
        db.mark_knowledge_asset_reviewed(aid, records.other)


@pytest.mark.parametrize('kind', FIELD_COUNTS)
def test_typed_capture_editor_and_queue_returns_publication_and_revision(records, kind):
    table = kind.lower() + '_content'
    keys = [r[1] for r in records.conn.execute(f'PRAGMA table_info({table})') if r[1] != 'asset_id']
    assert len(keys) == FIELD_COUNTS[kind]
    payload = {key: 'élément ' + key for key in keys}
    view = Form(records.editor)
    view.wizard_draft = dict(
        view._wizard_blank_draft(), asset_type=kind, title=kind, owner=str(records.editor),
        validator=str(records.reviewer), effective_date='2026-01-01', process=str(records.process),
        review_frequency_months='6', next_review_date='2026-07-01', content=payload.copy(),
    )
    view._wizard_current_step = 4
    assert view._wizard_validate_current_step()
    view._wizard_current_step = 6
    view._wizard_save_draft(submit=True)
    aid = view.current_asset_id
    assert_content(aid, payload, 'Under Review')
    for cycle in (1, 2):
        view.current_user_actor_id = records.reviewer
        view.comment = f'Request {cycle}'
        if cycle == 1:
            view.request_asset_changes()
        else:
            view._governance_request_changes_row({'type': kind, 'id': aid})
        assert_content(aid, payload, 'Draft')
        view.current_user_actor_id = records.editor
        old = payload.copy()
        payload[keys[-1]] = f'Edit {cycle}'
        view.edit(payload)
        item = assert_content(aid, payload, 'Draft')
        assert (item['has_pending_feedback'], item['last_feedback_message']) == (1, view.comment)
        row = records.conn.execute(
            "SELECT actor_id, actor_name, before_json, after_json, notes FROM audit_log "
            "WHERE action='UPDATE' AND entity_type=? ORDER BY id DESC LIMIT 1", (table,),
        ).fetchone()
        assert row[:2] == (records.editor, 'Owner')
        assert json.loads(row[2]) == dict(old, asset_id=aid)
        assert json.loads(row[3]) == dict(payload, asset_id=aid)
        assert row[4] == 'version=v1.0'
        view.submit_adr_for_review()
        item = assert_content(aid, payload, 'Under Review')
        assert (item['has_pending_feedback'], item['last_feedback_message']) == (0, view.comment)
    view.current_user_actor_id = records.reviewer
    view.publish_adr()
    original = assert_content(aid, payload, 'Published')
    assert original['approved_at']
    comments = db.get_review_comments('asset', aid)
    assert [(row['message'], row['author_actor_id']) for row in comments] == [
        ('Request 2', records.reviewer), ('Request 1', records.reviewer)]
    transitions = records.conn.execute(
        "SELECT actor_name, actor_id, before_json, after_json FROM audit_log WHERE entity_type='knowledge_asset' "
        "AND entity_id=? AND action IN ('STATUS_CHANGE','PUBLISH') ORDER BY id", (aid,)
    ).fetchall()
    assert len(transitions) == 6
    for index, (name, actor, before, after) in enumerate(transitions):
        pre, post = json.loads(before), json.loads(after)
        assert pre['version'] == post['version'] == 'v1.0'
        assert pre['id'] == post['id'] == aid
        assert (name, actor) == (('Owner', records.editor) if index % 2 == 0 else ('Assigned', records.reviewer))
        assert (pre['status'], post['status']) == (
            ('Draft', 'Under Review') if index % 2 == 0 else ('Under Review', 'Published' if index == 5 else 'Draft'))
    events = [e['event_type'] for e in db.get_item_timeline('knowledge_asset', aid) if e['source'] == 'item_event']
    assert events.count('Changes Requested') == 2
    assert events.count('Resubmitted') == 2
    assert events.count('Submitted for Review') == 1
    history = db.build_item_evidence(kind, aid, records.reviewer)
    assert history['ownership']['created_by'] == 'Owner'
    assert history['ownership']['last_updated_by'] == 'Assigned'
    edits = [e for e in history['timeline'] if e['event_type'] == 'Content Updated']
    assert [(e['source'], e['version'], e['actor_name']) for e in edits] == [(table, 'v1.0', 'Owner')] * 2

    view.current_user_actor_id = records.editor
    view.create_new_adr_version()
    child = view.current_asset_id
    assert_content(aid, payload, 'Published')
    successor = assert_content(child, payload, 'Draft')
    assert (successor['version'], successor['process_id'], successor['supersedes_asset_id']) == ('v1.1', records.process, aid)
    assert not db.get_review_comments('asset', child)
    assert db.build_item_evidence(kind, aid, records.reviewer)['version_lineage']['superseded_by'] is None
    with pytest.raises(db.AssetVersionConflict):
        db.clone_adr_asset_version(aid, records.editor)
    revised = dict(payload, **{keys[0]: 'Revised'})
    view.edit(revised)
    view.submit_adr_for_review()
    view.current_user_actor_id = records.reviewer
    view._governance_publish_row({'type': kind, 'id': child})
    assert_content(aid, payload, 'Superseded')
    assert_content(child, revised, 'Published')
    assert db.build_item_evidence(kind, aid, records.reviewer)['version_lineage']['superseded_by'] == child
    evidence = db.build_item_evidence(kind, child, records.reviewer)
    assert evidence['identity']['type'] == kind
    assert evidence['version_lineage']['derived_from'] == aid
    assert records.conn.execute("SELECT id FROM knowledge_assets WHERE status='Published'").fetchall() == [(child,)]


def test_patch_semantics_and_restricted_retirement(records, monkeypatch):
    aid = create(records)
    db.update_knowledge_asset(aid, records.editor, title='Changed', tags=None)
    item = db.get_knowledge_asset(aid)
    assert item['process_id'] == records.process and item['tags'] is None
    assert item['preferred_term_ar'] == 'ملف'
    with pytest.raises(ValueError):
        db.update_knowledge_asset(aid, records.reviewer, status='Retired')
    with pytest.raises(PermissionError):
        db.update_knowledge_asset_status(aid, 'Retired', records.reviewer)
    warn = Mock()
    monkeypatch.setattr('tkinter.messagebox.showwarning', warn)
    view = Form(records.reviewer)
    view.open_knowledge_asset(aid)
    view.retire_adr()
    warn.assert_called_once()
    assert db.get_knowledge_asset(aid)['status'] == 'Published'
    view.current_user_actor_id = records.admin
    view.retire_adr()
    assert db.get_knowledge_asset(aid)['status'] == 'Retired'


def test_rollback_when_audit_cannot_be_written(records):
    original = create(records)
    child = db.clone_adr_asset_version(original, records.editor)
    db.update_knowledge_asset_status(child, 'Under Review', records.editor)
    records.conn.execute("""
        CREATE TRIGGER fail_write BEFORE INSERT ON audit_log WHEN NEW.action IN ('PUBLISH','STATUS_CHANGE')
        BEGIN SELECT RAISE(ABORT, 'audit unavailable'); END
    """)
    for status, note in [('Draft', 'Return this'), ('Published', None)]:
        with pytest.raises(sqlite3.IntegrityError, match='audit unavailable'):
            db.update_knowledge_asset_status(child, status, records.reviewer, feedback=note)
        assert db.get_knowledge_asset(original)['status'] == 'Published'
        assert db.get_knowledge_asset(child)['status'] == 'Under Review'
        assert not db.get_review_comments('asset', child)
        assert not db.get_knowledge_asset(child)['has_pending_feedback']


def test_cancelled_revision_and_withdrawn_predecessor(records):
    original = create(records)
    child = db.clone_adr_asset_version(original, records.editor)
    db.delete_knowledge_asset(child, records.editor)
    assert db.get_knowledge_asset(original)['status'] == 'Published'
    assert db.get_knowledge_asset(child) is None
    assert not records.conn.execute('SELECT * FROM adr_content WHERE asset_id=?', (child,)).fetchall()
    replacement = db.clone_adr_asset_version(original, records.editor)
    db.update_knowledge_asset_status(replacement, 'Under Review', records.editor)
    db.update_knowledge_asset_status(original, 'Retired', records.admin)
    with pytest.raises(db.AssetVersionConflict):
        db.update_knowledge_asset_status(replacement, 'Published', records.reviewer)
    assert db.get_knowledge_asset(replacement)['status'] == 'Under Review'
    assert db.get_knowledge_asset(original)['status'] == 'Retired'


def test_legacy_link_migration_is_idempotent(records):
    source = create(records)
    child = create(records, status='Draft')
    unrelated = create(records, status='Draft')
    db.log_audit(records.editor, 'CLONE_VERSION', 'knowledge_asset', source, {'id': source}, {'new_asset_id': child})
    records.conn.execute('DROP INDEX idx_asset_predecessor')
    records.conn.execute('ALTER TABLE knowledge_assets DROP COLUMN supersedes_asset_id')
    db.init_db()
    db.init_db()
    assert db.get_knowledge_asset(child)['supersedes_asset_id'] == source
    assert db.get_knowledge_asset(unrelated)['supersedes_asset_id'] is None
    assert db.get_knowledge_asset(source)['status'] == 'Published'
