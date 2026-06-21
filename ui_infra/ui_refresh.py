from ui_infra.ui_safe import safe_get_current_tab_name


def _refresh_dispatch(app):
    refresh_sharing = getattr(app, 'refresh_sharing_page', None)
    model_refresh = lambda: app._refresh_model_tab(app._current_model_tab_name())
    insights_refresh = lambda: app._refresh_insights_tab(app._current_insights_tab_name())
    governance_refresh = lambda: app._refresh_governance_tab(app._current_governance_tab_name())
    admin_refresh = lambda: app._refresh_admin_tab(app._current_admin_tab_name())
    visualize_refresh = lambda: app._refresh_visualize_tab(app._current_visualize_tab_name())
    return {
        # Legacy names (kept for backwards-compatibility with callers that still
        # use the old sidebar labels).
        'Home': app.refresh_home,
        'Framework': app.refresh_framework_page,
        'User Guide': app.refresh_user_guide,
        'Knowledge Audit': app.refresh_knowledge_audit,
        'My Work': app.refresh_my_work,
        'Model': model_refresh,
        'Visualize': visualize_refresh,
        'Insights': insights_refresh,
        'Strategy': app.refresh_strategy_page,
        'Sharing & Culture': refresh_sharing if refresh_sharing else (lambda: None),
        'Governance': governance_refresh,
        'Admin': admin_refresh,
        # New canonical names introduced by the sidebar restructure (116981c).
        # current_page_name is set to these names after show_page resolves aliases,
        # so without these entries the role-switch refresh is silently skipped.
        'Dashboard': app.refresh_home,
        'Framework Health': app.refresh_framework_page,
        'My Tasks': app.refresh_my_work,
        'Reports': insights_refresh,
        'Review & Approve': governance_refresh,
        'Administration': admin_refresh,
        # PAGE_TAB_ROUTES nav labels resolve to Model under the hood; surface
        # them here so refresh dispatch and role-change refresh both reach the
        # Model tab refresher when the user is on a routed nav button.
        'Processes': model_refresh,
        'Knowledge Assets': model_refresh,
        'Capture Wizard': model_refresh,
    }


def _resolve_canonical(app, page_name):
    routes = getattr(app, 'PAGE_TAB_ROUTES', {}) or {}
    if page_name in routes:
        return routes[page_name][0]
    return page_name


def schedule_page_refresh(app, page_name, delay_ms=10):
    dispatch = _refresh_dispatch(app)
    action = dispatch.get(page_name)
    if action is None:
        # Resolve PAGE_TAB_ROUTES nav labels (Processes/Knowledge Assets/Capture
        # Wizard) to their canonical page (Model) so refresh fires on routed nav
        # buttons.
        canonical = _resolve_canonical(app, page_name)
        if canonical != page_name:
            action = dispatch.get(canonical)
    if action:
        app._schedule_page_job(page_name, delay_ms, action)


def refresh_current_page_after_role_change(app):
    current_page = getattr(app, 'current_page_name', None)
    role = app._current_user_role()

    if current_page and not app.can_role_access_page(role, current_page):
        return

    if current_page == 'Search':
        return
    _TAB_PAGES = {
        'Model': ('model_notebook', 'model_tab_ids', app._refresh_model_tab),
        'Visualize': ('visualize_notebook', 'visualize_tab_ids', app._refresh_visualize_tab),
        # Old names
        'Insights': ('insights_notebook', 'insights_tab_ids', app._refresh_insights_tab),
        'Governance': ('governance_notebook', 'governance_tab_ids', app._refresh_governance_tab),
        'Admin': ('admin_notebook', 'admin_tab_ids', app._refresh_admin_tab),
        # New canonical names (sidebar restructure 116981c)
        'Reports': ('insights_notebook', 'insights_tab_ids', app._refresh_insights_tab),
        'Review & Approve': ('governance_notebook', 'governance_tab_ids', app._refresh_governance_tab),
        'Administration': ('admin_notebook', 'admin_tab_ids', app._refresh_admin_tab),
    }
    # Resolve nav-label routes (Processes/Knowledge Assets/Capture Wizard) to
    # the canonical page they render so the role-change refresh hits the right
    # notebook.
    canonical_page = _resolve_canonical(app, current_page)
    lookup_page = current_page if current_page in _TAB_PAGES else canonical_page
    if lookup_page in _TAB_PAGES:
        notebook_attr, ids_attr, refresher = _TAB_PAGES[lookup_page]
        # Model in single-tab mode forgets all notebook tabs, so the active
        # tab can only be discovered via model_single_tab_mode.
        tab = None
        if lookup_page == 'Model':
            tab = getattr(app, 'model_single_tab_mode', None)
        if not tab:
            tab = safe_get_current_tab_name(getattr(app, notebook_attr, None), getattr(app, ids_attr, {}))
        if tab:
            refresher(tab)
        return
    dispatch = _refresh_dispatch(app)
    action = dispatch.get(current_page) or dispatch.get(canonical_page)
    if action:
        action()
