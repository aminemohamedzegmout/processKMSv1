import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database


def _reset_db(tmp_path, monkeypatch):
    if database._conn is not None:
        database._conn.close()
    monkeypatch.setattr(database, 'DB_NAME', str(tmp_path / 'my_work_handoff.db'))
    database._conn = None
    database.init_db()


def _row_has_explanations(rows):
    assert rows
    assert all((r.get('why_here') or '').strip() for r in rows)
    assert all((r.get('next_actor') or '').strip() for r in rows)


def test_role_adaptive_queue_builders(tmp_path, monkeypatch):
    _reset_db(tmp_path, monkeypatch)

    admin_id = database.insert_employee('Admin', 'admin@example.com', 'Dept', 'Inst', role='Admin')
    reviewer_id = database.insert_employee('Reviewer', 'reviewer@example.com', 'Dept', 'Inst', role='Reviewer')
    editor_id = database.insert_employee('Editor', 'editor@example.com', 'Dept', 'Inst', role='Editor')
    viewer_id = database.insert_employee('Viewer', 'viewer@example.com', 'Dept', 'Inst', role='Viewer')

    # editor queues
    p_draft = database.insert_process('Draft owned', 'd', status='Draft', owner_actor_id=editor_id, validator_actor_id=reviewer_id, effective_date='2025-01-01')
    database.insert_process('Needs metadata', 'd', status='Draft', owner_actor_id=editor_id, validator_actor_id=None)
    database.insert_process('Returned', 'd', status='Draft', owner_actor_id=editor_id, validator_actor_id=reviewer_id, has_pending_feedback=1)
    database.insert_process('Waiting review', 'd', status='Under Review', owner_actor_id=editor_id, validator_actor_id=reviewer_id)
    database.insert_process('Published due', 'd', status='Published', owner_actor_id=editor_id, validator_actor_id=reviewer_id, next_review_date='2000-01-01')

    # reviewer queues
    database.insert_process('Needs reviewer validation', 'd', status='Under Review', owner_actor_id=editor_id, validator_actor_id=reviewer_id)
    database.insert_process('Periodic assigned', 'd', status='Published', owner_actor_id=editor_id, validator_actor_id=reviewer_id, next_review_date='2100-01-01')
    database.insert_process('Overdue assigned', 'd', status='Published', owner_actor_id=editor_id, validator_actor_id=reviewer_id, next_review_date='2000-01-01')

    # admin governance issue
    database.insert_process('Orphaned published', 'd', status='Published', owner_actor_id=None, validator_actor_id=None)

    # viewer signals
    database.log_recent_activity(viewer_id, 'process', p_draft)

    editor = database.build_editor_work_queues(editor_id)
    assert any(r['id'] == p_draft for r in editor['my_drafts'])
    assert editor['returned_changes']
    assert editor['submission_fixes']
    _row_has_explanations(editor['my_drafts'])

    reviewer = database.build_reviewer_work_queues(reviewer_id)
    assert reviewer['validation_assigned']
    assert reviewer['periodic_assigned']
    assert reviewer['overdue_assigned']
    _row_has_explanations(reviewer['validation_assigned'])

    admin = database.build_admin_work_queues(admin_id)
    assert admin['broken_governance']
    _row_has_explanations(admin['broken_governance'])

    viewer = database.build_viewer_work_queues(viewer_id)
    assert viewer['recent_items']
    assert 'saved_items' in viewer


def test_viewer_accessible_published_respects_access_groups(tmp_path, monkeypatch):
    _reset_db(tmp_path, monkeypatch)

    viewer_id = database.insert_employee('Viewer', 'viewer2@example.com', 'Dept', 'Inst', role='Viewer')
    editor_id = database.insert_employee('Editor', 'editor2@example.com', 'Dept', 'Inst', role='Editor')

    database.create_access_group('restricted-g')
    restricted_gid = next(g[0] for g in database.get_access_groups() if g[1] == 'restricted-g')

    public_pid = database.insert_process(
        'Public Published', 'd', status='Published', owner_actor_id=editor_id, classification='Public'
    )
    restricted_pid = database.insert_process(
        'Restricted Published', 'd', status='Published', owner_actor_id=editor_id,
        classification='Restricted', access_group_id=restricted_gid
    )

    viewer_queues = database.build_viewer_work_queues(viewer_id)
    visible_ids = {r['id'] for r in viewer_queues['accessible_published'] if r.get('item_type') == 'process'}
    assert public_pid in visible_ids
    assert restricted_pid not in visible_ids

    database.set_actor_access_groups(viewer_id, [restricted_gid])
    viewer_queues_after = database.build_viewer_work_queues(viewer_id)
    visible_ids_after = {r['id'] for r in viewer_queues_after['accessible_published'] if r.get('item_type') == 'process'}
    assert restricted_pid in visible_ids_after


def test_reviewer_validation_and_review_calendar_parity(tmp_path, monkeypatch):
    _reset_db(tmp_path, monkeypatch)

    reviewer_id = database.insert_employee('Reviewer', 'reviewer3@example.com', 'Dept', 'Inst', role='Reviewer')
    editor_id = database.insert_employee('Editor', 'editor3@example.com', 'Dept', 'Inst', role='Editor')

    pid = database.insert_process(
        'Parity Process',
        'd',
        status='Under Review',
        owner_actor_id=editor_id,
        validator_actor_id=reviewer_id,
        effective_date='2026-01-01',
        next_review_date='2030-01-01',
    )

    reviewer_queues = database.build_reviewer_work_queues(reviewer_id)
    validation_ids = {r['id'] for r in reviewer_queues['validation_assigned'] if r.get('item_type') == 'process'}
    periodic_ids = {r['id'] for r in reviewer_queues['periodic_assigned'] if r.get('item_type') == 'process'}
    assert pid in validation_ids
    assert pid not in periodic_ids

    governance_rows = database.get_governance_process_rows(status='Under Review', limit=100)
    assert pid in {r['id'] for r in governance_rows}

    review_rows = database.build_review_calendar_rows(actor_id=reviewer_id, role='Reviewer', scope='assigned', window='all')
    assert pid not in {r['entity_id'] for r in review_rows if r['entity_kind'] == 'Process'}
