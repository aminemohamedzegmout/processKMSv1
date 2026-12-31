"""Create new demo data and run framework scenario validations.

Usage:
  python -m scripts.scenario_seed --db demo_framework.db --validate
"""

from __future__ import annotations

import argparse
from datetime import date, timedelta
from pathlib import Path
from typing import Dict, Tuple

import database
import governance


PROCESS_NAMES = {
    'p1_draft_editor': 'Process Alpha Draft',
    'p2_under_review_reviewer': 'Process Beta Under Review',
    'p3_due_reviewer': 'Process Gamma Review Due Reviewer',
    'p4_due_editor': 'Process Delta Review Due Editor',
    'p5_viewer_visible': 'Process Epsilon Viewer Visible',
    'p6_overdue': 'Process Zeta Overdue Published',
    'p7_broken_governance': 'Process Eta Governance Gap',
}

ADR_NAMES = {
    'a1_draft': 'ADR Login Choice Draft',
    'a2_under_review': 'ADR API Versioning Under Review',
    'a3_published': 'ADR Data Retention Published',
    'a4_returned': 'ADR Procurement Return Loop',
}

KA_NAMES = {
    'k1_published': 'KA Printer Access Guide',
    'k2_low_helpfulness': 'KA VPN Quick Fix Candidate',
    'k3_restricted': 'KA Restricted Lab Procedure',
    'k4_returned': 'KA Password Reset Return Loop',
}


ACTORS = {
    'admin': ('Admin User', 'Admin'),
    'editor': ('Editor User', 'Editor'),
    'reviewer': ('Reviewer User', 'Reviewer'),
    'viewer': ('Viewer User', 'Viewer'),
    'editor_2': ('Editor Two User', 'Editor'),
    'reviewer_2': ('Reviewer Two User', 'Reviewer'),
    'restricted_with_group': ('Restricted Viewer User', 'Viewer'),
    'restricted_without_group': ('Unrestricted Viewer User', 'Viewer'),
}


def _reset_database(db_path: str):
    """Create an isolated fixture without replacing an existing database."""
    path = Path(db_path).expanduser().absolute()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(mode=0o600, exist_ok=False)
    if database._conn is not None:
        database._conn.close()
    database._conn = None

    database.DB_NAME = str(path)
    database._db_path = None
    database._db_source = None
    database._conn_path = None
    database.init_db()


def _create_actors() -> Dict[str, int]:
    actor_ids = {}
    for key, (name, role) in ACTORS.items():
        actor_ids[key] = database.insert_employee(name, f'{role} Position', 'KM', 'KM Institute', role=role)
    return actor_ids


