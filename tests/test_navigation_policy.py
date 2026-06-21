import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from database import ROLES
from policy.navigation_policy import can_role_access_page, can_view_page, can_view_tab, get_allowed_pages, get_allowed_tabs


def test_viewer_cannot_view_admin_or_governance_pages():
    assert not can_view_page(ROLES['VIEWER'], 'Admin')
    assert not can_view_page(ROLES['VIEWER'], 'Governance')
    assert not can_view_page(ROLES['VIEWER'], 'Knowledge Audit')


def test_every_role_can_view_user_guide_page():
    for role in ROLES.values():
        assert can_view_page(role, 'User Guide')
        assert can_view_page(role, 'Strategy')
        assert can_view_page(role, 'Sharing & Culture')


def test_editor_and_reviewer_can_view_knowledge_audit_page():
    assert can_view_page(ROLES['EDITOR'], 'Knowledge Audit')
    assert can_view_page(ROLES['REVIEWER'], 'Knowledge Audit')


def test_editor_can_view_model_authoring_tabs():
    tabs = get_allowed_tabs(ROLES['EDITOR'], 'Model')
    assert 'Capture Wizard' in tabs
    assert 'Process Wizard' in tabs


def test_reviewer_cannot_view_model_authoring_tabs():
    assert can_view_page(ROLES['REVIEWER'], 'Model')
    assert not can_view_tab(ROLES['REVIEWER'], 'Model', 'Capture Wizard')
    assert not can_view_tab(ROLES['REVIEWER'], 'Model', 'Process Wizard')


def test_admin_can_view_every_page_defined_in_policy():
    pages = get_allowed_pages(ROLES['ADMIN'])
    for page in ('Home', 'Framework', 'User Guide', 'Knowledge Audit', 'My Work', 'Model', 'Visualize', 'Insights', 'Strategy', 'Sharing & Culture', 'Search', 'Governance', 'Admin'):
        assert page in pages


def test_can_role_access_page_matches_existing_page_policy_helper():
    assert can_role_access_page(ROLES['VIEWER'], 'Home')
    assert not can_role_access_page(ROLES['VIEWER'], 'Admin')
    assert can_role_access_page(ROLES['ADMIN'], 'Admin')


# --- Tests for new navigation page names introduced by sidebar restructure ---

def test_viewer_can_access_renamed_pages():
    """Dashboard / Framework Health / Reports / My Tasks are Viewer-accessible."""
    for page in ('Dashboard', 'Framework Health', 'Reports', 'My Tasks'):
        assert can_view_page(ROLES['VIEWER'], page), f"Viewer should access '{page}'"


def test_viewer_cannot_access_privileged_renamed_pages():
    """Administration and Review & Approve must stay hidden from Viewers."""
    assert not can_view_page(ROLES['VIEWER'], 'Administration')
    assert not can_view_page(ROLES['VIEWER'], 'Review & Approve')


def test_viewer_can_access_model_split_pages():
    """Processes and Knowledge Assets sidebar entries are Viewer-accessible."""
    assert can_view_page(ROLES['VIEWER'], 'Processes')
    assert can_view_page(ROLES['VIEWER'], 'Knowledge Assets')


def test_viewer_cannot_access_capture_wizard_page():
    """Capture Wizard is authoring-only — Viewers must be blocked."""
    assert not can_view_page(ROLES['VIEWER'], 'Capture Wizard')


def test_reviewer_can_access_review_and_approve():
    """'Review & Approve' is the renamed Governance page; Reviewers must reach it."""
    assert can_view_page(ROLES['REVIEWER'], 'Review & Approve')


def test_editor_can_access_capture_wizard_page():
    """Editors need the Capture Wizard sidebar shortcut."""
    assert can_view_page(ROLES['EDITOR'], 'Capture Wizard')


def test_admin_can_access_administration_page():
    """'Administration' is the renamed Admin page; Admin role must reach it."""
    assert can_view_page(ROLES['ADMIN'], 'Administration')


def test_viewer_can_access_canonical_model_page_for_processes_routing():
    """Regression: the Processes / Knowledge Assets sidebar entries route through
    the canonical 'Model' page. Viewer must have 'Model' in their allowed pages
    so the Process Form / Knowledge Assets tabs render — otherwise the page
    builds an empty notebook and the user lands on a blank Content Workshop
    panel with no list and no detail panel."""
    assert can_view_page(ROLES['VIEWER'], 'Model'), (
        "Viewer must access canonical 'Model' page so Processes/Knowledge "
        "Assets sidebar routing renders content"
    )
    tabs = get_allowed_tabs(ROLES['VIEWER'], 'Model')
    assert 'Process Form' in tabs, "Viewer must see Process Form tab via Model"
    assert 'Knowledge Assets' in tabs, "Viewer must see Knowledge Assets tab via Model"
    # Authoring-only tabs stay hidden for Viewers.
    assert 'Capture Wizard' not in tabs
    assert 'Process Wizard' not in tabs


def test_new_reports_page_tab_access_matches_insights_policy():
    """'Reports' page enforces the same tab restrictions as the old 'Insights' page."""
    # Viewers may only see Reports and KPI Dashboard tabs
    assert can_view_tab(ROLES['VIEWER'], 'Reports', 'Reports')
    assert can_view_tab(ROLES['VIEWER'], 'Reports', 'KPI Dashboard')
    assert not can_view_tab(ROLES['VIEWER'], 'Reports', 'Monthly Review')
    assert not can_view_tab(ROLES['VIEWER'], 'Reports', 'Analysis')
    assert not can_view_tab(ROLES['VIEWER'], 'Reports', 'Review Log')
    assert not can_view_tab(ROLES['VIEWER'], 'Reports', 'Evidence Pack')
    # Editors and Reviewers may see all tabs
    for role_key in ('EDITOR', 'REVIEWER'):
        for tab in ('Reports', 'Monthly Review', 'Analysis', 'KPI Dashboard', 'Review Log', 'Evidence Pack'):
            assert can_view_tab(ROLES[role_key], 'Reports', tab), \
                f"{role_key} should access 'Reports' tab '{tab}'"
