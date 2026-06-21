import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database
import governance
import scripts.scenario_seed as scenario_seed


def _seed(tmp_path):
    return scenario_seed.seed_framework_scenarios(str(tmp_path / 'framework_validation.db'))


def test_queue_inclusion_and_exclusion_for_reviewer(tmp_path):
    seed = _seed(tmp_path)
    actors = seed['actors']
    p = seed['processes']

    my_work = database.get_my_work_rows(actors['reviewer'])
    waiting_ids = {(row['item_type'], row['id']) for row in my_work['waiting_review']}

    assert ('process', p['p2_under_review_reviewer']) in waiting_ids
    assert ('process', p['p1_draft_editor']) not in waiting_ids


def test_validation_vs_periodic_review_separation(tmp_path):
    seed = _seed(tmp_path)
    actors = seed['actors']
    p = seed['processes']

    assigned_due = database.build_review_calendar_rows(actor_id=actors['reviewer'], role='Reviewer', scope='assigned', window='all')
    ids = {row['entity_id'] for row in assigned_due if row['entity_kind'] == 'Process'}

    assert p['p3_due_reviewer'] in ids
    assert p['p4_due_editor'] not in ids


def test_action_permissions_for_role_and_state(tmp_path):
    seed = _seed(tmp_path)
    actors = seed['actors']
    p = seed['processes']

    under_review = database.get_process_by_id(p['p2_under_review_reviewer'])
    assert governance.can_approve_publish(under_review, actors['reviewer'], 'Reviewer')
    assert not governance.can_approve_publish(under_review, actors['viewer'], 'Viewer')

    published_viewer = database.get_process_by_id(p['p5_viewer_visible'])
    assert governance.can_view_process(published_viewer, actors['viewer'], 'Viewer')[0]
    assert not governance.can_edit_process(published_viewer, actors['viewer'], 'Viewer')
    assert not governance.can_approve_publish(published_viewer, actors['viewer'], 'Viewer')
    assert not governance.can_actor_mark_reviewed(actors['viewer'], 'Viewer', 'Process', published_viewer)[0]


def test_role_visibility_and_access_group_restrictions(tmp_path):
    seed = _seed(tmp_path)
    actors = seed['actors']
    kas = seed['kas']

    restricted = database.get_knowledge_asset(kas['k3_restricted'])

    assert governance.can_view_asset(restricted, actors['restricted_with_group'], 'Viewer')[0]
    assert not governance.can_view_asset(restricted, actors['restricted_without_group'], 'Viewer')[0]


def test_returned_for_changes_and_timeline_events(tmp_path):
    seed = _seed(tmp_path)
    actors = seed['actors']
    p = seed['processes']
    adrs = seed['adrs']

    returned_adr = database.get_knowledge_asset(adrs['a4_returned'])
    assert returned_adr['status'] == 'Draft'
    comments = database.get_review_comments('asset', adrs['a4_returned'])
    assert comments and 'rollback strategy' in comments[0]['message'].lower()

    process_timeline = database.get_item_timeline('process', p['p1_draft_editor'])
    adr_timeline = database.get_item_timeline('knowledge_asset', adrs['a4_returned'])

    assert any(ev['event_type'] in ('Submitted for Review', 'Approved / Published', 'Resubmitted') for ev in process_timeline)
    assert any(ev['event_type'] == 'Feedback Added' for ev in adr_timeline)

    # Reviewer is periodic assignee on p6_overdue; editor is not.
    overdue = database.get_process_by_id(p['p6_overdue'])
    assert governance.can_actor_mark_reviewed(actors['reviewer'], 'Reviewer', 'Process', overdue)[0]
    assert not governance.can_actor_mark_reviewed(actors['editor'], 'Editor', 'Process', overdue)[0]
