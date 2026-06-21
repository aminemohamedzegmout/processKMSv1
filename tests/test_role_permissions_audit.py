"""End-to-end role permission audit covering the bugs called out in
"Issue 1/2/3" (sidebar filtering, Editor draft creation, role transitions).

The test reproduces the sidebar-build logic used by ``ProcessKMSApp._rebuild_sidebar_for_role``
so behavior is asserted from the same nav-items list and policy data the live
UI consumes — no Tk required.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from database import ROLES
from policy.governance_policy import (
    can_actor_approve_publish,
    can_actor_create_new_version,
    can_actor_delete,
    can_actor_edit_entity,
    can_actor_mark_reviewed,
    can_actor_request_changes,
    can_actor_retire,
    can_actor_submit_for_review,
    can_actor_view_entity,
    normalize_actor,
    normalize_entity,
)
from policy.navigation_policy import can_view_page, can_view_tab, get_allowed_pages


# Mirror ui.py: the static nav_items list, the page-builder names, and the
# PAGE_TAB_ROUTES override map. If ui.py changes, these constants must be kept
# in sync; the assertions below are the regression net.
NAV_ITEMS = (
    ("__section__", "WORK"),
    ("My Tasks",),
    ("Search",),
    ("__section__", "CREATE"),
    ("Processes",),
    ("Knowledge Assets",),
    ("Capture Wizard",),
    ("Process Wizard",),
    ("__section__", "MONITOR"),
    ("Dashboard",),
    ("Framework Health",),
    ("Reports",),
    ("Visualizations",),
    ("__section__", "GOVERN"),
    ("Review & Approve",),
    ("Strategy",),
    ("Sharing & Culture",),
    ("Knowledge Audit",),
    ("__section__", "ADMIN"),
    ("Administration",),
    ("Deployment",),
    ("User Guide",),
)

PAGE_BUILDERS = {
    "My Tasks", "Search", "Dashboard", "Framework Health", "Reports",
    "Review & Approve", "Strategy", "Sharing & Culture", "Knowledge Audit",
    "Administration", "Deployment", "User Guide", "Model", "Visualizations",
}
PAGE_TAB_ROUTES = {"Processes", "Knowledge Assets", "Capture Wizard", "Process Wizard"}


def _allowed_pages_for_role(role):
    return [
        name for name in get_allowed_pages(role)
        if name in PAGE_BUILDERS or name in PAGE_TAB_ROUTES
    ]


def _build_sidebar(role):
    """Return [(section_header, [items])] mirroring ``_rebuild_sidebar_for_role``."""
    allowed = set(_allowed_pages_for_role(role))
    sections, current = [], None
    for entry in NAV_ITEMS:
        if entry[0] == "__section__":
            current = (entry[1], [])
            sections.append(current)
        else:
            current[1].append(entry[0])
    visible = []
    for header, items in sections:
        kept = [n for n in items if n in allowed]
        if kept:
            visible.append((header, kept))
    return visible


# ---------------------------------------------------------------------------
# Issue 1 — sidebar filtering & section-header hiding
# ---------------------------------------------------------------------------

def test_viewer_sidebar_hides_authoring_and_governance_admin_items():
    sidebar = _build_sidebar(ROLES['VIEWER'])
    flat = {item for _, items in sidebar for item in items}
    # Forbidden items must not appear at all (no greyed-out leakage).
    for forbidden in ('Capture Wizard', 'Process Wizard', 'Review & Approve',
                      'Knowledge Audit', 'Administration', 'Deployment'):
        assert forbidden not in flat, f"Viewer must not see '{forbidden}'"


def test_viewer_sidebar_keeps_consumption_items():
    flat = {item for _, items in _build_sidebar(ROLES['VIEWER']) for item in items}
    for needed in ('My Tasks', 'Search', 'Processes', 'Knowledge Assets',
                   'Dashboard', 'Framework Health', 'Reports', 'Visualizations',
                   'Strategy', 'Sharing & Culture', 'User Guide'):
        assert needed in flat, f"Viewer must see '{needed}'"


def test_editor_sidebar_keeps_authoring_items():
    flat = {item for _, items in _build_sidebar(ROLES['EDITOR']) for item in items}
    for needed in ('Processes', 'Knowledge Assets', 'Capture Wizard', 'Process Wizard',
                   'Knowledge Audit'):
        assert needed in flat, f"Editor must see '{needed}'"
    assert 'Review & Approve' not in flat
    assert 'Administration' not in flat


def test_reviewer_sidebar_includes_review_and_approve_but_not_authoring_wizards():
    flat = {item for _, items in _build_sidebar(ROLES['REVIEWER']) for item in items}
    assert 'Review & Approve' in flat
    assert 'Capture Wizard' not in flat
    assert 'Process Wizard' not in flat


def test_admin_sidebar_includes_every_section_and_authoring_page():
    sidebar = _build_sidebar(ROLES['ADMIN'])
    headers = [h for h, _ in sidebar]
    for section in ('WORK', 'CREATE', 'MONITOR', 'GOVERN', 'ADMIN'):
        assert section in headers, f"Admin must see section '{section}'"
    flat = {item for _, items in sidebar for item in items}
    for needed in ('Capture Wizard', 'Process Wizard', 'Review & Approve',
                   'Administration'):
        assert needed in flat


def test_section_header_is_hidden_when_all_items_in_it_are_forbidden():
    """Construct a synthetic role whose allow-list strips every CREATE item;
    the CREATE header must disappear."""
    nav = (
        ("__section__", "CREATE"),
        ("Processes",),
        ("Knowledge Assets",),
        ("__section__", "WORK"),
        ("My Tasks",),
    )
    allowed = {"My Tasks"}  # nothing from CREATE
    sections, current = [], None
    for entry in nav:
        if entry[0] == "__section__":
            current = (entry[1], [])
            sections.append(current)
        else:
            current[1].append(entry[0])
    visible_headers = [h for h, items in sections if any(i in allowed for i in items)]
    assert 'CREATE' not in visible_headers
    assert 'WORK' in visible_headers


def test_every_role_only_sees_pages_their_policy_allows():
    """Defensive cross-check: nothing in the per-role sidebar may fail
    can_view_page for that role."""
    for role in ROLES.values():
        for header, items in _build_sidebar(role):
            for item in items:
                assert can_view_page(role, item), (
                    f"{role} sidebar contains '{item}' under '{header}' "
                    f"but policy says it isn't viewable"
                )


# ---------------------------------------------------------------------------
# Issue 2 — Editor must be able to create/edit/submit drafts
# ---------------------------------------------------------------------------

EDITOR_ID = 42

def _editor():
    return normalize_actor(EDITOR_ID, ROLES['EDITOR'], [])


def _draft_process(owner_id=None):
    return normalize_entity('Process', {
        'status': 'Draft', 'classification': 'Internal',
        'owner_actor_id': owner_id,
    })


def _draft_ka(owner_id=None):
    return normalize_entity('KA', {
        'status': 'Draft', 'classification': 'Internal',
        'owner_actor_id': owner_id,
    })


def test_editor_can_create_brand_new_process_draft():
    process = _draft_process(owner_id=None)  # no owner yet — fresh draft
    visible, _ = can_actor_view_entity(_editor(), process)
    editable, _ = can_actor_edit_entity(_editor(), process)
    submittable, _ = can_actor_submit_for_review(_editor(), process)
    assert visible and editable and submittable


def test_editor_can_edit_their_own_process_draft():
    process = _draft_process(owner_id=EDITOR_ID)
    editable, _ = can_actor_edit_entity(_editor(), process)
    assert editable


def test_editor_cannot_edit_someone_elses_process_draft():
    process = _draft_process(owner_id=EDITOR_ID + 1)
    editable, reason = can_actor_edit_entity(_editor(), process)
    assert not editable
    assert 'owner' in reason.lower()


def test_editor_can_create_brand_new_knowledge_asset_draft():
    asset = _draft_ka(owner_id=None)
    visible, _ = can_actor_view_entity(_editor(), asset)
    editable, _ = can_actor_edit_entity(_editor(), asset)
    submittable, _ = can_actor_submit_for_review(_editor(), asset)
    assert visible and editable and submittable


def test_editor_has_access_to_all_authoring_pages():
    for page in ('Processes', 'Knowledge Assets', 'Capture Wizard',
                 'Process Wizard', 'Model', 'My Tasks'):
        assert can_view_page(ROLES['EDITOR'], page)


def test_editor_has_capture_wizard_and_process_wizard_tabs_under_model():
    for tab in ('Process Form', 'Knowledge Assets', 'Capture Wizard',
                'Process Wizard'):
        assert can_view_tab(ROLES['EDITOR'], 'Model', tab)


# ---------------------------------------------------------------------------
# Issue 3 — full role transition audit
# ---------------------------------------------------------------------------

def test_viewer_cannot_edit_submit_or_approve_anything():
    viewer = normalize_actor(7, ROLES['VIEWER'], [])
    process = _draft_process()
    asset = _draft_ka()
    for action in (can_actor_edit_entity, can_actor_submit_for_review,
                   can_actor_delete):
        ok, _ = action(viewer, process)
        assert not ok
        ok, _ = action(viewer, asset)
        assert not ok


def test_viewer_can_view_internal_published_content():
    viewer = normalize_actor(7, ROLES['VIEWER'], [])
    published = normalize_entity('Process', {
        'status': 'Published', 'classification': 'Internal',
    })
    ok, _ = can_actor_view_entity(viewer, published)
    assert ok


def test_reviewer_can_approve_and_request_changes_when_assigned():
    reviewer = normalize_actor(11, ROLES['REVIEWER'], [])
    item = normalize_entity('Process', {
        'status': 'Under Review', 'classification': 'Internal',
        'owner_actor_id': 5, 'validator_actor_id': 11,
        'effective_date': '2025-01-01',
    })
    approve, _ = can_actor_approve_publish(reviewer, item)
    rc, _ = can_actor_request_changes(reviewer, item)
    assert approve and rc


def test_reviewer_cannot_approve_if_not_assigned():
    reviewer = normalize_actor(11, ROLES['REVIEWER'], [])
    item = normalize_entity('Process', {
        'status': 'Under Review', 'classification': 'Internal',
        'owner_actor_id': 5, 'validator_actor_id': 99,  # someone else
        'effective_date': '2025-01-01',
    })
    approve, _ = can_actor_approve_publish(reviewer, item)
    assert not approve


def test_reviewer_can_mark_reviewed_for_assigned_published_item():
    reviewer = normalize_actor(11, ROLES['REVIEWER'], [])
    pub = normalize_entity('Process', {
        'status': 'Published', 'classification': 'Internal',
        'validator_actor_id': 11, 'periodic_reviewer_actor_id': 11,
        'next_review_date': '2025-12-01',
    })
    ok, _ = can_actor_mark_reviewed(reviewer, pub)
    assert ok


def test_admin_has_every_capability_path():
    admin = normalize_actor(1, ROLES['ADMIN'], [])
    draft = _draft_process()
    under_review = normalize_entity('Process', {
        'status': 'Under Review', 'classification': 'Internal',
        'effective_date': '2025-01-01', 'validator_actor_id': 1,
        'owner_actor_id': 5,
    })
    published = normalize_entity('Process', {
        'status': 'Published', 'classification': 'Internal',
    })
    for ok_fn, entity in (
        (can_actor_edit_entity, draft),
        (can_actor_submit_for_review, draft),
        (can_actor_approve_publish, under_review),
        (can_actor_request_changes, under_review),
        (can_actor_create_new_version, published),
        (can_actor_retire, published),
        (can_actor_delete, draft),
    ):
        ok, reason = ok_fn(admin, entity)
        assert ok, f"Admin should be able to perform {ok_fn.__name__}: {reason}"


def test_admin_can_access_every_navigated_page():
    for page in ('Processes', 'Knowledge Assets', 'Capture Wizard',
                 'Process Wizard', 'Review & Approve', 'Administration',
                 'Knowledge Audit', 'Strategy', 'Sharing & Culture',
                 'Deployment', 'User Guide'):
        assert can_view_page(ROLES['ADMIN'], page)


def test_role_transition_viewer_to_editor_unlocks_authoring():
    viewer_pages = set(_allowed_pages_for_role(ROLES['VIEWER']))
    editor_pages = set(_allowed_pages_for_role(ROLES['EDITOR']))
    newly_unlocked = editor_pages - viewer_pages
    for page in ('Capture Wizard', 'Process Wizard', 'Knowledge Audit',
                 'Deployment'):
        assert page in newly_unlocked


def test_role_transition_editor_to_reviewer_unlocks_review_and_approve():
    editor_pages = set(_allowed_pages_for_role(ROLES['EDITOR']))
    reviewer_pages = set(_allowed_pages_for_role(ROLES['REVIEWER']))
    assert 'Review & Approve' in reviewer_pages
    assert 'Review & Approve' not in editor_pages


def test_role_transition_reviewer_to_admin_unlocks_administration():
    reviewer_pages = set(_allowed_pages_for_role(ROLES['REVIEWER']))
    admin_pages = set(_allowed_pages_for_role(ROLES['ADMIN']))
    assert 'Administration' in admin_pages
    assert 'Administration' not in reviewer_pages