def seed_framework_scenarios(db_path: str = 'demo_framework.db') -> Dict:
    _reset_database(db_path)

    actors = _create_actors()
    today = date.today()
    due_now = today.strftime('%Y-%m-%d')
    due_soon = (today + timedelta(days=2)).strftime('%Y-%m-%d')
    overdue = (today - timedelta(days=10)).strftime('%Y-%m-%d')

    database.create_access_group('KM Restricted Group', actor_id=actors['admin'])
    access_group_id = [gid for gid, name in database.get_access_groups() if name == 'KM Restricted Group'][0]
    database.set_actor_access_groups(actors['reviewer'], [access_group_id], changed_by_actor_id=actors['admin'])
    database.set_actor_access_groups(actors['editor'], [access_group_id], changed_by_actor_id=actors['admin'])
    database.set_actor_access_groups(actors['restricted_with_group'], [access_group_id], changed_by_actor_id=actors['admin'])

    processes = {
        'p1_draft_editor': database.insert_process(
            PROCESS_NAMES['p1_draft_editor'],
            'Draft process owned by editor for My Drafts validation.',
            status='Draft',
            owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'],
            effective_date=due_now,
            classification='Internal',
            institution='KM Institute',
            department='KM',
        ),
        'p2_under_review_reviewer': database.insert_process(
            PROCESS_NAMES['p2_under_review_reviewer'],
            'Under Review process assigned to reviewer validation queue.',
            status='Under Review',
            owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'],
            effective_date=due_now,
            classification='Internal',
        ),
        'p3_due_reviewer': database.insert_process(
            PROCESS_NAMES['p3_due_reviewer'],
            'Published process due for reviewer periodic review.',
            status='Published',
            owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'],
            effective_date=due_now,
            review_frequency_months=6,
            next_review_date=due_soon,
            classification='Internal',
        ),
        'p4_due_editor': database.insert_process(
            PROCESS_NAMES['p4_due_editor'],
            'Published process due for editor periodic review.',
            status='Published',
            owner_actor_id=actors['editor'],
            validator_actor_id=actors['editor'],
            effective_date=due_now,
            review_frequency_months=6,
            next_review_date=due_now,
            classification='Internal',
        ),
        'p5_viewer_visible': database.insert_process(
            PROCESS_NAMES['p5_viewer_visible'],
            'Published process visible/openable by viewer, read-only.',
            status='Published',
            owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'],
            effective_date=due_now,
            review_frequency_months=12,
            next_review_date=(today + timedelta(days=30)).strftime('%Y-%m-%d'),
            classification='Public',
        ),
        'p6_overdue': database.insert_process(
            PROCESS_NAMES['p6_overdue'],
            'Published process overdue for review.',
            status='Published',
            owner_actor_id=actors['editor_2'],
            validator_actor_id=actors['reviewer'],
            effective_date=(today - timedelta(days=180)).strftime('%Y-%m-%d'),
            review_frequency_months=3,
            next_review_date=overdue,
            classification='Internal',
        ),
        'p7_broken_governance': database.insert_process(
            PROCESS_NAMES['p7_broken_governance'],
            'Published governance exception item (missing validator and review date).',
            status='Published',
            owner_actor_id=actors['editor_2'],
            validator_actor_id=None,
            effective_date=(today - timedelta(days=90)).strftime('%Y-%m-%d'),
            classification='Internal',
            review_frequency_months=6,
            next_review_date=None,
        ),
    }

    adrs = {
        'a1_draft': database.insert_knowledge_asset(
            ADR_NAMES['a1_draft'], actor_id=actors['editor'], process_id=processes['p1_draft_editor'],
            asset_type='ADR', status='Draft', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Internal'
        ),
        'a2_under_review': database.insert_knowledge_asset(
            ADR_NAMES['a2_under_review'], actor_id=actors['editor'], process_id=processes['p2_under_review_reviewer'],
            asset_type='ADR', status='Under Review', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Internal'
        ),
        'a3_published': database.insert_knowledge_asset(
            ADR_NAMES['a3_published'], actor_id=actors['editor'], process_id=processes['p3_due_reviewer'],
            asset_type='ADR', status='Published', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Internal', next_review_date=due_soon
        ),
        'a4_returned': database.insert_knowledge_asset(
            ADR_NAMES['a4_returned'], actor_id=actors['editor'], process_id=processes['p3_due_reviewer'],
            asset_type='ADR', status='Draft', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Internal'
        ),
    }
    database.update_knowledge_asset_status(adrs['a4_returned'], 'Under Review', actor_id=actors['editor'])
    database.update_knowledge_asset_status(adrs['a4_returned'], 'Draft', actor_id=actors['reviewer'],
                                           feedback='Please add procurement risk rationale and rollback strategy.')

    kas = {
        'k1_published': database.insert_knowledge_asset(
            KA_NAMES['k1_published'], actor_id=actors['editor'], process_id=processes['p3_due_reviewer'],
            asset_type='KA', status='Published', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Internal', tags='printer,access'
        ),
        'k2_low_helpfulness': database.insert_knowledge_asset(
            KA_NAMES['k2_low_helpfulness'], actor_id=actors['editor'], process_id=processes['p6_overdue'],
            asset_type='KA', status='Published', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Internal', tags='vpn,quick-fix'
        ),
        'k3_restricted': database.insert_knowledge_asset(
            KA_NAMES['k3_restricted'], actor_id=actors['editor'], process_id=processes['p5_viewer_visible'],
            asset_type='KA', status='Published', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Restricted',
            access_group_id=access_group_id, tags='lab,procedure'
        ),
        'k4_returned': database.insert_knowledge_asset(
            KA_NAMES['k4_returned'], actor_id=actors['editor'], process_id=processes['p4_due_editor'],
            asset_type='KA', status='Draft', owner_actor_id=actors['editor'],
            validator_actor_id=actors['reviewer'], effective_date=due_now, classification='Internal', tags='password,reset'
        ),
    }
    database.update_knowledge_asset_status(kas['k4_returned'], 'Under Review', actor_id=actors['editor'])
    database.update_knowledge_asset_status(kas['k4_returned'], 'Draft', actor_id=actors['reviewer'],
                                           feedback='Add clearer pre-checks before reset and user verification step.')

    database.insert_ka_feedback(actors['viewer'], kas['k2_low_helpfulness'], 'vpn quick fix', False, notes='Did not solve root cause.')
    database.insert_ka_feedback(actors['viewer'], kas['k2_low_helpfulness'], 'vpn quick fix', False, notes='Still fails after steps.')

    database.update_process_status(processes['p1_draft_editor'], 'Under Review', actor_id=actors['editor'])
    database.update_process_status(
        processes['p1_draft_editor'], 'Draft', actor_id=actors['reviewer'],
        feedback='Clarify the approval steps and resubmit the procedure.', strict=True,
    )

    return {
        'db_path': str(Path(db_path).resolve()),
        'actors': actors,
        'access_group_id': access_group_id,
        'processes': processes,
        'adrs': adrs,
        'kas': kas,
    }


