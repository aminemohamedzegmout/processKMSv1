from database import ROLES, normalize_role


_PAGE_TABS = {
    # Old canonical names (kept as aliases for backwards compatibility)
    'Home': (),
    'Framework': (),
    'User Guide': (),
    'Knowledge Audit': ('Audit Inputs', 'Knowledge Map', 'Risk Register', 'Audit Questionnaire'),
    'My Work': (),
    'Strategy': (),
    'Sharing & Culture': (),
    'Model': ('Process Form', 'Knowledge Assets', 'Capture Wizard', 'Process Wizard'),
    'Visualize': ('Process Flow', 'Interactions', 'Institution', 'Departments', 'System Map', 'Process Read', 'Knowledge Asset Read'),
    'Visualizations': ('Process Flow', 'Interactions', 'Institution', 'Departments', 'System Map', 'Process Read', 'Knowledge Asset Read'),
    'Insights': ('Reports', 'Monthly Review', 'Analysis', 'KPI Dashboard', 'Review Log', 'Evidence Pack'),
    'Search': (),
    'Governance': ('Validation Queue', 'Review Calendar', 'Decisions', 'Meetings', 'RACI Matrix'),
    'Admin': ('Audit Log', 'Settings', 'Disposal Register', 'Security', 'Employees'),
    'Deployment': (),
    # New top-level grouped names (sidebar uses these)
    'My Tasks': (),
    'Processes': (),
    'Knowledge Assets': (),
    'Capture Wizard': (),
    'Process Wizard': (),
    'Dashboard': (),
    'Framework Health': (),
    'Reports': ('Reports', 'Monthly Review', 'Analysis', 'KPI Dashboard', 'Review Log', 'Evidence Pack'),
    'Review & Approve': ('Validation Queue', 'Review Calendar', 'Decisions', 'Meetings', 'RACI Matrix'),
    'Administration': ('Audit Log', 'Settings', 'Disposal Register', 'Security', 'Employees'),
}


_VIEWER_PAGES = (
    'Home', 'Framework', 'User Guide', 'Search', 'My Work',
    'Model', 'Visualize', 'Visualizations', 'Insights', 'Strategy', 'Sharing & Culture',
    'Processes', 'Knowledge Assets',
    'Dashboard', 'Framework Health', 'Reports', 'My Tasks',
)
_EDITOR_PAGES = (
    'Home', 'Framework', 'User Guide', 'Knowledge Audit', 'My Work',
    'Model', 'Visualize', 'Visualizations', 'Insights', 'Search', 'Strategy',
    'Sharing & Culture', 'Deployment',
    'My Tasks', 'Processes', 'Knowledge Assets', 'Capture Wizard', 'Process Wizard',
    'Dashboard', 'Framework Health', 'Reports',
)
_REVIEWER_PAGES = (
    'Home', 'Framework', 'User Guide', 'Knowledge Audit', 'My Work',
    'Governance', 'Visualize', 'Visualizations', 'Insights', 'Search', 'Model',
    'Strategy', 'Sharing & Culture', 'Deployment',
    'My Tasks', 'Processes', 'Knowledge Assets',
    'Dashboard', 'Framework Health', 'Reports', 'Review & Approve',
)
_ADMIN_PAGES = tuple(_PAGE_TABS.keys())


_NAV_POLICY = {
    ROLES['VIEWER']: {
        'pages': _VIEWER_PAGES,
        'tabs': {
            'Model': ('Process Form', 'Knowledge Assets'),
            'Visualize': _PAGE_TABS['Visualize'],
            'Visualizations': _PAGE_TABS['Visualizations'],
            'Insights': ('Reports', 'KPI Dashboard'),
            'Reports': ('Reports', 'KPI Dashboard'),
        },
    },
    ROLES['EDITOR']: {
        'pages': _EDITOR_PAGES,
        'tabs': {
            'Knowledge Audit': _PAGE_TABS['Knowledge Audit'],
            'Model': ('Process Form', 'Knowledge Assets', 'Capture Wizard', 'Process Wizard'),
            'Visualize': _PAGE_TABS['Visualize'],
            'Visualizations': _PAGE_TABS['Visualizations'],
            'Insights': _PAGE_TABS['Insights'],
            'Reports': _PAGE_TABS['Reports'],
        },
    },
    ROLES['REVIEWER']: {
        'pages': _REVIEWER_PAGES,
        'tabs': {
            'Knowledge Audit': _PAGE_TABS['Knowledge Audit'],
            'Model': ('Process Form', 'Knowledge Assets'),
            'Visualize': _PAGE_TABS['Visualize'],
            'Visualizations': _PAGE_TABS['Visualizations'],
            'Insights': _PAGE_TABS['Insights'],
            'Reports': _PAGE_TABS['Reports'],
            'Governance': ('Validation Queue', 'Review Calendar', 'Decisions', 'Meetings', 'RACI Matrix'),
            'Review & Approve': ('Validation Queue', 'Review Calendar', 'Decisions', 'Meetings', 'RACI Matrix'),
        },
    },
    ROLES['ADMIN']: {
        'pages': _ADMIN_PAGES,
        'tabs': {
            page: tabs for page, tabs in _PAGE_TABS.items() if tabs
        },
    },
}


def _role_policy(role):
    normalized = normalize_role(role)
    return _NAV_POLICY.get(normalized, _NAV_POLICY[ROLES['VIEWER']])


def can_role_access_page(role, page_name):
    return page_name in _role_policy(role).get('pages', ())


def can_view_page(role, page_name):
    return can_role_access_page(role, page_name)


def can_view_tab(role, page_name, tab_name):
    if not can_role_access_page(role, page_name):
        return False
    page_tabs = _PAGE_TABS.get(page_name, ())
    if not page_tabs:
        return True
    allowed_tabs = _role_policy(role).get('tabs', {}).get(page_name, page_tabs)
    return tab_name in allowed_tabs


def get_allowed_pages(role):
    return list(_role_policy(role).get('pages', ()))


def get_allowed_tabs(role, page_name):
    if not can_role_access_page(role, page_name):
        return []
    page_tabs = _PAGE_TABS.get(page_name, ())
    if not page_tabs:
        return []
    allowed_tabs = _role_policy(role).get('tabs', {}).get(page_name, page_tabs)
    return [tab for tab in page_tabs if tab in allowed_tabs]
