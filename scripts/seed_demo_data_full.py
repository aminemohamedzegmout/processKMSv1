"""Seed the database with realistic demo data (multi-part script).

PART 1 seeds: actors, institutions, departments, and access groups.
PART 2 seeds: processes and their tasks.
PART 3 seeds: knowledge assets across all six types
              (KA, ADR, SOP, FAQ, Checklist, AAR).
PART 4 seeds: KM strategy, knowledge audit, governance, sharing & culture,
              reports, admin, and deployment.

Usage:
  python scripts/seed_demo_data_full.py
  python scripts/seed_demo_data_full.py --force
  python scripts/seed_demo_data_full.py --reset
  python scripts/seed_demo_data_full.py --part2
  python scripts/seed_demo_data_full.py --part3
  python scripts/seed_demo_data_full.py --part4
  python scripts/seed_demo_data_full.py --all
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

# Make sure project root is on sys.path so `import database` works.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import database


ACCESS_GROUPS = ['Public', 'Internal Staff', 'Compliance Team', 'Management']


# (name, position, department, institution, role, [access_group_names])
ACTORS = [
    ('Test Editor',       'Editor',              'IT',         'Public Service',         'Editor',   ['Internal Staff']),
    ('Test Reviewer',     'Reviewer',            'Operations', 'Public Service',         'Reviewer', ['Internal Staff']),
    ('Test Viewer',       'Viewer',              'HR',         'Public Service',         'Viewer',   ['Internal Staff']),
    ('Sara Mansouri',     'Project Manager',     'IT',         'Public Service',         'Editor',   ['Internal Staff']),
    ('Ahmed Bennani',     'Senior Analyst',      'Operations', 'Ministry of Finance',    'Reviewer', ['Internal Staff']),
    ('Fatima El Idrissi', 'Department Head',     'HR',         'Ministry of Education',  'Admin',    ['Internal Staff', 'Management']),
    ('Karim Tazi',        'Specialist',          'Compliance', 'Ministry of Justice',    'Editor',   ['Internal Staff', 'Compliance Team']),
    ('Nadia Alami',       'Process Owner',       'Quality',    'Public Service',         'Editor',   ['Internal Staff']),
    ('Youssef Berrada',   'Knowledge Coordinator', 'IT',       'Public Service',         'Reviewer', ['Internal Staff']),
]


# Process specs. Each entry: (key, dict of process kwargs, list of (actor_name, category, subtype, label) tasks)
PROCESSES = [
    {
        'name': 'Employee Onboarding Process',
        'description': 'Standard procedure for onboarding new employees to ensure consistent integration into the organization.',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Sara Mansouri',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'institution': 'Public Service',
        'department': 'HR',
        'effective_date': '2025-09-01',
        'last_reviewed_at': '2026-01-15',
        'review_frequency_months': 12,
        'tasks': [
            ('Sara Mansouri',     'Activity', 'Manual', 'Receive new hire request from HR'),
            ('Fatima El Idrissi', 'Activity', 'Manual', 'Verify documents and credentials'),
            ('Youssef Berrada',   'Activity', 'Manual', 'Create user accounts and access permissions'),
            ('Fatima El Idrissi', 'Activity', 'Manual', 'Conduct welcome session'),
            ('Sara Mansouri',     'Activity', 'Manual', 'Confirm onboarding completion'),
        ],
    },
    {
        'name': 'Document Approval Workflow',
        'description': 'Standardized workflow for submitting, reviewing, approving, and archiving organizational documents.',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Nadia Alami',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'institution': 'Public Service',
        'department': 'Operations',
        'effective_date': '2025-10-01',
        'review_frequency_months': 12,
        'tasks': [
            ('Nadia Alami',  'Activity', 'Manual', 'Submit document'),
            ('Ahmed Bennani', 'Activity', 'Manual', 'Review by manager'),
            ('Ahmed Bennani', 'Activity', 'Manual', 'Get approval signature'),
            ('Nadia Alami',  'Activity', 'Manual', 'Archive document'),
        ],
    },
    {
        'name': 'Expense Reimbursement',
        'description': 'Procedure for submitting, validating, approving and processing employee expense reimbursements.',
        'status': 'Under Review',
        'version': 'v1.0',
        'owner': 'Karim Tazi',
        'validator': 'Ahmed Bennani',
        'classification': 'Confidential',
        'institution': 'Ministry of Justice',
        'department': 'Compliance',
        'effective_date': '2025-11-15',
        'review_frequency_months': 12,
        'tasks': [
            ('Karim Tazi',   'Activity', 'Manual',         'Submit receipts'),
            ('Karim Tazi',   'Activity', 'Manual',         'Validate amounts'),
            ('Ahmed Bennani', 'Activity', 'Manual',        'Approve by manager'),
            ('Karim Tazi',   'Activity', 'System',         'Process payment'),
            ('Karim Tazi',   'Activity', 'Notification',   'Notify employee'),
            ('Karim Tazi',   'Activity', 'Manual',         'Archive records'),
        ],
    },
    {
        'name': 'Annual Performance Review',
        'description': 'Annual cycle for evaluating employee performance through self, manager, and peer feedback.',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Fatima El Idrissi',
        'validator': 'Fatima El Idrissi',
        'classification': 'Confidential',
        'institution': 'Ministry of Education',
        'department': 'HR',
        'effective_date': '2025-12-01',
        'review_frequency_months': 12,
        'tasks': [
            ('Fatima El Idrissi', 'Activity', 'Manual', 'Self-evaluation'),
            ('Fatima El Idrissi', 'Activity', 'Manual', 'Manager review'),
            ('Fatima El Idrissi', 'Activity', 'Manual', '360 feedback'),
            ('Fatima El Idrissi', 'Activity', 'Manual', 'Review meeting'),
            ('Fatima El Idrissi', 'Activity', 'Manual', 'Final assessment'),
        ],
    },
    {
        'name': 'IT Support Ticket Resolution',
        'description': 'Workflow for receiving, diagnosing, and resolving IT support tickets raised by staff.',
        'status': 'Draft',
        'version': 'v1.0',
        'owner': 'Youssef Berrada',
        'validator': None,
        'classification': 'Internal',
        'institution': 'Public Service',
        'department': 'IT',
        'effective_date': None,
        'review_frequency_months': 12,
        'tasks': [
            ('Youssef Berrada', 'Activity', 'Manual', 'Receive ticket'),
            ('Youssef Berrada', 'Activity', 'Manual', 'Diagnose issue'),
            ('Youssef Berrada', 'Activity', 'Manual', 'Apply fix'),
            ('Youssef Berrada', 'Activity', 'Manual', 'Close and document'),
        ],
    },
    {
        'name': 'Procurement Request',
        'description': 'Process to submit, approve, and fulfil procurement requests from internal teams.',
        'status': 'Draft',
        'version': 'v1.0',
        'owner': 'Test Editor',
        'validator': None,
        'classification': 'Internal',
        'institution': 'Public Service',
        'department': 'Operations',
        'effective_date': None,
        'review_frequency_months': 12,
        'tasks': [
            ('Test Editor',  'Activity', 'Manual', 'Submit request'),
            ('Ahmed Bennani', 'Activity', 'Manual', 'Get budget approval'),
            ('Test Editor',  'Activity', 'Manual', 'Vendor selection'),
            ('Test Editor',  'Activity', 'Manual', 'Place order'),
            ('Test Editor',  'Activity', 'Manual', 'Receive goods'),
        ],
    },
    {
        'name': 'Citizen Service Request',
        'description': 'Public-facing process for handling citizen service requests from intake to delivery.',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Sara Mansouri',
        'validator': 'Ahmed Bennani',
        'classification': 'Public',
        'institution': 'Public Service',
        'department': 'Operations',
        'effective_date': '2025-06-15',
        'review_frequency_months': 12,
        'tasks': [
            ('Sara Mansouri', 'Activity', 'Manual', 'Receive request'),
            ('Sara Mansouri', 'Activity', 'Manual', 'Verify identity'),
            ('Ahmed Bennani', 'Activity', 'Manual', 'Check eligibility'),
            ('Sara Mansouri', 'Activity', 'Manual', 'Process request'),
            ('Sara Mansouri', 'Activity', 'Manual', 'Generate response'),
            ('Sara Mansouri', 'Activity', 'Manual', 'Deliver to citizen'),
            ('Sara Mansouri', 'Activity', 'Manual', 'Archive case'),
        ],
    },
    {
        'name': 'Old Record Archival',
        'description': 'Retired procedure for identifying and archiving aged organizational records.',
        'status': 'Retired',
        'version': 'v1.0',
        'owner': 'Karim Tazi',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'institution': 'Ministry of Justice',
        'department': 'Compliance',
        'effective_date': '2024-01-01',
        'retired_at': '2025-12-01',
        'review_frequency_months': 12,
        'tasks': [
            ('Karim Tazi', 'Activity', 'Manual', 'Identify old records'),
            ('Karim Tazi', 'Activity', 'Manual', 'Move to archive'),
            ('Karim Tazi', 'Activity', 'Manual', 'Update register'),
        ],
    },
]


# Knowledge asset specs. Each entry is a dict with metadata fields plus a
# `content` dict whose keys match the type-specific content table columns.
KNOWLEDGE_ASSETS = [
    # --- KA (Knowledge Articles) -----------------------------------------
    {
        'title': 'Tax Calculation Guide for Public Sector Employees',
        'asset_type': 'KA',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Karim Tazi',
        'validator': 'Fatima El Idrissi',
        'classification': 'Internal',
        'effective_date': '2025-03-01',
        'last_reviewed_at': '2026-01-10',
        'next_review_date': '2027-01-10',
        'review_frequency_months': 12,
        'tags': 'tax,salary,calculation',
        'process': 'Citizen Service Request',
        'content': {
            'problem': 'Employees frequently ask how their income tax is calculated, especially after salary changes or new tax regulations.',
            'symptoms': 'Confusion about tax brackets, deductions, and net pay calculations.',
            'environment': 'Applies to all permanent employees in the Moroccan public service.',
            'root_cause': 'Tax regulations are updated annually but communication to staff is inconsistent.',
            'resolution_steps': '1. Identify your salary bracket\n2. Apply standard deductions (CNSS, CIMR)\n3. Calculate gross taxable income\n4. Apply progressive tax rates\n5. Subtract from gross to get net pay',
            'verification': 'Compare your calculation with the official salary slip.',
        },
    },
    {
        'title': 'Common HR Questions and Answers',
        'asset_type': 'KA',
        'status': 'Under Review',
        'version': 'v0.9',
        'owner': 'Test Editor',
        'validator': 'Fatima El Idrissi',
        'classification': 'Internal',
        'review_frequency_months': 12,
        'tags': 'hr,questions',
    },
    {
        'title': 'IT Equipment Catalog',
        'asset_type': 'KA',
        'status': 'Draft',
        'version': 'v0.1',
        'owner': 'Youssef Berrada',
        'classification': 'Internal',
        'review_frequency_months': 12,
        'tags': 'it,equipment,catalog',
    },

    # --- ADR (Decision Records) ------------------------------------------
    {
        'title': 'Cloud Migration Decision',
        'asset_type': 'ADR',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Sara Mansouri',
        'validator': 'Fatima El Idrissi',
        'classification': 'Confidential',
        'effective_date': '2025-05-15',
        'last_reviewed_at': '2026-01-15',
        'next_review_date': '2027-01-15',
        'review_frequency_months': 12,
        'tags': 'cloud,migration,strategy',
        'content': {
            'context': 'Current on-premise infrastructure is reaching end-of-life and maintenance costs are increasing.',
            'decision': 'Migrate non-sensitive workloads to a private cloud hosted within Morocco by Q4 2026.',
            'rationale': 'Reduces hardware costs by 40%, improves reliability, complies with data sovereignty requirements (Law 09-08).',
            'options_considered': '1. Continue on-premise (rejected: high cost)\n2. International public cloud (rejected: data sovereignty)\n3. Local private cloud (selected)\n4. Hybrid model (deferred)',
            'consequences': 'Requires staff training, 6-month migration window, established vendor relationship.',
        },
    },
    {
        'title': 'Document Naming Convention Standard',
        'asset_type': 'ADR',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Nadia Alami',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'effective_date': '2025-07-01',
        'last_reviewed_at': '2025-12-20',
        'next_review_date': '2026-12-20',
        'review_frequency_months': 12,
        'tags': 'documents,naming,standards',
        'process': 'Document Approval Workflow',
    },
    {
        'title': 'Vendor Selection Criteria',
        'asset_type': 'ADR',
        'status': 'Draft',
        'version': 'v0.2',
        'owner': 'Test Editor',
        'classification': 'Internal',
        'review_frequency_months': 12,
        'tags': 'vendor,procurement,criteria',
    },

    # --- SOP (Standard Operating Procedures) -----------------------------
    {
        'title': 'Daily Backup Procedure',
        'asset_type': 'SOP',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Youssef Berrada',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'effective_date': '2025-04-10',
        'last_reviewed_at': '2026-01-05',
        'next_review_date': '2026-07-05',
        'review_frequency_months': 6,
        'tags': 'backup,it,operations',
        'content': {
            'purpose': 'Ensure all critical systems have a recoverable daily backup.',
            'scope': 'Applies to all production database servers and shared file stores managed by the IT department.',
            'responsibilities': 'IT Operations team performs the procedure; the Knowledge Coordinator validates completion logs weekly.',
            'procedure_steps': '1. Verify previous-day backup logs\n2. Trigger nightly backup job\n3. Monitor job until completion\n4. Confirm checksum on backup archive\n5. Replicate archive to off-site storage\n6. Record run in the backup register',
        },
    },
    {
        'title': 'Incident Response SOP',
        'asset_type': 'SOP',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Ahmed Bennani',
        'validator': 'Fatima El Idrissi',
        'classification': 'Confidential',
        'effective_date': '2025-08-01',
        'last_reviewed_at': '2026-02-01',
        'next_review_date': '2027-02-01',
        'review_frequency_months': 12,
        'tags': 'incident,security,response',
    },
    {
        'title': 'Quality Audit SOP',
        'asset_type': 'SOP',
        'status': 'Under Review',
        'version': 'v0.9',
        'owner': 'Nadia Alami',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'review_frequency_months': 12,
        'tags': 'quality,audit',
    },

    # --- FAQ -------------------------------------------------------------
    {
        'title': 'New Employee FAQ',
        'asset_type': 'FAQ',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Fatima El Idrissi',
        'validator': 'Fatima El Idrissi',
        'classification': 'Internal',
        'effective_date': '2025-09-15',
        'last_reviewed_at': '2026-01-20',
        'next_review_date': '2027-01-20',
        'review_frequency_months': 12,
        'tags': 'onboarding,faq',
        'process': 'Employee Onboarding Process',
        'content': {
            'question': 'What should I do on my first day?',
            'answer': 'Report to HR at 9:00 AM, bring required documents, attend the welcome session.',
            'category': 'Onboarding',
        },
    },
    {
        'title': 'Reimbursement FAQ',
        'asset_type': 'FAQ',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Karim Tazi',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'effective_date': '2025-10-10',
        'last_reviewed_at': '2026-02-10',
        'next_review_date': '2027-02-10',
        'review_frequency_months': 12,
        'tags': 'reimbursement,faq,finance',
        'process': 'Expense Reimbursement',
    },

    # --- CHECKLIST -------------------------------------------------------
    {
        'title': 'Onboarding Checklist',
        'asset_type': 'CHECKLIST',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Sara Mansouri',
        'validator': 'Fatima El Idrissi',
        'classification': 'Internal',
        'effective_date': '2025-09-15',
        'last_reviewed_at': '2026-01-20',
        'next_review_date': '2027-01-20',
        'review_frequency_months': 12,
        'tags': 'onboarding,checklist',
        'process': 'Employee Onboarding Process',
        'content': {
            'checklist_title': 'Onboarding Checklist',
            'checklist_items': json.dumps([
                'Verify employment contract signed',
                'Collect ID copy',
                'Set up email account',
                'Provide laptop',
                'Schedule welcome session',
            ]),
            'checklist_context': 'Use this checklist when receiving a new employee on their first day.',
        },
    },
    {
        'title': 'Audit Readiness Checklist',
        'asset_type': 'CHECKLIST',
        'status': 'Draft',
        'version': 'v0.1',
        'owner': 'Nadia Alami',
        'classification': 'Internal',
        'review_frequency_months': 12,
        'tags': 'audit,checklist',
    },

    # --- AAR (After-Action Reviews / Lessons Learned) --------------------
    {
        'title': 'Q3 System Outage Review',
        'asset_type': 'AAR',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Youssef Berrada',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'effective_date': '2025-09-30',
        'last_reviewed_at': '2025-10-05',
        # Intentionally overdue to exercise audit/review-due reports.
        'next_review_date': '2025-12-01',
        'review_frequency_months': 6,
        'tags': 'incident,outage,lessons-learned',
        'content': {
            'event_description': 'Production system outage on September 15, 2025, lasting 4 hours during business hours.',
            'what_was_planned': 'Routine database maintenance scheduled with 1-hour downtime window.',
            'what_happened': 'Database upgrade triggered cascading failures in dependent systems. Recovery took 4 hours.',
            'lessons_learned': 'Insufficient testing of dependencies. Recovery procedures were not documented for cascading failures.',
            'recommendations': '1. Test in staging environment first\n2. Document recovery procedures\n3. Communicate planned maintenance more broadly',
        },
    },
    {
        'title': 'Project Alpha Retrospective',
        'asset_type': 'AAR',
        'status': 'Published',
        'version': 'v1.0',
        'owner': 'Sara Mansouri',
        'validator': 'Ahmed Bennani',
        'classification': 'Internal',
        'effective_date': '2025-11-20',
        'last_reviewed_at': '2026-01-15',
        'next_review_date': '2026-07-15',
        'review_frequency_months': 6,
        'tags': 'project,retrospective,lessons-learned',
    },
]


def _count_actors() -> int:
    c = database.get_connection().cursor()
    return c.execute('SELECT COUNT(*) FROM actors').fetchone()[0]


def _count_processes() -> int:
    c = database.get_connection().cursor()
    return c.execute('SELECT COUNT(*) FROM processes').fetchone()[0]


def _count_assets() -> int:
    c = database.get_connection().cursor()
    return c.execute('SELECT COUNT(*) FROM knowledge_assets').fetchone()[0]


def _resolve_process_ids() -> dict:
    """Return a {name: id} map for all processes in the DB."""
    c = database.get_connection().cursor()
    rows = c.execute('SELECT id, name FROM processes').fetchall()
    return {name: pid for pid, name in rows}


def _reset_database() -> None:
    """Delete the current DB file and re-initialize the schema."""
    db_path = Path(database.get_db_path())

    if database._conn is not None:
        try:
            database._conn.close()
        except Exception:
            pass
    database._conn = None
    database._conn_path = None
    database._db_path = None
    database._db_source = None

    if db_path.exists():
        db_path.unlink()

    database.init_db()


def _seed_access_groups() -> dict:
    print('Creating access groups...', end=' ', flush=True)
    existing = {name: gid for gid, name in database.get_access_groups()}
    for name in ACCESS_GROUPS:
        if name not in existing:
            database.create_access_group(name)
    groups = {name: gid for gid, name in database.get_access_groups()}
    print('✓')
    return groups


def _seed_actors(groups: dict) -> dict:
    print('Creating actors...', end=' ', flush=True)
    existing_names = {row[1] for row in database.get_all_employees()}
    actor_ids = {}
    admin_actor_id = None
    for name, position, department, institution, role, _ in ACTORS:
        if name in existing_names:
            # Already present; look up id and continue.
            c = database.get_connection().cursor()
            row = c.execute('SELECT id FROM actors WHERE name=?', (name,)).fetchone()
            actor_ids[name] = row[0] if row else None
            continue
        actor_ids[name] = database.insert_employee(
            name, position, department, institution, role=role
        )

    # Resolve an admin actor id (Initial Admin or our created admin) for audit context.
    c = database.get_connection().cursor()
    row = c.execute("SELECT id FROM actors WHERE role='Admin' ORDER BY id LIMIT 1").fetchone()
    if row:
        admin_actor_id = row[0]

    for name, _, _, _, _, group_names in ACTORS:
        actor_id = actor_ids.get(name)
        if not actor_id:
            continue
        gids = [groups[g] for g in group_names if g in groups]
        if gids:
            database.set_actor_access_groups(actor_id, gids, changed_by_actor_id=admin_actor_id)
    print('✓')
    return actor_ids


def _resolve_actor_ids() -> dict:
    """Return a {name: id} map for all known actors in the DB."""
    c = database.get_connection().cursor()
    rows = c.execute('SELECT id, name FROM actors').fetchall()
    return {name: aid for aid, name in rows}


def _seed_processes(actor_ids: dict, groups: dict) -> int:
    print('Creating processes...')
    total_tasks = 0
    admin_id = None
    c = database.get_connection().cursor()
    row = c.execute("SELECT id FROM actors WHERE role='Admin' ORDER BY id LIMIT 1").fetchone()
    if row:
        admin_id = row[0]

    for spec in PROCESSES:
        owner_id = actor_ids.get(spec['owner']) if spec.get('owner') else None
        validator_id = actor_ids.get(spec['validator']) if spec.get('validator') else None
        access_group_id = None
        clf = spec.get('classification', 'Internal')
        if clf == 'Confidential':
            access_group_id = groups.get('Compliance Team')
        elif clf == 'Internal':
            access_group_id = groups.get('Internal Staff')
        elif clf == 'Public':
            access_group_id = groups.get('Public')

        pid = database.insert_process(
            spec['name'],
            spec['description'],
            actor_id=admin_id,
            status=spec.get('status', 'Draft'),
            version=spec.get('version', 'v1.0'),
            owner_actor_id=owner_id,
            validator_actor_id=validator_id,
            classification=clf,
            access_group_id=access_group_id,
            institution=spec.get('institution'),
            department=spec.get('department'),
            effective_date=spec.get('effective_date'),
            review_frequency_months=spec.get('review_frequency_months'),
            retired_at=spec.get('retired_at'),
        )

        # last_reviewed_at is not part of insert_process; set it directly when supplied.
        if spec.get('last_reviewed_at'):
            c.execute(
                'UPDATE processes SET last_reviewed_at=? WHERE id=?',
                (spec['last_reviewed_at'], pid),
            )
            database.get_connection().commit()

        task_count = 0
        for actor_name, category, subtype, label in spec['tasks']:
            aid = actor_ids.get(actor_name)
            if not aid:
                continue
            database.insert_task(
                pid, aid, category, subtype, label,
                classification=clf,
                access_group_id=access_group_id,
                actor_id=admin_id,
            )
            task_count += 1

        total_tasks += task_count
        print(f"  Created: {spec['name']} ({spec.get('status', 'Draft')}) with {task_count} tasks")

    return total_tasks


_TYPE_CONTENT_FNS = {
    'KA': database.update_ka_content,
    'ADR': database.update_adr_content,
    'SOP': database.update_sop_content,
    'FAQ': database.update_faq_content,
    'CHECKLIST': database.update_checklist_content,
    'AAR': database.update_aar_content,
}


def _seed_knowledge_assets(actor_ids: dict, groups: dict, process_ids: dict) -> int:
    print('Creating knowledge assets...')
    admin_id = None
    c = database.get_connection().cursor()
    row = c.execute("SELECT id FROM actors WHERE role='Admin' ORDER BY id LIMIT 1").fetchone()
    if row:
        admin_id = row[0]

    created = 0
    for spec in KNOWLEDGE_ASSETS:
        asset_type = spec['asset_type'].upper()
        clf = spec.get('classification', 'Internal')
        if clf == 'Confidential':
            access_group_id = groups.get('Compliance Team')
        elif clf == 'Public':
            access_group_id = groups.get('Public')
        else:
            access_group_id = groups.get('Internal Staff')

        owner_id = actor_ids.get(spec['owner']) if spec.get('owner') else None
        validator_id = actor_ids.get(spec['validator']) if spec.get('validator') else None
        process_id = process_ids.get(spec['process']) if spec.get('process') else None

        aid = database.insert_knowledge_asset(
            spec['title'],
            actor_id=admin_id,
            asset_type=asset_type,
            status=spec.get('status', 'Draft'),
            version=spec.get('version', 'v1.0'),
            process_id=process_id,
            owner_actor_id=owner_id,
            validator_actor_id=validator_id,
            effective_date=spec.get('effective_date'),
            review_frequency_months=spec.get('review_frequency_months'),
            next_review_date=spec.get('next_review_date'),
            last_reviewed_at=spec.get('last_reviewed_at'),
            classification=clf,
            access_group_id=access_group_id,
            tags=spec.get('tags'),
        )

        content = spec.get('content')
        if content:
            update_fn = _TYPE_CONTENT_FNS.get(asset_type)
            if update_fn is not None:
                update_fn(aid, content, actor_id=admin_id)

        print(f"  Created: {spec['title']} ({asset_type}, {spec.get('status', 'Draft')})")
        created += 1

    return created


def _run_part3() -> int:
    database.init_db()
    # PART 3 needs actors, access groups, and processes so newly created
    # assets have non-NULL owner/validator/access/process links. Bootstrap
    # any missing prerequisites — the seeders are idempotent and skip rows
    # that already exist.
    if _count_actors() < len(ACTORS):
        groups = _seed_access_groups()
        actor_ids = _seed_actors(groups)
    else:
        groups = {name: gid for gid, name in database.get_access_groups()}
        actor_ids = _resolve_actor_ids()
    if _count_processes() == 0:
        _seed_processes(actor_ids, groups)
    process_ids = _resolve_process_ids()
    created = _seed_knowledge_assets(actor_ids, groups, process_ids)
    print(
        f'PART 3 complete: {created} knowledge assets across 6 types '
        f'(KA: 3, ADR: 3, SOP: 3, FAQ: 2, Checklist: 2, AAR: 2)'
    )
    return created


def _resolve_asset_ids() -> dict:
    """Return a {title: id} map for all knowledge assets."""
    c = database.get_connection().cursor()
    rows = c.execute('SELECT id, title FROM knowledge_assets').fetchall()
    return {title: aid for aid, title in rows}


def _count_strategies() -> int:
    c = database.get_connection().cursor()
    return c.execute('SELECT COUNT(*) FROM km_strategies').fetchone()[0]


def _admin_actor_id() -> int | None:
    c = database.get_connection().cursor()
    row = c.execute("SELECT id FROM actors WHERE role='Admin' ORDER BY id LIMIT 1").fetchone()
    return row[0] if row else None


# ---------------------------------------------------------------------------
# PART 4 — Strategy / Audit / Governance / Sharing / Reports / Admin / Deploy
# ---------------------------------------------------------------------------

def _seed_strategy(actor_ids: dict, process_ids: dict) -> int:
    print('Creating strategy data...', end=' ', flush=True)
    admin_id = _admin_actor_id()
    sara = actor_ids.get('Sara Mansouri')
    fatima = actor_ids.get('Fatima El Idrissi')

    strategy_id = database.create_strategy(
        {
            'title': 'ProcessKMS 2026 Strategy',
            'status': 'Active',
            'version': 'v1.0',
            'owner_actor_id': sara,
            'reviewer_actor_id': fatima,
            'effective_date': '2026-01-15',
            'approved_at': '2026-01-15',
            'review_frequency': 'Quarterly',
            'next_review_date': '2026-07-15',
            'summary': 'Strengthen knowledge management practices across the organization to reduce knowledge loss, accelerate retrieval, and improve service quality.',
            'context_problem_statement': 'Recent audits revealed knowledge fragmentation across departments and high dependency on key individuals.',
            'scope_description': 'All operational departments and core administrative processes.',
        },
        actor_id=admin_id,
    )

    objectives = [
        ('Reduce average retrieval time to under 5 minutes', 'Average retrieval time', 5, '2026-12-31', 'High'),
        ('Achieve 90% asset freshness rate', '% reviewed on schedule', 90, None, 'High'),
        ('Onboard 100% of staff to KM platform', 'Active users', 100, None, 'Medium'),
        ('Capture top 20 critical processes', 'Processes documented', 20, None, 'High'),
    ]
    for title, metric, target, due, prio in objectives:
        database.add_strategy_objective(strategy_id, {
            'objective_title': title,
            'target_metric_name': metric,
            'target_value': target,
            'due_date': due,
            'priority': prio,
            'status': 'In Progress',
        }, actor_id=admin_id)

    domains = [
        ('HR Processes', 'High', process_ids.get('Employee Onboarding Process')),
        ('IT Operations', 'High', process_ids.get('IT Support Ticket Resolution')),
        ('Compliance Documentation', 'Medium', None),
    ]
    for name, prio, pid in domains:
        database.add_strategy_domain(strategy_id, {
            'domain_or_process_name': name,
            'priority': prio,
            'process_id': pid,
            'status': 'Planned',
        }, actor_id=admin_id)

    roadmap = [
        ('Phase 1', 'Establish governance committee', '2026-01-01', '2026-02-15'),
        ('Phase 1', 'Define repository taxonomy', '2026-02-01', '2026-03-15'),
        ('Phase 2', 'Capture HR critical processes', '2026-03-01', '2026-06-30'),
        ('Phase 2', 'Launch communities of practice', '2026-04-01', '2026-09-30'),
        ('Phase 3', 'Implement maturity assessment', '2026-09-01', '2026-12-31'),
    ]
    for phase, title, start, end in roadmap:
        database.add_strategy_roadmap_item(strategy_id, {
            'phase': phase,
            'title': title,
            'planned_start': start,
            'planned_end': end,
            'status': 'Planned',
        }, actor_id=admin_id)

    kpi_targets = [
        ('Average retrieval time', 5, 'Monthly'),
        ('Search success rate', 70, 'Monthly'),
        ('Asset freshness', 90, 'Quarterly'),
        ('Active contribution rate', 25, 'Monthly'),
    ]
    for metric, target, cadence in kpi_targets:
        database.add_strategy_kpi_target(strategy_id, {
            'metric_name': metric,
            'target_value': target,
            'cadence': cadence,
        }, actor_id=admin_id)

    database.add_strategy_review_log(
        strategy_id, fatima, 'Initial review',
        comments='Strategy approved by leadership.', resulting_status='Active',
    )
    database.add_strategy_review_log(
        strategy_id, fatima, 'Quarterly check',
        comments='On track. HR onboarding progressing well.',
    )

    print('✓')
    return strategy_id


def _seed_knowledge_audit(actor_ids: dict, process_ids: dict) -> None:
    print('Creating knowledge audit data...', end=' ', flush=True)
    admin_id = _admin_actor_id()

    map_entries = [
        (process_ids.get('Expense Reimbursement'), 'Tax law interpretation',
         actor_ids.get('Karim Tazi'), 'Critical', 'Tacit Only',
         'Heavy reliance on a single specialist.', 'High',
         'Karim is the sole expert on Moroccan tax interpretation.'),
        (process_ids.get('IT Support Ticket Resolution'), 'System architecture knowledge',
         actor_ids.get('Youssef Berrada'), 'Critical', 'Partially Documented',
         'Architecture diagrams partially captured; runbooks missing.', 'High',
         'Critical to incident response and DR planning.'),
        (process_ids.get('Employee Onboarding Process'), 'HR policies',
         actor_ids.get('Fatima El Idrissi'), 'Important', 'Documented',
         'No major gaps; revisions tracked.', 'Low',
         'Policies refreshed annually.'),
        (process_ids.get('Document Approval Workflow'), 'Document lifecycle conventions',
         actor_ids.get('Nadia Alami'), 'Important', 'Documented',
         '', 'Low', ''),
        (process_ids.get('Citizen Service Request'), 'Eligibility verification rules',
         actor_ids.get('Sara Mansouri'), 'Critical', 'Partially Documented',
         'Edge-case rules only known to senior staff.', 'High', ''),
        (process_ids.get('Annual Performance Review'), 'Calibration norms',
         actor_ids.get('Fatima El Idrissi'), 'Important', 'Tacit Only',
         'Calibration approach not written down.', 'Medium', ''),
        (process_ids.get('Procurement Request'), 'Vendor evaluation criteria',
         actor_ids.get('Test Editor'), 'Important', 'Partially Documented',
         'Selection rationale tacit; weights not formalized.', 'Medium', ''),
        (process_ids.get('Old Record Archival'), 'Retention rules',
         actor_ids.get('Karim Tazi'), 'Low', 'Documented',
         '', 'Low', 'Process retired but rules archived.'),
    ]
    for pid, domain, holder, crit, state, gap, prio, notes in map_entries:
        database.insert_km_knowledge_map_entry(
            process_id=pid,
            knowledge_domain=domain,
            knowledge_holder_actor_id=holder,
            criticality=crit,
            current_state=state,
            gap_description=gap,
            capture_priority=prio,
            notes=notes,
            created_by_actor_id=admin_id,
        )

    risks = [
        ('Tax Expertise', 'Loss of tax expertise if Karim leaves',
         'Knowledge Loss', 'Medium', 'High',
         'Cross-train two backup specialists; record interpretation notes in KA.',
         actor_ids.get('Fatima El Idrissi'), 'Open',
         process_ids.get('Expense Reimbursement')),
        ('SOPs', 'Outdated SOPs causing compliance gaps',
         'Compliance Gap', 'High', 'High',
         'Quarterly SOP refresh cycle; assign SOP owners.',
         actor_ids.get('Ahmed Bennani'), 'Open', None),
        ('Templates', 'Duplicated document templates across departments',
         'Duplication', 'Medium', 'Medium',
         'Centralize template library and deprecate duplicates.',
         actor_ids.get('Nadia Alami'), 'Mitigated', None),
        ('Search', 'Inconsistent naming makes search ineffective',
         'Inconsistency', 'High', 'Medium',
         'Adopt naming convention ADR; enforce on new assets.',
         actor_ids.get('Sara Mansouri'), 'Accepted', None),
        ('Access', 'Restricted access blocks legitimate users',
         'Access Failure', 'Low', 'Medium',
         'Reviewed access groups; granted standing requests.',
         actor_ids.get('Youssef Berrada'), 'Closed', None),
    ]
    for domain, desc, rtype, like, imp, mit, owner, status, lpid in risks:
        database.insert_km_risk_register_entry(
            knowledge_domain=domain,
            risk_description=desc,
            risk_type=rtype,
            likelihood=like,
            impact=imp,
            mitigation=mit,
            owner_actor_id=owner,
            status=status,
            linked_process_id=lpid,
            created_by_actor_id=admin_id,
        )

    questions = [
        ('km_q01', 'Does your organization have documented processes for knowledge capture?',
         3, 'Partially documented'),
        ('km_q02', 'Are lessons learned systematically recorded after projects or activities?',
         2, 'Ad-hoc capture only'),
        ('km_q03', 'Is critical knowledge mapped to key personnel and roles?',
         3, 'Map exists for IT'),
        ('km_q04', 'Are knowledge holders cross-trained to reduce single-point-of-failure risk?',
         2, 'Cross-training plan needed'),
        ('km_q05', 'Does your organization have a formal knowledge retention policy?',
         3, 'Draft policy in progress'),
        ('km_q06', 'Are knowledge assets regularly reviewed and kept up to date?',
         4, 'Quarterly review cadence'),
        ('km_q07', 'Is there a searchable, accessible repository of organizational knowledge?',
         4, 'KMS deployed'),
        ('km_q08', 'Are new employees provided structured access to organizational knowledge?',
         3, 'Onboarding checklist active'),
        ('km_q09', 'Does leadership actively promote and incentivize knowledge sharing?',
         3, 'Recognition program launched'),
        ('km_q10', 'Is there a systematic process to identify and address knowledge gaps?',
         2, 'Gap reviews quarterly only'),
    ]
    score_label = {
        1: 'Not implemented', 2: 'Ad-hoc/informal', 3: 'Partially implemented',
        4: 'Mostly implemented', 5: 'Fully implemented',
    }
    audit_date = '2026-04-01'
    for key, text, score, notes in questions:
        database.insert_km_questionnaire_response(
            respondent_actor_id=admin_id,
            question_key=key,
            question_text=text,
            response=score_label.get(score, str(score)),
            score=score,
            notes=notes,
            audit_date=audit_date,
        )

    # Seed at least 2 maturity assessment snapshots so Assessment History has
    # visible data on first launch.
    fatima_id = actor_ids.get('Fatima El Idrissi') or admin_id
    sara_id = actor_ids.get('Sara Mansouri') or admin_id

    baseline_responses = {
        'km_q01': {'score': 2, 'notes': 'Some teams document captures; org-wide policy missing.'},
        'km_q02': {'score': 1, 'notes': 'Lessons learned occasional, project-driven.'},
        'km_q03': {'score': 2, 'notes': 'Map exists for IT and Finance; HR pending.'},
        'km_q04': {'score': 1, 'notes': 'Cross-training planned but not started.'},
        'km_q05': {'score': 1, 'notes': 'Retention policy under draft.'},
        'km_q06': {'score': 2, 'notes': 'Reviews ad-hoc; cadence not enforced.'},
        'km_q07': {'score': 3, 'notes': 'KMS deployed; access widely available.'},
        'km_q08': {'score': 2, 'notes': 'Onboarding checklist piloted in 2 departments.'},
        'km_q09': {'score': 2, 'notes': 'Recognition program proposed.'},
        'km_q10': {'score': 1, 'notes': 'Gaps reviewed annually only.'},
    }
    current_responses = {
        'km_q01': {'score': 3, 'notes': 'Capture template adopted org-wide.'},
        'km_q02': {'score': 2, 'notes': 'AAR template used on major projects.'},
        'km_q03': {'score': 3, 'notes': 'Knowledge map covers IT, Finance, HR.'},
        'km_q04': {'score': 2, 'notes': 'Cross-training plan launched in Finance.'},
        'km_q05': {'score': 3, 'notes': 'Retention policy v1 published.'},
        'km_q06': {'score': 4, 'notes': 'Quarterly review cadence enforced.'},
        'km_q07': {'score': 4, 'notes': 'KMS with full-text search and feedback loops.'},
        'km_q08': {'score': 3, 'notes': 'Onboarding checklist active in all departments.'},
        'km_q09': {'score': 3, 'notes': 'Recognition program launched.'},
        'km_q10': {'score': 2, 'notes': 'Gap reviews every quarter.'},
    }

    database.insert_km_audit_assessment(
        assessor_actor_id=fatima_id,
        responses=baseline_responses,
        created_at='2025-04-15T09:00:00',
    )
    database.insert_km_audit_assessment(
        assessor_actor_id=sara_id,
        responses=current_responses,
        created_at='2026-04-01T09:00:00',
    )

    print('✓')


def _seed_governance(actor_ids: dict) -> None:
    print('Creating governance data...', end=' ', flush=True)
    admin_id = _admin_actor_id()

    decisions = [
        ('2026-01-15', 'Approve KM Strategy 2026',
         'Endorses the 2026 strategy and roadmap.',
         actor_ids.get('Fatima El Idrissi'), '2026-02-15', 'Closed'),
        ('2026-01-20', 'Define classification scheme',
         'Public/Internal/Confidential/Restricted with access groups.',
         actor_ids.get('Sara Mansouri'), '2026-02-28', 'Closed'),
        ('2026-02-15', 'Standardize asset templates',
         'Adopt unified KA/SOP/ADR templates.',
         actor_ids.get('Sara Mansouri'), '2026-05-30', 'In Progress'),
        ('2026-03-10', 'Review access control rules',
         'Audit and tighten group permissions.',
         actor_ids.get('Youssef Berrada'), '2026-06-30', 'Open'),
        ('2026-04-05', 'Quarterly KPI review process',
         'Define cadence and ownership for KPI reviews.',
         actor_ids.get('Ahmed Bennani'), None, 'Open'),
    ]
    for date_str, summary, rationale, owner, due, status in decisions:
        database.insert_governance_decision({
            'date': date_str,
            'decision_summary': summary,
            'rationale': rationale,
            'owner_actor_id': owner,
            'due_date': due,
            'status': status,
            'created_by_actor_id': admin_id,
        })

    meetings = [
        ('Weekly', '2026-04-21', None,
         [actor_ids.get('Sara Mansouri'), actor_ids.get('Youssef Berrada')],
         'Review queue: 3 items pending. Quick triage.', ''),
        ('Monthly', '2026-04-01', '2026-04-01',
         [actor_ids.get('Sara Mansouri'), actor_ids.get('Ahmed Bennani'),
          actor_ids.get('Fatima El Idrissi')],
         'KPI review for March. Search success at 65%, target 70%. Action: improve metadata.', ''),
        ('Quarterly', '2026-04-15', '2026-04-15',
         [actor_ids.get('Fatima El Idrissi'), actor_ids.get('Sara Mansouri'),
          actor_ids.get('Ahmed Bennani'), actor_ids.get('Nadia Alami'),
          actor_ids.get('Youssef Berrada')],
         'Q1 maturity assessment review. Moved from Level 1 to Level 2.', ''),
    ]
    for mtype, sched, actual, attendees, summary, decisions_taken in meetings:
        database.insert_governance_meeting({
            'meeting_type': mtype,
            'scheduled_date': sched,
            'actual_date': actual,
            'attendees': [a for a in attendees if a],
            'summary': summary,
            'decisions_taken': decisions_taken,
            'created_by_actor_id': admin_id,
        })

    print('✓')


def _seed_sharing_culture(actor_ids: dict) -> None:
    print('Creating sharing & culture data...', end=' ', flush=True)
    admin_id = _admin_actor_id()
    sara = actor_ids.get('Sara Mansouri')
    fatima = actor_ids.get('Fatima El Idrissi')
    karim = actor_ids.get('Karim Tazi')
    nadia = actor_ids.get('Nadia Alami')
    ahmed = actor_ids.get('Ahmed Bennani')
    youssef = actor_ids.get('Youssef Berrada')
    test_editor = actor_ids.get('Test Editor')

    onboarding = [
        ('Read the User Guide', 'Quick walkthrough of the KMS platform.', 'User Guide', '', 10),
        ('Complete the framework introduction', 'Foundational KM framework primer.',
         'Framework Intro', 'Editor,Reviewer,Admin', 20),
        ("Bookmark your team's processes", 'Save processes you reference often.',
         'My Bookmarks', '', 30),
        ('Submit your first feedback', 'Share an idea or improvement to seed the loop.',
         'Sharing & Culture', '', 40),
    ]
    onboarding_ids = []
    for title, desc, target, roles, order in onboarding:
        oid = database.create_onboarding_item({
            'title': title,
            'description': desc,
            'linked_target': target,
            'target_roles': roles,
            'is_active': 1,
            'display_order': order,
            'created_by_actor_id': admin_id,
        }, actor_id=admin_id)
        onboarding_ids.append(oid)

    if sara:
        database.mark_onboarding_complete(sara, onboarding_ids[0])
        database.mark_onboarding_complete(sara, onboarding_ids[2])
    if test_editor:
        database.mark_onboarding_complete(test_editor, onboarding_ids[0])
        database.mark_onboarding_complete(test_editor, onboarding_ids[1])

    routines = [
        ('Monthly knowledge capture session', 'Capture lessons learned across teams.',
         'All', '', '2026-01-01', None, sara),
        ('Weekly team Q&A', 'IT-team open Q&A.',
         'Department', 'IT', '2026-01-05', None, youssef),
        ('Quarterly After-Action Review', 'Cross-organization AAR cycle.',
         'All', '', '2026-01-15', None, fatima),
    ]
    for title, desc, scope, scope_val, start, due, owner in routines:
        database.create_contribution_routine({
            'title': title,
            'description': desc,
            'scope_type': scope,
            'scope_value': scope_val,
            'start_date': start,
            'due_date': due,
            'status': 'Active',
            'owner_actor_id': owner,
        }, actor_id=admin_id)

    proc_excellence_id = database.create_community_group({
        'title': 'Process Excellence Community',
        'domain_theme': 'Process improvement',
        'purpose': 'Share patterns, retros, and improvements across processes.',
        'facilitator_actor_id': sara,
        'is_active': 1,
    }, actor_id=admin_id)
    for member, role_label in [(sara, 'Facilitator'), (nadia, 'Member'), (ahmed, 'Member')]:
        if member:
            database.add_community_member(proc_excellence_id, member, role_label=role_label)
    database.add_community_highlight(proc_excellence_id, {
        'title': 'Process mapping workshop completed',
        'summary': '12 participants mapped 4 critical processes.',
        'highlight_date': '2026-03-12',
        'created_by_actor_id': sara,
    }, actor_id=admin_id)
    database.add_community_highlight(proc_excellence_id, {
        'title': 'New onboarding process published',
        'summary': 'Employee Onboarding Process v1.0 released.',
        'highlight_date': '2026-04-02',
        'created_by_actor_id': sara,
    }, actor_id=admin_id)

    it_network_id = database.create_community_group({
        'title': 'IT Knowledge Network',
        'domain_theme': 'IT operations',
        'purpose': 'Share runbooks, incident learnings, and tool tips.',
        'facilitator_actor_id': youssef,
        'is_active': 1,
    }, actor_id=admin_id)
    for member, role_label in [(youssef, 'Facilitator'), (test_editor, 'Member')]:
        if member:
            database.add_community_member(it_network_id, member, role_label=role_label)
    database.add_community_highlight(it_network_id, {
        'title': 'Backup procedure rolled out',
        'summary': 'Daily backup SOP adopted across production servers.',
        'highlight_date': '2026-02-18',
        'created_by_actor_id': youssef,
    }, actor_id=admin_id)
    database.add_community_highlight(it_network_id, {
        'title': 'Incident response simulation completed',
        'summary': 'Tabletop simulation surfaced 3 process gaps.',
        'highlight_date': '2026-03-22',
        'created_by_actor_id': youssef,
    }, actor_id=admin_id)

    feedback = [
        ('Tax Guide needs update for 2026 rates',
         'Bracket updates required for 2026.', 'Improvement', karim, None, 'New'),
        ('Onboarding checklist missing IT setup step',
         'Add laptop provisioning step.', 'Bug', sara, sara, 'In Review'),
        ("Search results don't include retired documents",
         'Some retired SOPs were missing.', 'Question', test_editor, youssef, 'Resolved'),
        ('Need procedure for handling CIMR retirement',
         'No process exists for CIMR retirement.', 'Request', karim, None, 'New'),
        ('Document naming convention works well',
         'Naming ADR has improved consistency.', 'Praise', nadia, None, 'Resolved'),
        ('Audit checklist could be more detailed',
         'Add finer-grained items.', 'Improvement', ahmed, sara, 'In Review'),
    ]
    feedback_ids = []
    for title, desc, cat, submitter, assignee, status in feedback:
        fid = database.create_feedback_entry({
            'title': title,
            'description': desc,
            'category': cat,
            'submitted_by_actor_id': submitter,
            'assigned_to_actor_id': assignee,
            'status': status,
        }, actor_id=submitter or admin_id)
        feedback_ids.append(fid)

    from datetime import datetime as _datetime, timedelta as _timedelta
    _now = _datetime.utcnow()
    feedback_items_specs = [
        {
            'submitter_actor_id': test_editor or karim or admin_id,
            'subject': 'Login button unresponsive on Safari',
            'description': (
                'When using Safari 17 on macOS, clicking the Login button does not trigger any action. '
                'No console errors are visible. Reproduces 100% of the time on the staging environment.'
            ),
            'type': 'Bug',
            'status': 'Open',
            'owner_actor_id': None,
            'resolution_text': None,
            'created_at': (_now - _timedelta(days=4)).isoformat(timespec='seconds'),
            'resolved_at': None,
        },
        {
            'submitter_actor_id': karim or admin_id,
            'subject': 'Add bulk export to CSV for knowledge assets',
            'description': (
                'It would help auditors to export filtered knowledge asset lists as CSV. '
                'Suggested columns: title, type, status, owner, last reviewed date.'
            ),
            'type': 'Suggestion',
            'status': 'In Progress',
            'owner_actor_id': sara or admin_id,
            'resolution_text': None,
            'created_at': (_now - _timedelta(days=12)).isoformat(timespec='seconds'),
            'resolved_at': None,
        },
        {
            'submitter_actor_id': nadia or admin_id,
            'subject': 'How do I publish a knowledge asset?',
            'description': (
                'I drafted a knowledge asset but cannot find the publish button. '
                'Is there an approval step required before publication?'
            ),
            'type': 'Question',
            'status': 'Resolved',
            'owner_actor_id': youssef or admin_id,
            'resolution_text': (
                'Knowledge assets must first be reviewed by a Reviewer before publishing. '
                'After review approval, the Publish button becomes available on the asset detail page.'
            ),
            'created_at': (_now - _timedelta(days=21)).isoformat(timespec='seconds'),
            'resolved_at': (_now - _timedelta(days=18)).isoformat(timespec='seconds'),
        },
    ]
    for spec in feedback_items_specs:
        database.create_feedback_item(spec, actor_id=spec['submitter_actor_id'] or admin_id)

    recognitions = [
        (sara, 'Outstanding process documentation work', '2026-03-15',
         'Led the rollout of three published processes.'),
        (youssef, 'Excellent incident response leadership', '2026-02-20',
         'Coordinated the Q3 outage AAR.'),
        (karim, 'Knowledge sharing champion Q1 2026', '2026-04-01',
         'Top contributor to FAQ and KA in Q1.'),
        (test_editor, 'Active contributor of knowledge articles', '2026-04-10',
         'Drafted multiple HR articles.'),
    ]
    for target, title, date_str, reason in recognitions:
        if not target:
            continue
        database.create_recognition_entry({
            'actor_id': target,
            'title': title,
            'reason': reason,
            'award_date': date_str,
            'created_by_actor_id': admin_id,
        }, actor_id=admin_id)

    action_specs = [
        (feedback_ids[0], 'Update Tax Guide with 2026 rates', karim, '2026-05-15', 'In Progress'),
        (feedback_ids[1], 'Add IT setup step to onboarding checklist', sara, '2026-04-30', 'Open'),
        (feedback_ids[3], 'Create CIMR retirement procedure', karim, '2026-06-30', 'Open'),
    ]
    for fid, title, owner, due, status in action_specs:
        promotion_id = database.create_feedback_promotion({
            'feedback_entry_id': fid,
            'promotion_type': 'ImprovementAction',
            'created_by_actor_id': admin_id,
            'rationale': f'Promote feedback to actionable improvement: {title}.',
        }, actor_id=admin_id)
        database.review_feedback_promotion(
            promotion_id,
            decision='approve',
            actor_id=admin_id,
            review_notes='Approved for execution.',
            execution_payload={
                'title': title,
                'owner_actor_id': owner,
                'due_date': due,
                'status': status,
            },
        )

    print('✓')


def _seed_reports(actor_ids: dict) -> None:
    print('Creating reports data...', end=' ', flush=True)
    admin_id = _admin_actor_id()

    series = [
        ('Search success rate', '%', 70, [60, 63, 65, 68]),
        ('Asset freshness', '%', 90, [75, 78, 82, 85]),
        ('Active users', 'count', 100, [35, 42, 50, 58]),
    ]
    periods = ['2026-01', '2026-02', '2026-03', '2026-04']
    for metric, unit, target, values in series:
        for period, value in zip(periods, values):
            database.insert_kpi_actual({
                'period': period,
                'metric_name': metric,
                'actual_value': value,
                'target_value': target,
                'unit': unit,
                'recorded_by_actor_id': admin_id,
            })

    reviews = [
        {
            'period': '2026-03',
            'scope_covered': 'All departments',
            'top_kpi_results': 'Search success 65%',
            'issues_observed': 'Metadata gaps in IT department',
            'reviewed_by_actor_id': admin_id,
        },
        {
            'period': '2026-02',
            'scope_covered': 'HR and IT',
            'top_kpi_results': 'Asset freshness improving',
            'issues_observed': 'Need more contribution from Operations',
            'reviewed_by_actor_id': admin_id,
        },
    ]
    for r in reviews:
        database.insert_monthly_review(r)

    print('✓')


def _seed_admin(actor_ids: dict, asset_ids: dict) -> None:
    print('Creating admin data...', end=' ', flush=True)
    admin_id = _admin_actor_id()
    fatima = actor_ids.get('Fatima El Idrissi')
    karim = actor_ids.get('Karim Tazi')
    sara = actor_ids.get('Sara Mansouri')
    youssef = actor_ids.get('Youssef Berrada')
    test_editor = actor_ids.get('Test Editor')

    disposals = [
        (None, 'Old Backup Procedure v0.5', 'v0.5',
         'Replaced by new SOP', '2025-11-15', fatima, ''),
        (None, 'Outdated Vendor Contact List', 'v1.0',
         'Information no longer accurate', '2025-10-20', fatima, ''),
        (None, 'Legacy Approval Form', 'v1.0',
         'Process retired', '2025-09-30', fatima, ''),
    ]
    for asset_id, title, version, reason, dispose_date, approver, notes in disposals:
        database.insert_disposal_record(
            asset_id=asset_id,
            asset_title=title,
            version=version,
            reason=reason,
            disposal_date=dispose_date,
            approver_actor_id=approver,
            evidence_notes=notes,
            actor_id=admin_id,
        )

    cloud_id = asset_ids.get('Cloud Migration Decision')
    ir_id = asset_ids.get('Incident Response SOP')
    access_entries = [
        (sara, 'knowledge_asset', cloud_id, 'Confidential', 'view', '2026-04-12T09:14:00'),
        (youssef, 'knowledge_asset', ir_id, 'Confidential', 'view', '2026-04-15T11:22:00'),
        (admin_id, 'knowledge_asset', cloud_id, 'Confidential', 'edit', '2026-04-18T15:08:00'),
        (test_editor, 'knowledge_asset', ir_id, 'Confidential', 'download', '2026-04-22T08:45:00'),
        (fatima, 'knowledge_asset', cloud_id, 'Confidential', 'view', '2026-04-25T13:30:00'),
    ]
    c = database.get_connection().cursor()
    for actor, atype, aid, clf, action, ts in access_entries:
        c.execute(
            'INSERT INTO km_access_log(actor_id, asset_type, asset_id, classification, access_action, ts) VALUES(?,?,?,?,?,?)',
            (actor, atype, aid, clf, action, ts),
        )
    database.get_connection().commit()

    legal_entries = [
        {
            'asset_id': asset_ids.get('Tax Calculation Guide for Public Sector Employees'),
            'asset_title': 'Tax Calculation Guide',
            'version': 'v1.0',
            'decision': 'Full Disclosure',
            'legal_basis': 'Public information under Law 31-13',
            'redaction_applied': False,
            'owner_actor_id': karim,
            'notes': '',
            'decided_by_actor_id': fatima,
        },
        {
            'asset_id': asset_ids.get('Vendor Selection Criteria'),
            'asset_title': 'Vendor Selection Criteria',
            'version': 'v0.2',
            'decision': 'Partial Disclosure',
            'legal_basis': 'Commercial confidentiality',
            'redaction_applied': True,
            'owner_actor_id': test_editor,
            'notes': 'Redact vendor pricing tables.',
            'decided_by_actor_id': fatima,
        },
    ]
    for entry in legal_entries:
        database.insert_legal_handling_entry(entry)

    print('✓')


def _seed_deployment(actor_ids: dict) -> None:
    print('Creating deployment data...', end=' ', flush=True)
    admin_id = _admin_actor_id()

    phase0 = database.list_deployment_checklist(phase_filter='Phase 0 - Preparation')
    for item in phase0:
        database.update_deployment_check(
            check_id=item['id'],
            is_completed=True,
            actor_id=admin_id,
            evidence_reference='2026-01 readiness pack',
            notes='Completed in Phase 0 readiness sprint.',
        )

    phase1 = database.list_deployment_checklist(phase_filter='Phase 1 - Pilot')
    for item in phase1[:4]:
        database.update_deployment_check(
            check_id=item['id'],
            is_completed=True,
            actor_id=admin_id,
            evidence_reference='2026-02/03 pilot rollout',
            notes='Completed during pilot rollout.',
        )

    database.insert_maturity_assessment({
        'assessment_date': '2026-01-15',
        'current_level': 1,
        'level_label': 'Level 1 - Controlled basics',
        'evidence_summary': 'Repository rules in place, basic taxonomy defined',
        'risks_identified': 'Limited adoption beyond pilot teams',
        'next_focus': 'Expand to HR and IT and capture first KPI cycle.',
        'assessed_by_actor_id': admin_id,
    })
    database.insert_maturity_assessment({
        'assessment_date': '2026-04-01',
        'current_level': 2,
        'level_label': 'Level 2 - Operational',
        'evidence_summary': 'Active KPI reviews, monthly cycles operational',
        'risks_identified': 'Need to scale across all departments',
        'next_focus': 'Drive Phase 2 expansion and communities of practice.',
        'assessed_by_actor_id': admin_id,
    })

    print('✓')


def _print_final_summary() -> None:
    print()
    print('Seed complete!')
    print('  - 10 actors, 4 access groups')
    print('  - 8 processes (3 Published, 2 Draft, 1 Under Review, 1 Retired) with 39 tasks')
    print('  - 15 knowledge assets across 6 types')
    print('  - 1 active KM strategy with 4 objectives, 3 domains, 5 roadmap items, 4 KPI targets')
    print('  - 8 knowledge map entries, 5 risks, 1 questionnaire response')
    print('  - 5 governance decisions, 3 meetings')
    print('  - 4 onboarding items, 3 routines, 2 communities, 6 feedback, 4 recognition, 3 actions')
    print('  - 12 KPI readings, 2 monthly reviews')
    print('  - 3 disposal records, 5 access logs, 2 legal handling')
    print('  - Phase 0 complete + Phase 1 partial, 2 maturity assessments')
    print()
    print("  Login as 'Initial Admin' to test as Admin, 'Test Editor' for Editor, etc.")


def _run_part4() -> None:
    database.init_db()
    actor_ids = _resolve_actor_ids()
    process_ids = _resolve_process_ids()
    asset_ids = _resolve_asset_ids()
    _seed_strategy(actor_ids, process_ids)
    _seed_knowledge_audit(actor_ids, process_ids)
    _seed_governance(actor_ids)
    _seed_sharing_culture(actor_ids)
    _seed_reports(actor_ids)
    _seed_admin(actor_ids, asset_ids)
    _seed_deployment(actor_ids)
    print('PART 4 complete.')


def _run_part1(force: bool, reset: bool) -> tuple[dict, dict] | None:
    if reset:
        _reset_database()
    else:
        database.init_db()

    if not force and not reset:
        if _count_actors() > 5:
            print('Database already has data. Use --force to seed anyway.')
            return None

    groups = _seed_access_groups()
    actor_ids = _seed_actors(groups)
    return actor_ids, groups


def _run_part2() -> int:
    database.init_db()
    groups = {name: gid for gid, name in database.get_access_groups()}
    actor_ids = _resolve_actor_ids()
    total_tasks = _seed_processes(actor_ids, groups)
    print(f'PART 2 complete: {len(PROCESSES)} processes with {total_tasks} total tasks')
    return total_tasks


def main() -> int:
    parser = argparse.ArgumentParser(
        description='Seed the database with realistic demo data.'
    )
    parser.add_argument('--force', action='store_true',
                        help='Seed even if the database already has data.')
    parser.add_argument('--reset', action='store_true',
                        help='Wipe the database before seeding.')
    parser.add_argument('--part2', action='store_true',
                        help='Run only PART 2 (processes and tasks).')
    parser.add_argument('--part3', action='store_true',
                        help='Run only PART 3 (knowledge assets).')
    parser.add_argument('--part4', action='store_true',
                        help='Run only PART 4 (strategy, audit, governance, '
                             'sharing, reports, admin, deployment).')
    parser.add_argument('--all', action='store_true',
                        help='Run all parts (PART 1 through PART 4).')
    args = parser.parse_args()

    if args.part4 and not args.all:
        _run_part4()
        _print_final_summary()
        return 0

    if args.part3 and not args.all:
        _run_part3()
        return 0

    if args.part2 and not args.all:
        _run_part2()
        return 0

    result = _run_part1(force=args.force, reset=args.reset)
    if result is None:
        return 0

    # Auto-run PART 2 when --all/--reset, or when actors are seeded but no
    # processes exist yet.
    should_run_part2 = (
        args.all
        or args.reset
        or (_count_actors() >= 10 and _count_processes() == 0)
    )
    if should_run_part2:
        _run_part2()
    else:
        print('PART 1 complete. Run with --part2/--part3/--part4 for the remaining parts.')
        return 0

    # Auto-run PART 3 when --all/--reset, or when processes are seeded but no
    # knowledge assets exist yet.
    should_run_part3 = (
        args.all
        or args.reset
        or (_count_processes() > 0 and _count_assets() == 0)
    )
    if should_run_part3:
        _run_part3()

    # Auto-run PART 4 when --all/--reset, or when assets are seeded but no
    # strategy exists yet.
    should_run_part4 = (
        args.all
        or args.reset
        or (_count_assets() > 0 and _count_strategies() == 0)
    )
    if should_run_part4:
        _run_part4()
        _print_final_summary()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