def run_framework_validation(seed: Dict) -> Dict[str, Tuple[bool, str]]:
    actors = seed['actors']
    p = seed['processes']
    adrs = seed['adrs']
    kas = seed['kas']

    checks = {}

    editor_my_work = database.get_my_work_rows(actors['editor'])
    checks['S1 Editor Draft'] = (
        any(r['item_type'] == 'process' and r['id'] == p['p1_draft_editor'] for r in editor_my_work['drafts']),
        'Editor sees owned draft in My Drafts.',
    )

    reviewer_my_work = database.get_my_work_rows(actors['reviewer'])
    checks['S2 Reviewer Validation Queue'] = (
        any(r['item_type'] == 'process' and r['id'] == p['p2_under_review_reviewer'] for r in reviewer_my_work['waiting_review']),
        'Reviewer sees assigned Under Review process in Validation Queue.',
    )

    checks['S3 Reviewer Approve Assigned'] = (
        governance.can_approve_publish(database.get_process_by_id(p['p2_under_review_reviewer']), actors['reviewer'], 'Reviewer'),
        'Reviewer can approve assigned Under Review process.',
    )

    adr_feedback = database.get_review_comments('asset', adrs['a4_returned'])
    checks['S4 Returned for Changes Feedback'] = (
        database.get_knowledge_asset(adrs['a4_returned'])['status'] == 'Draft' and bool(adr_feedback),
        'Request changes returns to Draft with visible feedback history.',
    )

    reviewer_due = database.build_review_calendar_rows(actor_id=actors['reviewer'], role='Reviewer', scope='assigned', window='all')
    checks['S5 Reviewer Calendar Due Item'] = (
        any(r['entity_kind'] == 'Process' and r['entity_id'] == p['p3_due_reviewer'] for r in reviewer_due),
        'Reviewer assigned due item appears in assigned review calendar.',
    )

    checks['S6 Reviewer Excludes Editor-Assigned Due Item'] = (
        not any(r['entity_kind'] == 'Process' and r['entity_id'] == p['p4_due_editor'] for r in reviewer_due),
        'Editor-assigned periodic review does not show in reviewer-assigned calendar.',
    )

    viewer_process = database.get_process_by_id(p['p5_viewer_visible'])
    viewer_open = governance.can_view_process(viewer_process, actors['viewer'], 'Viewer')[0]
    can_edit = governance.can_edit_process(viewer_process, actors['viewer'], 'Viewer')
    can_approve = governance.can_approve_publish(viewer_process, actors['viewer'], 'Viewer')
    can_mark_reviewed = governance.can_actor_mark_reviewed(actors['viewer'], 'Viewer', 'Process', viewer_process)[0]
    checks['S7 Viewer Openable Non-Actionable'] = (
        viewer_open and (not can_edit) and (not can_approve) and (not can_mark_reviewed),
        'Viewer can open published item but cannot perform governance actions.',
    )

    restricted_ka = database.get_knowledge_asset(kas['k3_restricted'])
    checks['S8 Access Group Restriction'] = (
        governance.can_view_asset(restricted_ka, actors['restricted_with_group'], 'Viewer')[0]
        and not governance.can_view_asset(restricted_ka, actors['restricted_without_group'], 'Viewer')[0],
        'Restricted item only visible to matching access-group actor.',
    )

    admin_governance_rows = database.get_governance_process_rows(status='Published', overdue_only=False, limit=2000)
    checks['S9 Admin Governance Exception'] = (
        any(row['id'] == p['p7_broken_governance'] and (not row['validator_actor_id'] or not row['next_review_date']) for row in admin_governance_rows),
        'Admin can identify governance-gap item.',
    )

    process_timeline = database.get_item_timeline('process', p['p1_draft_editor'])
    adr_timeline = database.get_item_timeline('knowledge_asset', adrs['a4_returned'])
    checks['S10 Timeline Events'] = (
        len(process_timeline) >= 3 and any(ev['event_type'] == 'Feedback Added' for ev in adr_timeline),
        'Timeline/history has workflow and feedback events for process + ADR/KA.',
    )

    return checks


def print_seed_summary(seed: Dict):
    print(f"[seed] demo dataset ready: {seed['db_path']}")
    print('[seed] actors:')
    for key, actor_id in seed['actors'].items():
        print(f'  - {key}: id={actor_id} ({ACTORS[key][0]})')

    print('[seed] processes:')
    for key, entity_id in seed['processes'].items():
        print(f'  - {key}: id={entity_id} ({PROCESS_NAMES[key]})')

    print('[seed] ADRs:')
    for key, entity_id in seed['adrs'].items():
        print(f'  - {key}: id={entity_id} ({ADR_NAMES[key]})')

    print('[seed] KAs:')
    for key, entity_id in seed['kas'].items():
        print(f'  - {key}: id={entity_id} ({KA_NAMES[key]})')


def main():
    parser = argparse.ArgumentParser(description='Create KM framework demo data and optionally validate scenarios.')
    parser.add_argument('--db', default='demo_framework.db', help='SQLite DB path for isolated demo data')
    parser.add_argument('--validate', action='store_true', help='Run scenario pass/fail validation output')
    args = parser.parse_args()

    try:
        seed = seed_framework_scenarios(args.db)
    except FileExistsError:
        parser.error('Choose a new database path. The existing file has been left untouched.')
    print_seed_summary(seed)

    if args.validate:
        results = run_framework_validation(seed)
        for scenario, (ok, note) in results.items():
            state = 'PASS' if ok else 'FAIL'
            print(f'[scenario] {scenario} -> {state}')
            if not ok:
                print(f'  expected: {note}')
        if not all(ok for ok, _ in results.values()):
            raise SystemExit(1)


if __name__ == '__main__':
    main()
