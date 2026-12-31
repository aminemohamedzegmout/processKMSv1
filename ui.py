import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
import tkinter.font as tkfont
import csv
import json
import os
import sqlite3
import time
import calendar
import logging
import threading
import traceback
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, date, timedelta
import importlib
import importlib.util
import ttkbootstrap as tb

# Version 1 of ttkbootstrap enabled bootstyle on tkinter.ttk implicitly.
# Version 2 keeps that compatibility layer opt-in.
if hasattr(tb, 'enable_global_api'):
    tb.enable_global_api()
from ui_infra import sign_in
from ui_infra.theme_apply import apply_ui_config
from ui_infra.config import (
    UIConfigStore,
    clamp_ui_config,
    clamp_window_geometry,
    settings_path,
    MIN_WINDOW_HEIGHT,
    MIN_WINDOW_WIDTH,
    parse_geometry_string,
)
from ui_infra.localization import Localizer, DEFAULT_LANGUAGE, SUPPORTED_LANGUAGES
from ui_infra.preview import preview_palette_for_ui
from ui_shared.tokens import (
    SPACING,
    SECTION_GAP,
    CARD_GAP,
    MIN_WINDOW_SIZE,
    make_section,
    make_card,
)
from database import (
    ROLES,
    cleanup_abandoned_untitled_drafts,
    get_db_path,
    get_department_interactions_for,
    get_global_interactions,
    get_interactions_by_institution,
    get_tasks_by_employee,
    get_tasks_by_institution,
    get_tasks_by_institution_details,
    init_db,
    normalize_role,
    normalize_status,
)
from data.queue_repo import (
    build_admin_work_queues,
    build_editor_work_queues,
    build_reviewer_work_queues,
    build_viewer_work_queues,
    get_my_work_rows,
)
from data.repositories.activity_repo import log_audit
from data.repositories.governance_repo import (
    add_review_comment,
    clear_pending_feedback,
    get_governance_asset_rows,
    get_governance_process_rows,
    get_review_comments,
)
from data.repositories.task_repo import (
    create_access_group,
    delete_employee,
    get_access_groups,
    get_actor_access_group_ids,
    get_all_employees,
    insert_employee,
    set_actor_access_groups,
    update_employee,
)
from services.admin_service import get_actors_for_filter, load_audit_log_rows as query_audit_logs
from services.asset_service import (
    clone_adr_asset_version,
    delete_knowledge_asset,
    get_ka_feedback_summary,
    get_knowledge_asset,
    get_knowledge_assets_by_ids,
    get_knowledge_assets_catalog,
    insert_ka_feedback,
    insert_knowledge_asset,
    mark_knowledge_asset_reviewed,
    search_knowledge_assets,
    update_adr_content,
    update_ka_content,
    update_knowledge_asset,
    update_knowledge_asset_status,
)
from services.evidence_service import (
    build_item_evidence_payload as build_item_evidence,
    export_governance_snapshot_file as export_governance_compliance_snapshot,
    export_item_evidence_file as export_item_evidence,
    export_queue_evidence_file as export_queue_evidence,
    load_item_timeline as get_item_timeline,
)
from services.governance_service import (
    build_compliance_snapshot as build_governance_compliance_snapshot,
    build_review_calendar as build_review_calendar_rows,
)
from services.process_service import (
    clone_process_with_tasks,
    compute_next_review_date,
    delete_process_cascade,
    get_all_departments,
    get_all_institutions,
    get_all_processes,
    get_connection,
    get_departments_by_institution,
    get_interactions_by_process,
    get_process,
    get_process_by_id,
    get_process_catalog,
    get_process_name,
    get_tasks_by_process,
    insert_process,
    insert_task,
    mark_process_reviewed,
    rewrite_process_tasks,
    update_process,
    update_process_name,
    update_process_status,
)
from services.search_service import insert_retrieval_metric, insert_search_feedback, search_processes
from rendering.graph import generate_graph, generate_bpmn, generate_institution_bpmn
from analytics.metrics import (
    count_processes, count_actors, count_tasks, count_institutions,
    count_departments, get_task_counts_per_actor, generate_heatmap_image
)
from analytics.kpi import get_monthly_review_snapshot
from rendering.widgets import (
    Tooltip,
    Image,
    ImageCanvasViewer,
    bind_mousewheel,
    async_render,
)
from ui_infra.jobs import BackgroundJobManager
from ui_infra.cache import AppCache
from ui_shared.shared_ui import (
    build_action_bar as build_shared_action_bar,
    build_kms_button_styles,
    set_button_enabled as set_shared_button_enabled,
    guarded_command as shared_guarded_command,
    set_tooltip as set_shared_tooltip,
    apply_actionbar_theme as apply_shared_actionbar_theme,
    compute_missing_prereqs,
    update_badge_and_guidance,
    set_indicator as set_prereq_indicator,
    render_prereq_summary,
)
from policy.rbac import CLASSIFICATIONS
from devtools.perf import timed
from governance import (
    get_current_user, can_view_process, can_edit_process, can_submit_for_review,
    can_approve_publish, can_create_new_version, can_delete_process, can_edit_tasks, can_save_process,
    explain_submit_for_review, explain_approve_publish, explain_create_new_version,
    explain_delete_process, explain_save_process, explain_edit_tasks,
    filter_processes_for_view, filter_tasks_for_view, log_access_denied,
    can_view_asset, can_edit_asset, can_submit_asset_for_review,
    can_publish_asset, can_create_new_asset_version, can_actor_mark_reviewed,
    can_request_changes_entity,
)
from services.workflows.process_wizard import (
    process_wizard_quality_report,
    process_wizard_auto_number,
)
from ui_shared.forms.process_fields import (
    get_process_field_options,
    bind_institution_department,
    build_process_governance_fields,
)
from policy.navigation_policy import (
    can_role_access_page,
    can_view_page,
    can_view_tab,
    get_allowed_pages,
    get_allowed_tabs,
)
from ui_components.task_editor_dialog import open_task_editor
from ui_infra.ui_safe import (
    widget_exists,
    safe_notebook_tabs,
    safe_notebook_select,
    safe_get_current_tab_name,
    safe_configure,
    safe_get,
    safe_set_var,
)
from ui_infra.ui_refresh import refresh_current_page_after_role_change, schedule_page_refresh
from ui_components.design_system import (
    create_help_button,
    style_treeview_for_theme,
    style_entries_for_theme,
)
from ui_components.scrollable_frame import ScrollableFrame
from pages.home_page import HomePage
from pages.framework_page import FrameworkPageMixin
from pages.knowledge_audit_page import KnowledgeAuditPageMixin
from pages.visualize_page import VisualizePageMixin
from pages.insights_page import InsightsPageMixin
from pages.search_page import SearchPageMixin
from pages.admin_page import AdminPageMixin
from pages.my_work_page import MyWorkPageMixin
from pages.governance_page import GovernancePageMixin
from pages.user_guide_page import UserGuidePageMixin
from pages.strategy_page import StrategyPageMixin
from pages.sharing_page import SharingPageMixin
from pages.deployment_page import DeploymentPageMixin
from pages.model import (
    ModelPageMixin,
    EmployeesSectionMixin,
    ProcessFormSectionMixin,
    KnowledgeAssetsSectionMixin,
    CaptureWizardSectionMixin,
    ProcessWizardSectionMixin,
)

PRIMARY = '#10a37f'
PRIMARY_DARK = '#0d8f6f'
DARK = {
    'bg': '#0f1115',
    'fg': '#e6e8eb',
    'panel': '#1a1f26',
    'panel2': '#151b23',
    'border': '#2a3038',
    'accent': PRIMARY,
    'muted': '#9aa4b2',
    'entry_bg': '#151b23',
    'entry_fg': '#e6e8eb',
}
LIGHT = {
    'bg': '#eef2f7',
    'fg': '#0f172a',
    'panel': '#f8fafc',
    'panel2': '#e2e8f0',
    'border': '#cbd5e1',
    'accent': PRIMARY,
    'muted': '#475569',
    'entry_bg': '#ffffff',
    'entry_fg': '#0f172a',
}


LIGHT_THEMES = ['flatly', 'cosmo', 'minty', 'lumen', 'sandstone', 'yeti', 'pulse', 'litera', 'journal', 'morph', 'simplex', 'cerulean']
DARK_THEMES = ['darkly', 'superhero', 'cyborg', 'solar', 'vapor']


class ThemeManager:
    def __init__(self, app):
        self.app = app
        self.style = tb.Style()

    def apply(self, theme_name, density='normal', font_size='normal'):
        if theme_name in self.style.theme_names():
            self.style.theme_use(theme_name)
        build_kms_button_styles(self.style)
        base_size = {'small': 9, 'normal': 10, 'large': 12}.get(font_size, 10)
        default_font = tkfont.nametofont('TkDefaultFont')
        default_font.configure(size=base_size)
        text_font = tkfont.nametofont('TkTextFont')
        text_font.configure(size=base_size)
        heading_font = tkfont.nametofont('TkHeadingFont')
        heading_font.configure(size=base_size + 1)
        rowheight = 24 if density == 'compact' else 30
        btn_padding = (8, 4) if density == 'compact' else (10, 6)
        self.style.configure('Treeview', rowheight=rowheight)
        self.style.configure('TButton', padding=btn_padding)
        self.style.configure('Sidebar.TButton', padding=(10, 4) if density == 'compact' else (12, 6))
        # ttkbootstrap themes ship a Notebook with ~10px of internal padding
        # that opens a visible gap between the page header and the tab strip.
        self.style.configure('TNotebook', padding=0, tabmargins=[0, 0, 0, 0])
CANVAS_BG = DARK['bg']
CANVAS_BG_LIGHT = '#ffffff'
ROW_EVEN_LIGHT = '#f8fafc'
ROW_ODD_LIGHT = '#eef4fb'
ROW_EVEN_DARK = '#1a1f26'
ROW_ODD_DARK = '#151b23'
PADX, PADY = 12, 8


class StartupProfiler:
    def __init__(self, log_dir: Path):
        self._started_at = time.perf_counter()
        self._last_step = self._started_at
        log_dir.mkdir(parents=True, exist_ok=True)
        self.log_path = log_dir / 'startup.log'
        self.logger = logging.getLogger('processkms.startup')
        self.logger.setLevel(logging.INFO)
        self.logger.handlers = []
        handler = logging.FileHandler(self.log_path, encoding='utf-8')
        handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
        self.logger.addHandler(handler)
        self.logger.propagate = False

    def log_step(self, message):
        now = time.perf_counter()
        total = now - self._started_at
        delta = now - self._last_step
        self._last_step = now
        self.logger.info('%s | +%.3fs | total=%.3fs', message, delta, total)

    def log_exception(self, message):
        self.logger.error('%s\n%s', message, traceback.format_exc())

    def log_timing(self, step_name, duration):
        self.logger.info('timing:%s=%.3fs', step_name, duration)


class ProcessKMSApp(ModelPageMixin, EmployeesSectionMixin, ProcessFormSectionMixin, KnowledgeAssetsSectionMixin, CaptureWizardSectionMixin, ProcessWizardSectionMixin, FrameworkPageMixin, KnowledgeAuditPageMixin, VisualizePageMixin, InsightsPageMixin, SearchPageMixin, AdminPageMixin, MyWorkPageMixin, GovernancePageMixin, UserGuidePageMixin, StrategyPageMixin, SharingPageMixin, DeploymentPageMixin, tb.Window):
    def tr(self, key, default=None, **kwargs):
        return self.localizer.tr(key, default=default, **kwargs)

    def tr_status(self, code):
        return self.localizer.tr_status(code)

    def tr_role(self, code):
        return self.localizer.tr_role(code)

    def language_options(self):
        return {lang: self.tr(f'language.{lang}', default=lang) for lang in SUPPORTED_LANGUAGES}

    def _set_current_role_label(self, actor_name, role):
        role_value = self.tr_role(role or 'Viewer')
        safe_configure(
            self.current_role_lbl,
            text=self.tr('topbar.role_only_fmt', default='Role: {role}', role=role_value),
        )

    def set_language(self, language_code):
        self.localizer.set_language(language_code)
        self.password_btn.configure(text=self.tr('auth.password'))
        self.logout_btn.configure(text=self.tr('auth.logout'))
        self.settings['language'] = self.localizer.language
        self._save_settings()
        self.title(self.tr('app.title'))
        current_page = getattr(self, 'current_page_name', None) or 'Home'
        # Re-translate the topbar "Acting as:" label, which is built once at
        # startup and otherwise stays in the original language across switches.
        if hasattr(self, 'topbar_acting_as_lbl') and widget_exists(self.topbar_acting_as_lbl):
            try:
                self.topbar_acting_as_lbl.configure(text=self.tr('topbar.acting_as'))
            except tk.TclError:
                pass
        # StringVars created at startup keep their original-language value
        # until something else writes them. Refresh defaults so the form
        # shows French/English consistently after a language switch.
        if getattr(self, 'status_badge_var', None) is not None:
            self.status_badge_var.set(self.tr('ui.status_badge.draft_editable', default='DRAFT — editable'))
        if getattr(self, 'state_guidance_var', None) is not None:
            self.state_guidance_var.set(self.tr('ui.state_guidance.next_add_tasks', default='Next: add tasks, then Submit for Review.'))
        self._rebuild_sidebar_for_role()
        for page in list(self.pages.values()):
            try:
                page.destroy()
            except Exception:
                pass
        self.pages = {}
        if hasattr(self, 'admin_notebook') and hasattr(self, 'admin_tab_ids') and widget_exists(self.admin_notebook):
            existing_tabs = set(safe_notebook_tabs(self.admin_notebook))
            for tab_name, tab_id in self.admin_tab_ids.items():
                if tab_id not in existing_tabs:
                    continue
                localized_tab = self.tr(f"admin.tab.{tab_name.lower().replace(' ', '_')}", default=tab_name)
                self.admin_notebook.tab(tab_id, text=localized_tab)
        if hasattr(self, '_refresh_settings_language_controls'):
            self._refresh_settings_language_controls()
        self._set_current_role_label(
            self.current_user_var.get().split(':', 1)[1].strip() if self.current_user_var.get() else '—',
            self._current_user_role(),
        )
        target = current_page if (current_page in self.page_builders or current_page in self.PAGE_TAB_ROUTES) else 'Dashboard'
        self.show_page(target)

    def __init__(self):
        self.settings_path = settings_path()
        self.config_store = UIConfigStore(self.settings_path)
        self.app_data_dir = self.settings_path.parent
        self.startup_profiler = StartupProfiler(self.app_data_dir)
        self.startup_timings = {}
        self.last_startup_step = 'boot'
        self.last_startup_error = ''

        self.settings = self._load_settings()
        self.ui_config = clamp_ui_config(self.settings.get('ui', {}))
        self.localizer = Localizer(language=self.settings.get('language', DEFAULT_LANGUAGE))

        initial_theme = self.ui_config.get('theme', 'flatly')
        self.log_step('STEP start: create root')
        super().__init__(themename=initial_theme)
        self.log_step('STEP end: create root')
        self.dark_mode = self.ui_config.get('mode', 'light') == 'dark'
        self.ui_density = self.ui_config.get('density', 'normal')
        self.ui_font_size = self.ui_config.get('font_size', 'normal')
        self._applying_theme = False
        self._untitled_autocleared = {}
        self.current_user_actor_id = None
        self.selected_process_id = None
        initial_mode = self.ui_config.get('mode', 'light')
        self.log_step('STEP start: init style/theme')
        self.apply_theme(initial_theme, mode=initial_mode)
        self.log_step('STEP end: init style/theme')
        self.title(self.localizer.tr('app.title'))
        self._min_window_width = max(MIN_WINDOW_WIDTH, MIN_WINDOW_SIZE[0], self.ui_config.get('sidebar_width', 240) + 860)
        self._min_window_height = max(MIN_WINDOW_HEIGHT, MIN_WINDOW_SIZE[1])
        self.minsize(self._min_window_width, self._min_window_height)
        self._apply_startup_geometry()
        self.protocol('WM_DELETE_WINDOW', self._on_close)

        # Task subtypes lookup
        self.subtypes = {
            'Event':['Start','Intermediate','End'],
            'Task':['User Task','Service Task','Script Task'],
            'Gateway':['Exclusive','Parallel','Inclusive']
        }

        self.current_id = None
        self.is_draft_session = False
        self.ka_is_draft_session = False
        self.ka_draft_content = {}
        self._ka_ignore_select_event = False
        self._ka_select_user_intent = False
        self.draft_process_fields = {}
        self.draft_tasks = []
        self.pages = {}
        self.sidebar_visible = True
        self._loaded_tasks = []
        self._task_row_to_index = {}
        self.process_statuses = ['Draft', 'Under Review', 'Published', 'Superseded', 'Retired']
        self.roles = [ROLES['ADMIN'], ROLES['EDITOR'], ROLES['REVIEWER'], ROLES['VIEWER']]
        self.job_manager = BackgroundJobManager(self, max_workers=3)
        self.cache = AppCache()
        self._debounce_ids = {}
        self._render_request_last = {}
        self._page_after_jobs = {}
        self._ka_selectors_dirty = {
            'processes': True,
            'employees': True,
            'access_groups': True,
        }
        self._wizard_selectors_loaded = {'processes': False, 'actors': False}
        self._wizard_asset_id = None
        self._wizard_current_step = 1
        self._guarded_actions = {}
        self._action_tooltips = {}
        self._editing_text_field = False
        self._editing_process_id = None
        self._text_dirty_fields = set()
        self._name_live_update_after_id = None
        self.process_field_options = {}
        self._process_owner_id_by_label = {}
        self._process_validator_id_by_label = {}
        self.all_procs = []
        self.process_status = None
        self.process_version = None
        self.owner_var = None
        self.validator_var = None
        self.effective_date_var = None
        self.process_institution_var = None
        self.process_department_var = None
        self.process_classification = None
        self.process_access_group_var = None
        self._name_autosave_after_id = None
        self._suppress_process_select_event = False
        self._process_select_user_intent = False
        self._startup_warmup_done = False
        self._loading_process_list = False
        self._process_list_debounce_after_id = None
        self._ui_rebuilding = False
        self._process_trace_ids = []
        self._ui_after_ids = set()
        self._tkcalendar_fallback_logged = False
        self._dateentry_supported = None
        # Search feedback controls are optional; keep attributes initialized
        # so callbacks cannot fail if a layout variant omits these buttons.
        self.btn_search_solved = None
        self.btn_search_unsolved = None
        # Backward-compatible alias used by older callback variants.
        self.btn_search_not_solved = None
        self.search_session_start_ts = None
        self.last_search_query = ''
        self.last_search_results = []
        self.last_opened_result_process_id = None
        self._search_process_catalog = []
        self._search_processes_by_id = {}
        self.previous_process_id = None
        self.status_badge_var = tk.StringVar(value=self.localizer.tr('ui.status_badge.draft_editable', default='DRAFT — editable'))
        self.state_guidance_var = tk.StringVar(value=self.localizer.tr('ui.state_guidance.next_add_tasks', default='Next: add tasks, then Submit for Review.'))
        self.publish_ready_var = tk.StringVar(value='')
        self.process_feedback_banner_var = tk.StringVar(value='')
        self.process_feedback_preview_var = tk.StringVar(value='')
        self.ka_feedback_banner_var = tk.StringVar(value='')
        self.ka_feedback_preview_var = tk.StringVar(value='')

        self.log_step('STEP start: init DB connection')
        self._timed_step('connect_db', lambda: get_connection().execute('SELECT 1'))
        self.log_step('STEP end: init DB connection')
        self.log_step('STEP start: migrate DB')
        self._timed_step('migrate_db', init_db)
        self.log_step('STEP end: migrate DB')
        self._validate_actor_data()
        self.withdraw()
        self.current_user_actor_id = sign_in.sign_in(self)
        if self.current_user_actor_id is None:
            self.destroy()
            raise SystemExit(0)
        self.deiconify()

        # ─── APP SHELL LAYOUT ───────────────────────────────────────────────────
        self.log_step('STEP start: build UI shell')
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)
        self.shell = ttk.Frame(self)
        self.shell.grid(row=0, column=0, sticky='nsew')
        self.shell.grid_rowconfigure(0, weight=1)
        self.shell.grid_columnconfigure(0, weight=0)
        self.shell.grid_columnconfigure(1, weight=1)

        # Sidebar frame
        self.sidebar_width = self.ui_config.get('sidebar_width', 240)
        self.sid = ttk.Frame(self.shell, width=self.sidebar_width)
        self.sid.grid(row=0, column=0, sticky='ns')
        self.sid.grid_propagate(False)
        self.sid.columnconfigure(0, weight=1)

        # Collapse & theme toggle
        self.toggle_btn = ttk.Button(self.sid, text='«', width=2,
                                     command=self.toggle_sidebar)
        self.toggle_btn.grid(row=0, column=0, sticky='w', padx=(8, 0), pady=(8, 4))
        Tooltip(self.toggle_btn, self.tr('ui.sidebar.tooltip.toggle', default='Collapse/Expand Sidebar'))
        self.theme_btn = ttk.Button(self.sid, text='🌙', width=2,
                                    command=self.toggle_theme)
        self.theme_btn.grid(row=1, column=0, sticky='w', padx=(8, 0), pady=(0, 8))
        Tooltip(self.theme_btn, self.tr('ui.sidebar.tooltip.theme', default='Toggle Light/Dark Mode'))

        # Wrap the navigation in a Canvas so the sidebar can scroll vertically
        # when the available height is smaller than the full nav list.
        self.nav_canvas = tk.Canvas(self.sid, highlightthickness=0, bd=0)
        self.nav_canvas.grid(row=2, column=0, sticky='nsew', pady=(4, 8))
        self.sid.rowconfigure(2, weight=1)

        self.nav_wrap = ttk.Frame(self.nav_canvas)
        self.nav_wrap.columnconfigure(0, weight=1)
        self.nav_window_id = self.nav_canvas.create_window(
            (0, 0), window=self.nav_wrap, anchor='nw'
        )

        def _on_nav_wrap_configure(_event):
            self.nav_canvas.configure(scrollregion=self.nav_canvas.bbox('all'))

        def _on_nav_canvas_configure(event):
            self.nav_canvas.itemconfigure(self.nav_window_id, width=event.width)

        self.nav_wrap.bind('<Configure>', _on_nav_wrap_configure)
        self.nav_canvas.bind('<Configure>', _on_nav_canvas_configure)
        bind_mousewheel(self.nav_canvas, self.nav_canvas)
        bind_mousewheel(self.nav_wrap, self.nav_canvas)

        # Navigation buttons
        self.nav_buttons = {}
        self.nav_items = [
          ("__section__", "nav.section.work", "WORK"),
          ("My Tasks", "nav.my_tasks", "📋"),
          ("Search", "nav.search", "🔍"),
          ("__section__", "nav.section.create", "CREATE"),
          ("Processes", "nav.processes", "⚙️"),
          ("Knowledge Assets", "nav.knowledge_assets", "📝"),
          ("Capture Wizard", "nav.capture_wizard", "🧙"),
          ("Process Wizard", "nav.process_wizard", "🔧"),
          ("__section__", "nav.section.monitor", "MONITOR"),
          ("Dashboard", "nav.dashboard", "🏠"),
          ("Framework Health", "nav.framework_health", "📊"),
          ("Reports", "nav.reports", "📈"),
          ("Visualizations", "nav.visualize", "📊"),
          ("__section__", "nav.section.govern", "GOVERN"),
          ("Review & Approve", "nav.review_approve", "✅"),
          ("Strategy", "nav.strategy", "🎯"),
          ("Sharing & Culture", "nav.sharing", "🤝"),
          ("Knowledge Audit", "nav.knowledge_audit", "🔎"),
          ("__section__", "nav.section.admin", "ADMIN"),
          ("Administration", "nav.administration", "⚙️"),
          ("Deployment", "nav.deployment", "🚀"),
          ("User Guide", "nav.user_guide", "📖"),
        ]

        # Map an externally-requested page name (often legacy) to the new display name
        # used for sidebar highlighting and page registration.
        self.NAV_ALIASES = {
            'Home': 'Dashboard',
            'Framework': 'Framework Health',
            'Insights': 'Reports',
            'Governance': 'Review & Approve',
            'Admin': 'Administration',
            'My Work': 'My Tasks',
            'Visualize': 'Visualizations',
        }

        # Pages whose nav button routes to another page with a specific tab pre-selected.
        self.PAGE_TAB_ROUTES = {
            'Processes': ('Model', 'Process Form'),
            'Knowledge Assets': ('Model', 'Knowledge Assets'),
            'Capture Wizard': ('Model', 'Capture Wizard'),
            'Process Wizard': ('Model', 'Process Wizard'),
        }

        # Lazy page builder map (do not build all pages at startup)
        self.page_builders = {
          "My Tasks": self._build_my_work_page,
          "Search": self._build_search_tab,
          "Dashboard": self._build_home_page,
          "Framework Health": self._build_framework_page,
          "Reports": self._build_insights_tab,
          "Review & Approve": self._build_governance_page,
          "Strategy": self._build_strategy_page,
          "Sharing & Culture": self._build_sharing_page,
          "Knowledge Audit": self._build_knowledge_audit_page,
          "Administration": self._build_admin_page,
          "Deployment": self._build_deployment_page,
          "User Guide": self._build_user_guide_page,
          "Model": self._build_model_page,
          "Visualizations": self._build_visualize_tab,
        }

        # Keep navigation below the collapse/theme controls to avoid overlap.
        self._rebuild_sidebar_for_role()

        # Accent bar
        self.accent = tk.Frame(self.sid, bg=PRIMARY, width=4)
        self.after(100, lambda: self._move_accent("Dashboard"))

        # Main content area
        self.cont = ttk.Frame(self.shell)
        self.cont.grid(row=0, column=1, sticky='nsew')
        self.cont.grid_rowconfigure(0, weight=0)
        self.cont.grid_rowconfigure(1, weight=1)
        self.cont.grid_columnconfigure(0, weight=1)

        topbar = ttk.Frame(self.cont)
        topbar.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 0))
        topbar.grid_columnconfigure(1, weight=1)
        # Track this label so set_language can re-translate it without
        # rebuilding the whole topbar.
        self.topbar_acting_as_lbl = ttk.Label(topbar, text=self.tr('topbar.acting_as'))
        self.topbar_acting_as_lbl.grid(row=0, column=0, sticky='w')
        self.current_user_var = tk.StringVar()
        self.current_user_cb = ttk.Combobox(topbar, textvariable=self.current_user_var, state='readonly', width=36)
        self.current_user_cb.grid(row=0, column=1, sticky='w', padx=(8, 12))
        self.current_user_cb.bind('<<ComboboxSelected>>', lambda _e: self._on_current_user_changed())
        self.current_role_lbl = ttk.Label(topbar, text='')
        self.current_role_lbl.grid(row=0, column=2, sticky='w')
        self.password_btn = ttk.Button(topbar, text=self.tr('auth.password'),
                                       command=lambda: sign_in.manage_password(self))
        self.password_btn.grid(row=0, column=4, padx=(8, 4))
        self.logout_btn = ttk.Button(topbar, text=self.tr('auth.logout'), command=self._on_close)
        self.logout_btn.grid(row=0, column=5, padx=(4, 8))
        self.nav_status_var = tk.StringVar(value='')
        ttk.Label(topbar, textvariable=self.nav_status_var, style='Muted.TLabel').grid(row=0, column=3, sticky='w', padx=(12, 0))

        self.log_step('STEP end: build UI shell')
        self.log_step('STEP start: build pages')
        self._build_startup_pages()
        self.log_step('STEP end: build pages')
        self.log_step('STEP start: show default page')
        startup_page = 'Dashboard'
        if self.ui_config.get('restore_last_page', False):
            last_page = self.settings.get('last_page')
            if last_page in ('Monthly Review', 'Analysis', 'Overview'):
                last_page = 'Reports'
            elif last_page in ('BPMN', 'Interactions', 'Institution', 'Departments', 'System Map'):
                last_page = 'Visualizations'
            elif last_page == 'Process Form':
                last_page = 'Processes'
            elif last_page == 'Capture Wizard':
                last_page = 'Capture Wizard'
            elif last_page in ('Audit Log', 'Settings'):
                last_page = 'Administration'
            elif last_page in ('Employees',):
                last_page = 'Administration'
            elif last_page == 'Govern':
                last_page = 'Administration'
            last_page = self.NAV_ALIASES.get(last_page, last_page)
            if last_page in self.page_builders or last_page in self.PAGE_TAB_ROUTES:
                startup_page = last_page
        if not self.can_role_access_page(self._current_user_role(), startup_page):
            startup_page = self._first_allowed_page()
        self.show_page(startup_page)
        self.log_step('STEP end: show default page')

    def _write_boot_trace(self, message):
        trace_path = self.app_data_dir / 'boot_trace.txt'
        with trace_path.open('a', encoding='utf-8') as fh:
            fh.write(message + '\n')

    def log_step(self, message):
        self.last_startup_step = message
        print(message)
        self._write_boot_trace(message)
        self.startup_profiler.log_step(message)

    def _build_startup_pages(self):
        self._refresh_current_user_selector()
        self._ensure_page_built('Dashboard')
        self._ensure_page_built('Framework Health')
        self._ensure_page_built('Knowledge Audit')
        self._ensure_page_built('My Tasks')
        self._ensure_page_built('Model')
        self._ensure_page_built('Visualizations')
        self._ensure_page_built('Reports')
        self._ensure_page_built('Sharing & Culture')
        self._ensure_page_built('Search')
        self._ensure_page_built('Review & Approve')
        self._ensure_page_built('Administration')

    def _timed_step(self, step_name, fn):
        started = time.perf_counter()
        result = fn()
        duration = time.perf_counter() - started
        self.startup_timings[step_name] = duration
        self.startup_profiler.log_timing(step_name, duration)
        return result

    def _perf(self, name, started):
        elapsed_ms = (time.perf_counter() - started) * 1000
        print(f"[perf] name={name} ms={elapsed_ms:.1f}")

    def _timed_action(self, name, fn):
        started = time.perf_counter()
        try:
            return fn()
        finally:
            self._perf(name, started)

    def _schedule_page_job(self, page_name, delay_ms, callback):
        job_id = self.after(delay_ms, callback)
        self._page_after_jobs.setdefault(page_name, set()).add(job_id)
        return job_id

    def _cancel_page_jobs(self, page_name):
        jobs = self._page_after_jobs.pop(page_name, set())
        for job_id in jobs:
            try:
                self.after_cancel(job_id)
            except Exception:
                pass

    def _cancel_all_page_jobs_except(self, active_page):
        for page_name in list(self._page_after_jobs.keys()):
            if page_name != active_page:
                self._cancel_page_jobs(page_name)

    def _track_after(self, after_id):
        if after_id:
            self._ui_after_ids.add(after_id)
        return after_id

    def _after(self, delay_ms, callback):
        holder = {'id': None}

        def _wrapped():
            after_id = holder.get('id')
            if after_id in self._ui_after_ids:
                self._ui_after_ids.discard(after_id)
            callback()

        after_id = self.after(delay_ms, _wrapped)
        holder['id'] = after_id
        return self._track_after(after_id)

    def _cancel_ui_after_callbacks(self):
        cancelled = 0
        for after_id in list(self._ui_after_ids):
            try:
                self.after_cancel(after_id)
                cancelled += 1
            except Exception:
                pass
            finally:
                self._ui_after_ids.discard(after_id)
        if cancelled:
            print(f"[ui-safe] cancelled {cancelled} pending after callbacks")

    def _remove_process_traces(self):
        removed = 0
        for var, trace_id in list(self._process_trace_ids):
            try:
                var.trace_remove('write', trace_id)
                removed += 1
            except Exception:
                pass
        self._process_trace_ids = []
        if removed:
            print(f"[ui-safe] removed {removed} process traces")

    def _attach_process_traces(self):
        self._remove_process_traces()
        trace_specs = (
            (getattr(self, 'effective_date_var', None), lambda *_: self._recompute_next_review()),
            (getattr(self, 'review_freq_var', None), lambda *_: self._recompute_next_review()),
            (getattr(self, 'owner_var', None), lambda *_: self.refresh_permissions_ui()),
            (getattr(self, 'validator_var', None), lambda *_: self.refresh_permissions_ui()),
            (getattr(self, 'effective_date_var', None), lambda *_: self.refresh_permissions_ui()),
            (getattr(self, 'process_status', None), lambda *_: self.refresh_permissions_ui()),
        )
        attached = 0
        for var, callback in trace_specs:
            if var is None:
                continue
            try:
                trace_id = var.trace_add('write', callback)
            except Exception:
                continue
            self._process_trace_ids.append((var, trace_id))
            attached += 1
        if attached:
            print(f"[ui-safe] reattached {attached} process traces")

    def _canonical_page_for(self, name):
        # PAGE_TAB_ROUTES maps a sidebar/nav label (e.g. 'Processes') to the
        # underlying canonical page that actually gets built (e.g. 'Model').
        if not name:
            return name
        routes = getattr(self, 'PAGE_TAB_ROUTES', {})
        return routes.get(name, (name, None))[0]

    def is_page_active(self, page_name):
        if getattr(self, '_ui_rebuilding', False):
            return False
        role = self._current_user_role()
        current = getattr(self, 'current_page_name', None)
        # NAV_ALIASES maps old names to new canonical names (e.g. 'Insights' → 'Reports').
        # Guards in tab-refresh methods use old names, so resolve the alias so they
        # continue to work after the sidebar renamed those pages.
        alias = getattr(self, 'NAV_ALIASES', {}).get(page_name, page_name)
        # PAGE_TAB_ROUTES routes nav labels (Processes/Knowledge Assets/Capture Wizard)
        # to a canonical page (Model). Resolve both sides so tab refreshers that ask
        # about the canonical page still see themselves as active when the user is
        # on the routed nav label.
        current_canonical = self._canonical_page_for(current)
        target_canonical = self._canonical_page_for(page_name)
        alias_canonical = self._canonical_page_for(alias)
        name_matches = (
            current == page_name
            or (alias != page_name and current == alias)
            or current_canonical == page_name
            or current_canonical == target_canonical
            or (alias != page_name and current_canonical == alias_canonical)
        )
        if not name_matches:
            return False
        return (
            self.can_role_access_page(role, page_name)
            or (alias != page_name and self.can_role_access_page(role, alias))
            or (current is not None and self.can_role_access_page(role, current))
        )

    def is_model_tab_active(self, tab_name):
        if not self.is_page_active('Model'):
            return False
        if not can_view_tab(self._current_user_role(), 'Model', tab_name):
            return False
        # Single-tab mode detaches tabs from the notebook, so notebook.select()
        # is meaningless; the active tab is whatever set_single_tab_mode picked.
        single = getattr(self, 'model_single_tab_mode', None)
        if single:
            return single == tab_name
        if not hasattr(self, 'model_tab_ids') or not hasattr(self, 'model_notebook'):
            return False
        tab_id = self.model_tab_ids.get(tab_name)
        if not tab_id:
            return False
        try:
            return self.model_notebook.select() == tab_id
        except tk.TclError:
            return False

    def is_visualize_tab_active(self, tab_name):
        if not self.is_page_active('Visualize'):
            return False
        if not can_view_tab(self._current_user_role(), 'Visualize', tab_name):
            return False
        if not hasattr(self, 'visualize_tab_ids') or not hasattr(self, 'visualize_notebook'):
            return False
        tab_id = self.visualize_tab_ids.get(tab_name)
        if not tab_id:
            return False
        try:
            return self.visualize_notebook.select() == tab_id
        except tk.TclError:
            return False

    def get_current_notebook_tab_safe(self, notebook_widget, page_name_expected=None):
        if notebook_widget is None:
            return None
        if not widget_exists(notebook_widget):
            return None
        if page_name_expected and not self.is_page_active(page_name_expected):
            return None
        try:
            selected = notebook_widget.select()
        except tk.TclError:
            return None
        if not selected:
            return None
        try:
            tab_name = notebook_widget.tab(selected, 'text')
        except tk.TclError:
            return None
        return tab_name or None

    def _should_skip_render_request(self, page_name, process_id, mode='default', dedupe_ms=500):
        now = time.perf_counter()
        key = (process_id, mode)
        last = self._render_request_last.get(page_name)
        if last and last[0] == key and (now - last[1]) * 1000 <= dedupe_ms:
            print(f"[ui] render dedupe skip page={page_name} pid={process_id} mode={mode}")
            return True
        self._render_request_last[page_name] = (key, now)
        return False

    def _validate_actor_data(self):
        conn = get_connection()
        db_path = get_db_path()
        count = conn.execute('SELECT COUNT(*) FROM actors').fetchone()[0]
        print(f"[db] actors_count={count} path={db_path}")
        if count == 0:
            msg = self.tr('ui.db.no_actors', default='No actors found in DB {db_path}. Using wrong database?', db_path=db_path)
            print(f"[db] {msg}")
            messagebox.showerror(self.tr('common.dialog.warning_title', default='Warning'), msg)

    def _load_settings(self):
        try:
            return self.config_store.load()
        except Exception:
            self.startup_profiler.log_exception('Failed reading settings.json')
            return self.config_store.merge_with_defaults({})

    def _save_settings(self):
        try:
            self.settings['ui'] = clamp_ui_config(self.ui_config)
            self.config_store.save(self.settings)
        except Exception:
            self.startup_profiler.log_exception('Failed writing settings.json')

    def _set_setting(self, key, value):
        self.settings[key] = value
        self._save_settings()

    def _min_window_bounds(self):
        min_w = max(MIN_WINDOW_WIDTH, self.ui_config.get('sidebar_width', 240) + 900)
        min_h = MIN_WINDOW_HEIGHT
        return min_w, min_h

    def _apply_startup_geometry(self):
        default_geom = {'width': 1280, 'height': 820, 'x': 40, 'y': 40}
        min_w, min_h = self._min_window_bounds()
        if self.ui_config.get('restore_window_geometry', True):
            stored_window = self.settings.get('window', {})
            if isinstance(stored_window, str):
                try:
                    stored_window = parse_geometry_string(stored_window)
                except ValueError:
                    stored_window = {}
            if isinstance(stored_window, dict):
                default_geom.update(stored_window)
        clamped = clamp_window_geometry(
            default_geom,
            self.winfo_screenwidth(),
            self.winfo_screenheight(),
            min_width=min_w,
            min_height=min_h,
        )
        self.geometry(f"{clamped['width']}x{clamped['height']}+{clamped['x']}+{clamped['y']}")

    def _capture_window_geometry(self):
        self.update_idletasks()
        min_w, min_h = self._min_window_bounds()
        w = max(min_w, self.winfo_width())
        h = max(min_h, self.winfo_height())
        x = self.winfo_x()
        y = self.winfo_y()
        return clamp_window_geometry(
            {'width': w, 'height': h, 'x': x, 'y': y},
            self.winfo_screenwidth(),
            self.winfo_screenheight(),
            min_width=min_w,
            min_height=min_h,
        )

    def _on_close(self):
        # PART 9 — confirm before destroying the window if the wizard has unsaved
        # changes. The dialog returns False only when the user picks "Stay".
        if hasattr(self, '_wizard_confirm_leave') and not self._wizard_confirm_leave():
            return
        try:
            self.settings['window'] = self._capture_window_geometry()
            self._save_settings()
        finally:
            self.destroy()

    # ── THEME & SIDEBAR ───────────────────────────────────────────────────────
    def _palette(self):
        return DARK if self.dark_mode else LIGHT

    def _form_palette(self):
        palette = self._palette()
        palette['accent'] = self.ui_config.get('accent', PRIMARY)
        return {
            'bg': palette['bg'],
            'panel': palette['panel'],
            'panel2': palette['panel2'],
            'fg': palette['fg'],
            'muted_fg': palette['muted'],
            'success_fg': '#027a48',
            'warning_fg': '#b54708',
            'danger_fg': '#b42318',
            'accent_bg': palette['accent'],
        }

    def walk_widgets(self, root):
        widgets = [root]
        for child in root.winfo_children():
            widgets.extend(self.walk_widgets(child))
        return widgets

    def _safe_destroy_widget(self, widget):
        try:
            widget.destroy()
        except AttributeError as exc:
            # tkcalendar DateEntry can miss internal timer ids on newer Python builds,
            # causing DateEntry.destroy() to fail during dynamic form teardown.
            if (
                '_determine_downarrow_name_after_id' in str(exc)
                and widget.__class__.__name__ == 'DateEntry'
            ):
                tk.Widget.destroy(widget)
                return
            raise

    def _widget_is_alive(self, widget):
        try:
            return widget_exists(widget)
        except (tk.TclError, RuntimeError, ValueError):
            return False

    def apply_theme(self, theme_name=None, mode=None):
        if self._applying_theme:
            return
        self._applying_theme = True
        try:
            if mode is not None:
                self.dark_mode = mode == 'dark'
            if theme_name is None:
                theme_name = self.ui_config.get('theme', 'flatly')
            theme_name = self._coerce_theme_for_mode(theme_name, 'dark' if self.dark_mode else 'light')
            self.ui_config['theme'] = theme_name
            self.ui_config['mode'] = 'dark' if self.dark_mode else 'light'
            style = self.style
            if theme_name in style.theme_names() and style.theme_use() != theme_name:
                style.theme_use(theme_name)
            build_kms_button_styles(style)
            style.configure('Card.TFrame', relief='solid', borderwidth=1)

            apply_ui_config(self, style, self.ui_config, app_context=self)

            if hasattr(self, 'theme_btn'):
                self.theme_btn.configure(text='☀️' if self.dark_mode else '🌙')
            self._repaint_for_theme_change()
            self.update_idletasks()
        finally:
            self._applying_theme = False

    def apply_theme_to_process_form_widgets(self):
        palette = self._form_palette()
        panel = palette['panel']
        fg = palette['fg']
        for name in ('owner_validation_lbl', 'validator_validation_lbl', 'effective_validation_lbl', 'publish_ready_lbl'):
            widget = getattr(self, name, None)
            if self._widget_is_alive(widget):
                widget.configure(bg=panel)
        if self._widget_is_alive(getattr(self, 'badge_label', None)):
            self.badge_label.configure(fg=fg)
        if hasattr(self, 'action_help_var') and hasattr(self, 'btn_save'):
            self._refresh_action_bar_theme()
        self._refresh_governance_markers()

    def _action_button_palette(self):
        palette = self._palette()
        disabled_bg = '#5b6470' if self.dark_mode else '#cbd5e1'
        disabled_fg = '#dbe2ea' if self.dark_mode else '#64748b'
        accent = self.ui_config.get('accent', palette['accent'])
        return {
            'primary': {'bg': accent, 'fg': '#ffffff', 'active_bg': PRIMARY_DARK, 'active_fg': '#ffffff'},
            'secondary': {'bg': palette['panel2'], 'fg': palette['fg'], 'active_bg': palette['panel2'], 'active_fg': palette['fg']},
            'danger': {'bg': '#c24141', 'fg': '#ffffff', 'active_bg': '#a13737', 'active_fg': '#ffffff'},
            'muted': {'bg': palette['panel2'], 'fg': palette['muted'], 'active_bg': palette['panel2'], 'active_fg': palette['muted']},
            'disabled_bg': disabled_bg,
            'disabled_fg': disabled_fg,
        }

    def _refresh_action_bar_theme(self):
        if hasattr(self, 'action_bar'):
            apply_shared_actionbar_theme(self.action_bar, self._form_palette())
        if hasattr(self, 'ka_action_bar'):
            apply_shared_actionbar_theme(self.ka_action_bar, self._form_palette())

    def _refresh_governance_markers(self):
        return

    def _canvas_bg(self):
        return CANVAS_BG if self.dark_mode else CANVAS_BG_LIGHT

    def _apply_canvas_theme(self):
        canvas_bg = self._canvas_bg()
        for name in (
            'bpmn_viewer', 'int_viewer', 'inst_viewer', 'dept_viewer',
            'sys_viewer', 'heat_viewer'
        ):
            viewer = getattr(self, name, None)
            if viewer is None or not self._widget_is_alive(viewer):
                continue
            try:
                viewer.set_canvas_bg(canvas_bg)
            except tk.TclError:
                # Viewer/canvas can be destroyed while theme repaint is in-flight.
                continue


    def _repaint_for_theme_change(self):
        self._apply_canvas_theme()
        # Re-style all Treeview / Entry widgets so rows and input fields
        # adopt the active theme — ttkbootstrap doesn't always cascade
        # background / fieldbackground to these widgets on its own.
        style_treeview_for_theme()
        style_entries_for_theme()
        for table_name in ('emp_list', 'lst', 'seq', 'tv_bottle', 'tv_tasks', 'tv_paths', 'audit_tv', 'search_results_tv', 'ka_tv', 'settings_preview_tv'):
            table = getattr(self, table_name, None)
            if table is not None:
                self._apply_table_stripes(table)
        # Walk every live Treeview and reapply the alternating-row tags
        # so tables rendered by pages outside the legacy table_name list
        # (sharing, governance, knowledge audit, my work, …) repaint too.
        for widget in self.walk_widgets(self):
            if isinstance(widget, ttk.Treeview):
                try:
                    style_treeview_for_theme(widget)
                except tk.TclError:
                    pass
        # Repaint chip rows that the knowledge-assets section keeps in
        # tk.Button form (they don't pick up ttk theme changes). The
        # method also runs before the section is built, so guard against
        # unbuilt state by checking for the chip-list attributes too.
        if hasattr(self, '_refresh_type_chip_labels') and getattr(self, '_ka_chip_buttons', None):
            try:
                self._refresh_type_chip_labels()
            except (tk.TclError, AttributeError):
                pass
        if hasattr(self, '_refresh_ka_preset_chips') and getattr(self, '_ka_preset_buttons', None):
            try:
                self._refresh_ka_preset_chips()
            except (tk.TclError, AttributeError):
                pass
        self.apply_theme_to_process_form_widgets()
        self._repaint_widget_tree()

    def _repaint_widget_tree(self):
        frame_bg = self.style.lookup('TFrame', 'background')
        for widget in self.walk_widgets(self):
            if isinstance(widget, tk.Frame):
                try:
                    widget.configure(bg=frame_bg)
                except tk.TclError:
                    pass
            elif isinstance(widget, tk.Canvas):
                try:
                    widget.configure(bg=frame_bg, highlightbackground=frame_bg)
                except tk.TclError:
                    pass

    def _table_row_colors(self):
        if self.dark_mode:
            return ROW_EVEN_DARK, ROW_ODD_DARK
        return ROW_EVEN_LIGHT, ROW_ODD_LIGHT

    def _apply_table_stripes(self, table):
        if not self._widget_is_alive(table):
            return
        palette = self._palette()
        row_fg = palette['fg']
        use_alt = bool(self.ui_config.get('table_alt_shading', True))
        if table in (getattr(self, 'lst', None), getattr(self, 'seq', None)):
            panel = palette['panel']
            even_color, odd_color = panel, (palette['panel2'] if use_alt else panel)
        elif table is getattr(self, 'audit_tv', None):
            even_color, odd_color = palette['panel'], (palette['panel2'] if use_alt else palette['panel'])
        else:
            even_color, odd_color = self._table_row_colors()
            if not use_alt:
                odd_color = even_color
        try:
            table.tag_configure('even', background=even_color, foreground=row_fg)
            table.tag_configure('odd', background=odd_color, foreground=row_fg)
            for idx2, iid in enumerate(table.get_children()):
                table.item(iid, tags=('even' if idx2 % 2 == 0 else 'odd',))
        except tk.TclError:
            # A table can be destroyed during page/role transitions while a theme repaint is in-flight.
            return

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        fallback = 'darkly' if self.dark_mode else 'flatly'
        target_theme = self.ui_config.get('theme', fallback)
        target_theme = self._coerce_theme_for_mode(target_theme, 'dark' if self.dark_mode else 'light')
        self.apply_theme(target_theme, mode='dark' if self.dark_mode else 'light')

    def _coerce_theme_for_mode(self, theme_name, mode):
        themes = list(tb.Style().theme_names())
        light_available = [t for t in LIGHT_THEMES if t in themes]
        dark_available = [t for t in DARK_THEMES if t in themes]
        if mode == 'dark':
            if theme_name in dark_available:
                return theme_name
            return dark_available[0] if dark_available else (themes[0] if themes else 'darkly')
        if theme_name in light_available:
            return theme_name
        return light_available[0] if light_available else (themes[0] if themes else 'flatly')

    def _collect_ui_from_controls(self):
        ui = dict(self.ui_config)
        ui.update({
            'mode': self.settings_mode_var.get(),
            'theme': self.settings_theme_var.get(),
            'accent': self.settings_accent_var.get(),
            'high_contrast': bool(self.settings_high_contrast_var.get()),
            'font_family': self.settings_font_family_var.get(),
            'base_font_size': int(float(self.settings_base_font_size_var.get())),
            'heading_scale': float(self.settings_heading_scale_var.get()),
            'mono_font_family': self.settings_mono_font_var.get(),
            'table_font_size': int(float(self.settings_table_font_size_var.get())),
            'table_header_font_size': int(float(self.settings_table_header_font_size_var.get())),
            'table_row_height': int(float(self.settings_table_row_height_var.get())),
            'table_alt_shading': bool(self.settings_table_alt_var.get()),
            'table_gridlines': bool(self.settings_gridlines_var.get()),
            'density': self.settings_density_var.get(),
            'button_size': self.settings_button_size_var.get(),
            'icon_scale': self.settings_icon_scale_var.get(),
            'sidebar_width': int(float(self.settings_sidebar_width_var.get())),
            'compact_sidebar': bool(self.settings_compact_sidebar_var.get()),
            'restore_last_page': bool(self.restore_last_page_var.get()),
            'restore_window_geometry': bool(self.restore_window_var.get()),
        })
        if ui['mode'] == 'dark' and not ui['high_contrast']:
            ui['high_contrast'] = True
            self.settings_high_contrast_var.set(True)
        ui['theme'] = self._coerce_theme_for_mode(ui['theme'], ui['mode'])
        self.settings_theme_var.set(ui['theme'])
        return clamp_ui_config(ui)

    def _set_settings_status(self, text):
        if hasattr(self, 'settings_status_var'):
            self.settings_status_var.set(text)

    def _sync_pending_settings(self):
        # Reentrancy guard: _collect_ui_from_controls writes back to a few
        # watched StringVars (theme, high_contrast), which would otherwise
        # retrigger _on_settings_control_changed and create a perpetual loop.
        if getattr(self, '_in_sync_pending_settings', False):
            return
        self._in_sync_pending_settings = True
        try:
            self.settings_pending_ui = self._collect_ui_from_controls()
            unsaved = self.settings_pending_ui != self.settings_saved_ui
            self._set_settings_status(
                self.tr('administration.v2.settings.indicator.unsaved', default='Unsaved changes')
                if unsaved
                else self.tr('administration.v2.settings.indicator.saved', default='Saved')
            )
            self._update_settings_preview(self.settings_pending_ui)
            self._update_settings_dirty_state()
        finally:
            self._in_sync_pending_settings = False

    def _on_settings_control_changed(self, *_args):
        if getattr(self, '_suspend_settings_traces', False):
            return
        if getattr(self, '_in_sync_pending_settings', False):
            return
        # PART 5: debounce the preview refresh to ~50ms so rapid slider drags don't flicker.
        previous = getattr(self, '_settings_preview_after_id', None)
        if previous:
            try:
                self.after_cancel(previous)
            except tk.TclError:
                pass
        try:
            self._settings_preview_after_id = self.after(50, self._sync_pending_settings)
        except tk.TclError:
            self._sync_pending_settings()

    def _bind_settings_traces(self):
        vars_to_watch = [
            self.settings_mode_var,
            self.settings_theme_var,
            self.settings_accent_var,
            self.settings_high_contrast_var,
            self.settings_font_family_var,
            self.settings_base_font_size_var,
            self.settings_heading_scale_var,
            self.settings_mono_font_var,
            self.settings_table_font_size_var,
            self.settings_table_header_font_size_var,
            self.settings_table_row_height_var,
            self.settings_table_alt_var,
            self.settings_gridlines_var,
            self.settings_density_var,
            self.settings_button_size_var,
            self.settings_icon_scale_var,
            self.settings_sidebar_width_var,
            self.settings_compact_sidebar_var,
            self.restore_last_page_var,
            self.restore_window_var,
        ]
        for var in vars_to_watch:
            var.trace_add('write', self._on_settings_control_changed)

    def _show_settings_category(self):
        if not hasattr(self, 'settings_category_pages'):
            return
        selected = self.settings_category_var.get()
        for name, page in self.settings_category_pages.items():
            if name == selected:
                page.grid(row=0, column=0, sticky='nsew')
            else:
                page.grid_forget()

    def _update_settings_preview(self, ui_preview=None):
        if not hasattr(self, 'settings_preview_heading_var'):
            return
        # If the Settings tab was rebuilt (e.g. after a language switch), the
        # treeview/widgets the preview writes to may have been destroyed. Skip
        # silently rather than raising TclError from a deferred after-callback.
        try:
            if not self.settings_preview_tv.winfo_exists():
                return
        except (AttributeError, tk.TclError):
            return
        ui_preview = clamp_ui_config(ui_preview or self._collect_ui_from_controls())
        preview_palette = preview_palette_for_ui(ui_preview)
        mode_label = self.tr('admin.settings.mode.dark', default='Dark') if ui_preview.get('mode') == 'dark' else self.tr('admin.settings.mode.light', default='Light')
        self.settings_preview_heading_var.set(
            self.tr('admin.settings.preview.heading_with_mode', default='Preview Heading Text ({mode})', mode=mode_label)
        )
        self.settings_preview_body_var.set(
            self.tr(
                'admin.settings.preview.theme_accent',
                default='Theme: {theme}  •  Accent: {accent}',
                theme=ui_preview.get('theme', 'flatly'),
                accent=ui_preview.get('accent', PRIMARY),
            )
        )
        self.settings_preview_status_var.set(self.tr('admin.settings.preview.live_help', default='Changes update immediately in this preview area.'))
        base_size = int(ui_preview.get('base_font_size', 10))
        heading_size = int(round(base_size * float(ui_preview.get('heading_scale', 1.15))))
        table_size = int(ui_preview.get('table_font_size', 10))
        table_header_size = int(ui_preview.get('table_header_font_size', 10))
        row_height = int(ui_preview.get('table_row_height', 28))

        self.settings_preview_heading_font.configure(family=ui_preview.get('font_family', 'Segoe UI'), size=heading_size, weight='bold')
        self.settings_preview_body_font.configure(family=ui_preview.get('font_family', 'Segoe UI'), size=base_size)
        self.settings_preview_mono_font.configure(family=ui_preview.get('mono_font_family', 'Consolas'), size=base_size)
        self.settings_preview_table_font.configure(family=ui_preview.get('font_family', 'Segoe UI'), size=table_size)
        self.settings_preview_table_header_font.configure(family=ui_preview.get('font_family', 'Segoe UI'), size=table_header_size, weight='bold')
        self.settings_preview_tv.configure(height=3)
        self.settings_preview_swatch.configure(bg=preview_palette['accent'], highlightbackground=preview_palette['bg'])
        self.style.configure('SettingsPreview.Treeview', font=self.settings_preview_table_font, rowheight=row_height)
        self.style.configure('SettingsPreview.Treeview.Heading', font=self.settings_preview_table_header_font)

        even_color, odd_color = preview_palette['even'], preview_palette['odd']
        if not bool(ui_preview.get('table_alt_shading', True)):
            odd_color = even_color
        self.settings_preview_tv.tag_configure('even', background=even_color, foreground=preview_palette['fg'])
        self.settings_preview_tv.tag_configure('odd', background=odd_color, foreground=preview_palette['fg'])
        for idx, iid in enumerate(self.settings_preview_tv.get_children()):
            self.settings_preview_tv.item(iid, tags=('even' if idx % 2 == 0 else 'odd',))

        self.settings_preview_grid_var.set(
            self.tr('admin.settings.preview.grid.on', default='Gridlines: On')
            if bool(ui_preview.get('table_gridlines', False))
            else self.tr('admin.settings.preview.grid.off', default='Gridlines: Off')
        )

        # PART 4: Sidebar width — label ABOVE the bar (not inside). Cap bar width to the
        # preview pane so it doesn't overflow; show "(reduced for preview)" if capped.
        sidebar_w = int(ui_preview.get('sidebar_width', 240))
        max_bar_w = int(getattr(self, '_settings_preview_inner_width', 380))
        rendered_w = min(sidebar_w, max_bar_w)
        if hasattr(self, 'settings_preview_sidebar_mock'):
            mock = self.settings_preview_sidebar_mock
            try:
                mock.configure(width=rendered_w, height=12, bg=preview_palette['accent'], highlightbackground=preview_palette['bg'])
                mock.update_idletasks()
            except tk.TclError:
                pass
        if hasattr(self, 'settings_preview_sidebar_label_var'):
            label = self.tr(
                'administration.v2.settings.preview.sidebar_width_label',
                default='Sidebar width: {n} px',
                n=sidebar_w,
            )
            if sidebar_w > max_bar_w:
                note = self.tr(
                    'administration.v2.settings.preview.reduced_note',
                    default='(reduced for preview)',
                )
                label = f'{label} {note}'
            self.settings_preview_sidebar_label_var.set(label)

        # PART 5: Hide-sidebar-labels toggle — preview shows icons only or icons + text.
        if hasattr(self, 'settings_preview_sidebar_items_var'):
            if bool(ui_preview.get('compact_sidebar', False)):
                items_text = '⌂   ☰   ⚙'
            else:
                items_text = self.tr(
                    'admin.settings.preview.sidebar_items',
                    default='⌂ Home   ☰ Catalog   ⚙ Settings',
                )
            self.settings_preview_sidebar_items_var.set(items_text)

        # Density / button_size — adjust button row padding inside the preview.
        density = ui_preview.get('density', 'normal')
        density_pad = {'compact': (6, 3), 'normal': (10, 6), 'comfortable': (14, 9)}.get(density, (10, 6))
        button_size = ui_preview.get('button_size', 'normal')
        btn_scale = {'small': 0.85, 'normal': 1.0, 'large': 1.2}.get(button_size, 1.0)
        btn_padding = (max(4, int(density_pad[0] * btn_scale)), max(2, int(density_pad[1] * btn_scale)))
        try:
            self.style.configure('SettingsPreview.TButton', padding=btn_padding)
            self.style.configure('SettingsPreview.Primary.TButton', padding=btn_padding)
            self.style.configure('SettingsPreview.Danger.TButton', padding=btn_padding)
        except tk.TclError:
            pass

        # Map internal density code → friendly label using the new keys.
        density_friendly = {
            'compact': self.tr('administration.v2.settings.option.tight', default='Tight'),
            'normal': self.tr('administration.v2.settings.option.standard', default='Standard'),
            'comfortable': self.tr('administration.v2.settings.option.spacious', default='Spacious'),
        }
        size_friendly = {
            'small': self.tr('administration.v2.settings.option.small', default='Small'),
            'normal': self.tr('administration.v2.settings.option.standard', default='Standard'),
            'large': self.tr('administration.v2.settings.option.large', default='Large'),
        }

        # PART 4: 3-row legend instead of one cramped line.
        if hasattr(self, 'settings_preview_spacing_var'):
            self.settings_preview_spacing_var.set(
                self.tr(
                    'administration.v2.settings.preview.spacing_row',
                    default='Spacing: {value}',
                    value=density_friendly.get(density, density.capitalize()),
                )
            )
        if hasattr(self, 'settings_preview_button_size_var'):
            self.settings_preview_button_size_var.set(
                self.tr(
                    'administration.v2.settings.preview.button_size_row',
                    default='Button size: {value}',
                    value=size_friendly.get(button_size, button_size.capitalize()),
                )
            )
        if hasattr(self, 'settings_preview_icon_size_var'):
            icon_scale = ui_preview.get('icon_scale', 'normal')
            self.settings_preview_icon_size_var.set(
                self.tr(
                    'administration.v2.settings.preview.icon_size_row',
                    default='Icon size: {value}',
                    value=size_friendly.get(icon_scale, icon_scale.capitalize()),
                )
            )

    def _apply_settings_from_controls(self):
        if hasattr(self, 'settings_pending_ui'):
            self.ui_config = dict(self.settings_pending_ui)
        else:
            self.ui_config = self._collect_ui_from_controls()
        if self.ui_config['base_font_size'] <= 9:
            messagebox.showwarning(
                self.tr('admin.settings.dialog.readability_title', default='Readability guard'),
                self.tr('admin.settings.dialog.readability_msg', default='Base font size was clamped to minimum readable value.'),
            )
        self.dark_mode = self.ui_config.get('mode', 'light') == 'dark'
        self.apply_theme(self.ui_config.get('theme'), mode=self.ui_config.get('mode'))
        self._set_settings_status(self.tr('admin.settings.status.applied', default='Applied'))
        self._update_settings_preview(self.ui_config)

    def _save_ui_settings(self):
        self._apply_settings_from_controls()
        self.settings['ui'] = self.ui_config
        self._save_settings()
        self.settings_saved_ui = dict(self.ui_config)
        self.settings_pending_ui = dict(self.ui_config)
        self._set_settings_status(self.tr('administration.v2.settings.indicator.saved', default='Saved'))
        self._update_settings_dirty_state()

    def _reset_ui_defaults(self):
        if not messagebox.askyesno(
            self.tr('admin.settings.dialog.reset_title', default='Reset settings'),
            self.tr(
                'administration.v2.settings.confirm.reset_all',
                default='Reset all 5 settings categories to defaults? This cannot be undone.',
            ),
        ):
            return
        defaults = self.config_store.merge_with_defaults({})
        self.ui_config = clamp_ui_config(defaults.get('ui', {}))
        self._populate_settings_controls()
        self._sync_pending_settings()
        self._update_settings_dirty_state()

    def _reset_settings_category(self, category=None):
        """Reset only the keys belonging to ``category`` to their defaults."""
        from ui_infra.config import DEFAULT_UI_CONFIG
        category = category or getattr(self, 'settings_category_var', None)
        if hasattr(category, 'get'):
            category = category.get()
        category_keys = {
            'Theme & Color': ('mode', 'theme', 'accent', 'high_contrast'),
            'Typography': ('font_family', 'base_font_size', 'heading_scale', 'mono_font_family'),
            'Tables': (
                'table_font_size', 'table_header_font_size', 'table_row_height',
                'table_alt_shading', 'table_gridlines',
            ),
            'Layout': ('sidebar_width', 'compact_sidebar', 'restore_last_page', 'restore_window_geometry'),
            'Advanced': ('density', 'button_size', 'icon_scale'),
        }.get(category)
        if not category_keys:
            return
        merged = dict(self.ui_config)
        for key in category_keys:
            if key in DEFAULT_UI_CONFIG:
                merged[key] = DEFAULT_UI_CONFIG[key]
        self.ui_config = clamp_ui_config(merged)
        self._populate_settings_controls()
        self._sync_pending_settings()
        self._update_settings_dirty_state()

    def _revert_ui_changes(self):
        self.ui_config = dict(self.settings_saved_ui)
        self._populate_settings_controls()
        self._sync_pending_settings()
        self._set_settings_status(self.tr('admin.settings.status.reverted', default='Reverted'))
        self._update_settings_dirty_state()

    def _update_settings_dirty_state(self):
        """Toggle Save/Apply/Revert buttons and the indicator based on dirty state."""
        if not hasattr(self, 'settings_pending_ui') or not hasattr(self, 'settings_saved_ui'):
            return
        dirty = self.settings_pending_ui != self.settings_saved_ui
        for btn_attr in ('settings_apply_btn', 'settings_save_btn', 'settings_revert_btn'):
            btn = getattr(self, btn_attr, None)
            if btn is None:
                continue
            try:
                if dirty:
                    btn.state(['!disabled'])
                else:
                    btn.state(['disabled'])
            except tk.TclError:
                pass
        if hasattr(self, 'settings_status_var'):
            self.settings_status_var.set(
                self.tr('administration.v2.settings.indicator.unsaved', default='Unsaved changes')
                if dirty
                else self.tr('administration.v2.settings.indicator.saved', default='Saved')
            )
        if hasattr(self, 'settings_status_label'):
            try:
                self.settings_status_label.configure(foreground='#b45309' if dirty else 'gray')
            except tk.TclError:
                pass

    def _recommended_defaults(self):
        recommended = dict(self.ui_config)
        recommended.update({
            'mode': 'dark',
            'theme': 'darkly',
            'density': 'normal',
            'button_size': 'normal',
            'table_row_height': 30,
            'table_font_size': 10,
            'sidebar_width': 240,
            'high_contrast': True,
        })
        self.ui_config = clamp_ui_config(recommended)
        self._populate_settings_controls()
        self._apply_settings_from_controls()

    def _populate_settings_controls(self):
        self._suspend_settings_traces = True
        self.settings_mode_var.set(self.ui_config.get('mode', 'light'))
        self.settings_theme_var.set(self._coerce_theme_for_mode(self.ui_config.get('theme', 'flatly'), self.settings_mode_var.get()))
        self.settings_accent_var.set(self.ui_config.get('accent', PRIMARY))
        self.settings_high_contrast_var.set(bool(self.ui_config.get('high_contrast', False)))
        self.settings_font_family_var.set(self.ui_config.get('font_family', 'Segoe UI'))
        self.settings_base_font_size_var.set(self.ui_config.get('base_font_size', 10))
        self.settings_heading_scale_var.set(self.ui_config.get('heading_scale', 1.15))
        self.settings_mono_font_var.set(self.ui_config.get('mono_font_family', 'Consolas'))
        self.settings_table_font_size_var.set(self.ui_config.get('table_font_size', 10))
        self.settings_table_header_font_size_var.set(self.ui_config.get('table_header_font_size', 10))
        self.settings_table_row_height_var.set(self.ui_config.get('table_row_height', 28))
        self.settings_table_alt_var.set(bool(self.ui_config.get('table_alt_shading', True)))
        self.settings_gridlines_var.set(bool(self.ui_config.get('table_gridlines', False)))
        self.settings_density_var.set(self.ui_config.get('density', 'normal'))
        self.settings_button_size_var.set(self.ui_config.get('button_size', 'normal'))
        self.settings_icon_scale_var.set(self.ui_config.get('icon_scale', 'normal'))
        self.settings_sidebar_width_var.set(self.ui_config.get('sidebar_width', 240))
        self.settings_compact_sidebar_var.set(bool(self.ui_config.get('compact_sidebar', False)))
        self.restore_last_page_var.set(bool(self.ui_config.get('restore_last_page', False)))
        self.restore_window_var.set(bool(self.ui_config.get('restore_window_geometry', True)))
        # Sync localized display labels for density / button_size / icon_scale dropdowns.
        for code_var, display_var, code_to_label_map_attr in (
            (self.settings_density_var, getattr(self, 'settings_density_display_var', None), '_settings_density_label_to_code'),
            (self.settings_button_size_var, getattr(self, 'settings_button_size_display_var', None), '_settings_button_label_to_code'),
            (self.settings_icon_scale_var, getattr(self, 'settings_icon_scale_display_var', None), '_settings_icon_label_to_code'),
        ):
            label_to_code = getattr(self, code_to_label_map_attr, None)
            if display_var is None or not label_to_code:
                continue
            code_to_label = {code: label for label, code in label_to_code.items()}
            label = code_to_label.get(code_var.get())
            if label is not None:
                display_var.set(label)
        self._on_settings_mode_changed()
        self._suspend_settings_traces = False

    def _on_settings_mode_changed(self, *_args):
        mode = self.settings_mode_var.get()
        theme = self._coerce_theme_for_mode(self.settings_theme_var.get(), mode)
        self.settings_theme_var.set(theme)
        allowed = [t for t in (DARK_THEMES if mode == 'dark' else LIGHT_THEMES) if t in tb.Style().theme_names()]
        self.settings_theme_cb.configure(values=allowed)

    def _emoji_icon(self, icon, size=15):
        """Return a Tk image for sidebar iconography when available.

        Some environments (notably certain Windows/Tk builds) cannot reliably render
        emoji glyphs into button images. In those cases, returning ``None`` allows the
        caller to fall back to plain text without crashing during startup.
        """
        return None

    def _create_nav_button(self, label, icon, command):
        label_text = (label or '').strip()
        btn_kwargs = {
            'text': label_text,
            'command': command,
            'padding': (10, 6),
            'style': 'Sidebar.TButton',
            'compound': 'left',
        }
        icon_image = self._emoji_icon(icon, size=15)
        if icon_image:
            btn_kwargs.update({'image': icon_image})
        elif icon:
            btn_kwargs['text'] = f"{icon} {label_text}".strip()
        return ttk.Button(self.nav_wrap, **btn_kwargs)

    def _allowed_pages_for_role(self, role=None):
        role = role or self._current_user_role()
        return [
            name for name in get_allowed_pages(role)
            if name in self.page_builders or name in self.PAGE_TAB_ROUTES
        ]

    def _create_nav_section_label(self, label_key, fallback_text):
        text = self.tr(label_key, default=fallback_text)
        return ttk.Label(
            self.nav_wrap,
            text=text,
            font=("Segoe UI", 8, "bold"),
            foreground="gray",
            anchor='w',
        )

    def _rebuild_sidebar_for_role(self):
        role = self._current_user_role()
        allowed_pages = self._allowed_pages_for_role(role)
        print(f"[nav] role={role} allowed_pages={allowed_pages}")
        for child in self.nav_wrap.winfo_children():
            child.destroy()
        self.nav_buttons = {}
        row_idx = 0

        # Group entries into sections so section headers only render
        # when at least one item below them is visible for this role.
        sections = []
        current = None
        for name, label_key, icon in self.nav_items:
            if name == "__section__":
                current = {'key': label_key, 'fallback': icon, 'items': []}
                sections.append(current)
                continue
            if current is None:
                current = {'key': None, 'fallback': '', 'items': []}
                sections.append(current)
            current['items'].append((name, label_key, icon))

        for section in sections:
            visible_items = [item for item in section['items'] if item[0] in allowed_pages]
            if not visible_items:
                continue
            if section['key']:
                if row_idx > 0:
                    sep = ttk.Separator(self.nav_wrap, orient='horizontal')
                    sep.grid(row=row_idx, column=0, sticky='ew', padx=10, pady=(8, 2))
                    row_idx += 1
                lbl = self._create_nav_section_label(section['key'], section['fallback'])
                lbl.grid(row=row_idx, column=0, sticky='ew', padx=12, pady=(0, 2))
                row_idx += 1
            for name, label_key, icon in visible_items:
                label = self.tr(label_key, default=name)
                btn = self._create_nav_button(label, icon, lambda n=name: self.show_page(n))
                btn.grid(row=row_idx, column=0, sticky='ew', padx=6, pady=3)
                Tooltip(btn, label)
                self.nav_buttons[name] = btn
                row_idx += 1

        # Re-bind mousewheel so newly created nav buttons participate in scrolling.
        nav_canvas = getattr(self, 'nav_canvas', None)
        if nav_canvas is not None:
            bind_mousewheel(self.nav_wrap, nav_canvas)

    def _invalidate_role_scoped_pages(self):
        self._remove_process_traces()
        self._cancel_ui_after_callbacks()
        for page_name in ('User Guide', 'Knowledge Audit', 'Model', 'Visualizations', 'Reports', 'Review & Approve', 'Administration', 'Strategy', 'Sharing & Culture', 'Deployment', 'My Tasks', 'Framework Health'):
            page = self.pages.pop(page_name, None)
            if page is not None:
                try:
                    page.destroy()
                except Exception:
                    pass

    def can_role_access_page(self, role, page_name):
        return can_role_access_page(role, page_name)

    def _first_allowed_page(self, role=None):
        role = role or self._current_user_role()
        allowed_pages = self._allowed_pages_for_role(role)
        for candidate in ('Dashboard', 'Framework Health', 'Search'):
            if candidate in allowed_pages:
                return candidate
        return allowed_pages[0] if allowed_pages else 'Dashboard'

    def _handle_role_change_navigation(self, role, actor_id=None):
        old_page = getattr(self, 'current_page_name', None)
        allowed_pages = self._allowed_pages_for_role(role)
        old_page_allowed = bool(old_page and self.can_role_access_page(role, old_page))
        print(f"[role-switch] actor_id={actor_id} role={role} old_page={old_page}")
        print(f"[role-switch] allowed_pages={allowed_pages}")
        print(f"[role-switch] old_page_allowed={old_page_allowed}")

        if old_page_allowed:
            # _invalidate_role_scoped_pages destroyed any role-scoped page widget
            # (including the canonical page that PAGE_TAB_ROUTES nav labels render
            # through, e.g. Processes → Model). Re-show the same page so the
            # builder rebuilds it for the new role's tab/permission set rather
            # than leaving the user staring at a destroyed frame.
            canonical = self._canonical_page_for(old_page)
            needs_rebuild = old_page not in self.pages and canonical not in self.pages
            if needs_rebuild:
                print(f"[role-switch] rebuild_current_page={old_page}")
                self.show_page(old_page)
            else:
                print(f"[role-switch] refresh_current_page={old_page}")
                self.refresh_current_page_after_role_change()
            print(f"[role-switch] completed current_page={getattr(self, 'current_page_name', None)}")
            return

        target = self._first_allowed_page(role)
        print(f"[role-switch] redirect_target={target}")
        self.show_page(target)
        print(f"[role-switch] completed current_page={getattr(self, 'current_page_name', None)}")

    def _select_allowed_tab(self, notebook, tab_ids, page_name, fallback_name):
        return self.safe_select_allowed_tab(notebook, tab_ids, page_name, fallback_name)

    def safe_select_allowed_tab(self, notebook, tab_ids, page_name, default_tab):
        if not widget_exists(notebook):
            print(f"[ui-safe] skip {page_name} tab select: notebook unavailable")
            return None

        role = self._current_user_role()
        allowed_tabs = get_allowed_tabs(role, page_name)
        existing_tabs = set(safe_notebook_tabs(notebook))
        if not existing_tabs:
            print(f"[ui-safe] skip {page_name} tab select: no notebook tabs")
            return None

        current_name = safe_get_current_tab_name(notebook, tab_ids)
        if current_name and current_name in allowed_tabs and tab_ids.get(current_name) in existing_tabs:
            return current_name

        candidates = [name for name in allowed_tabs if tab_ids.get(name) in existing_tabs]
        if default_tab and tab_ids.get(default_tab) in existing_tabs and default_tab not in candidates:
            candidates.append(default_tab)
        if not candidates:
            candidates = [name for name, tab_id in (tab_ids or {}).items() if tab_id in existing_tabs]
        if not candidates:
            print(f"[ui-safe] skip {page_name} tab select: tab unavailable")
            return None

        target_name = candidates[0]
        target_id = (tab_ids or {}).get(target_name)
        if not target_id:
            return None

        try:
            notebook.select(target_id)
        except tk.TclError:
            print(f"[ui-safe] skip {page_name} tab select: notebook unavailable")
            return None

        if current_name and current_name != target_name:
            print(f"[nav] redirecting from {page_name}/{current_name} to {page_name}/{target_name} because tab not allowed")
        return target_name
    def can_navigate_to(self, page_name, tab_name=None):
        role = self._current_user_role()
        if not self.can_role_access_page(role, page_name):
            return False
        if tab_name is None:
            return True
        return can_view_tab(role, page_name, tab_name)

    def _navigation_denied_reason(self, page_name, tab_name=None):
        role = self._current_user_role()
        role_name = normalize_role(role) or 'Viewer'
        allowed_roles = []
        for candidate in ROLES.values():
            if self.can_role_access_page(candidate, page_name) and (tab_name is None or can_view_tab(candidate, page_name, tab_name)):
                allowed_roles.append(candidate)
        allowed_roles = list(dict.fromkeys(allowed_roles))
        if not allowed_roles:
            return 'This area is hidden for the current role.'
        if role_name not in allowed_roles and len(allowed_roles) == 1:
            return f"Available for {allowed_roles[0]} only."
        if role_name not in allowed_roles and len(allowed_roles) == 2:
            return f"Requires {allowed_roles[0]} or {allowed_roles[1]}."
        if role_name not in allowed_roles:
            return f"Not available for {role_name}."
        return 'This action is unavailable right now.'

    def _navigate_to_target(self, target_page, target_tab=None):
        if target_tab is None:
            self.show_page(target_page)
            return
        if target_page == 'Model':
            self.show_model(target_tab)
        elif target_page == 'Visualize':
            self.show_visualize(target_tab)
        elif target_page == 'Insights':
            self.show_insights(target_tab)
        elif target_page == 'Governance':
            self.show_governance(target_tab)
        elif target_page in ('Administration', 'Admin'):
            self.show_admin(target_tab)
        else:
            self.show_page(target_page)

    def set_action_enabled(self, widget, allowed, reason=None):
        if widget is None:
            return
        if isinstance(widget, ttk.Button):
            current_style = str(widget.cget('style') or '')
            kind = 'primary'
            if 'Link' in current_style:
                kind = 'secondary'
            elif 'Secondary' in current_style:
                kind = 'secondary'
            self._set_button_state(widget, allowed, reason or '')
            if not allowed and 'Link' in current_style:
                safe_configure(widget, style='DisabledAction.TButton')
            return
        safe_configure(widget, state='normal' if allowed else 'disabled')
        set_shared_tooltip(widget, reason or '')

    def make_nav_label(self, parent, text, target_page, target_tab=None, hide_if_forbidden=False):
        allowed = self.can_navigate_to(target_page, target_tab)
        reason = '' if allowed else self._navigation_denied_reason(target_page, target_tab)
        if not allowed and hide_if_forbidden:
            return None
        if allowed:
            widget = ttk.Button(
                parent,
                text=text,
                style='Link.TButton',
                command=lambda p=target_page, t=target_tab: self._navigate_to_target(p, t),
            )
            self.set_action_enabled(widget, True, '')
            return widget
        widget = ttk.Label(parent, text=text, style='Muted.TLabel')
        set_shared_tooltip(widget, reason)
        return widget

    def toggle_sidebar(self):
        if self.sidebar_visible:
            self.sid.configure(width=52)
            self.shell.columnconfigure(0, minsize=52)
            self.toggle_btn.configure(text='»')
            self.theme_btn.grid_remove()
            self.nav_canvas.grid_remove()
            self.accent.place_forget()
        else:
            # Always restore the configured sidebar width when expanding.
            # Compact mode is handled by density/padding styles and should not
            # force a near-collapsed width that truncates nav labels.
            target_width = max(180, int(self.sidebar_width))
            self.sid.configure(width=target_width)
            self.shell.columnconfigure(0, minsize=target_width)
            self.toggle_btn.configure(text='«')
            self.theme_btn.grid()
            self.nav_canvas.grid()
            self._move_accent(getattr(self, 'current_page_name', 'Home'))
        self.sidebar_visible = not self.sidebar_visible

    def _route_legacy_navigation(self, name):
        legacy_routes = {
            'Employees': (self.show_admin, 'Employees'),
            'Process Form': (self.show_model, 'Process Form'),
            'Overview': (self.show_insights, 'Reports'),
            'Monthly Review': (self.show_insights, 'Monthly Review'),
            'Analysis': (self.show_insights, 'Analysis'),
            'BPMN': (self.show_visualize, 'BPMN'),
            'Interactions': (self.show_visualize, 'Interactions'),
            'Institution': (self.show_visualize, 'Institution'),
            'Departments': (self.show_visualize, 'Departments'),
            'System Map': (self.show_visualize, 'System Map'),
            'Validation Queue': (self.show_governance, 'Validation Queue'),
            'Review Calendar': (self.show_governance, 'Review Calendar'),
            'Audit Log': (self.show_admin, 'Audit Log'),
            'Settings': (self.show_admin, 'Settings'),
        }
        if name == 'Govern':
            return None, 'Review & Approve'
        return legacy_routes.get(name), name

    def _schedule_page_refresh(self, page_name):
        schedule_page_refresh(self, page_name, delay_ms=10)

    def show_page(self, name):
        started = time.perf_counter()
        # PART 9 — if the wizard has unsaved changes, give the user a chance to
        # save/discard/stay before swapping to a different page. Skip the check
        # when the destination is the wizard the user is currently on.
        if (hasattr(self, '_wizard_confirm_leave')
                and getattr(self, 'current_page_name', None) in ('Capture Wizard', 'Process Wizard')
                and name != getattr(self, 'current_page_name', None)
                and not self._wizard_confirm_leave()):
            return
        # Dismiss the "New process" popup menu (if any). Navigating between
        # pages should never leave a context menu painted on top of the new
        # page's content.
        prev_menu = getattr(self, '_new_process_menu', None)
        if prev_menu is not None:
            try:
                prev_menu.unpost()
                prev_menu.destroy()
            except tk.TclError:
                pass
            self._new_process_menu = None
        legacy_route, name = self._route_legacy_navigation(name)
        if legacy_route:
            show_func, target_tab = legacy_route
            show_func(target_tab)
            return

        # Resolve old display names (e.g. "Home") to their renamed equivalents
        # (e.g. "Dashboard") so callers using legacy names still highlight the
        # correct sidebar button and use the right canonical builder.
        name = self.NAV_ALIASES.get(name, name)

        canonical_page, requested_tab = self.PAGE_TAB_ROUTES.get(name, (name, None))

        if canonical_page not in self.page_builders:
            canonical_page = 'Dashboard'
            name = 'Dashboard'
            requested_tab = None
        role = self._current_user_role()
        if not self.can_role_access_page(role, name):
            target = self._first_allowed_page(role)
            print(f"[nav] redirecting from {name} to {target} because page not allowed")
            self.nav_status_var.set(self.tr('topbar.nav_denied'))
            name = target
            canonical_page, requested_tab = self.PAGE_TAB_ROUTES.get(target, (target, None))
            if canonical_page not in self.page_builders:
                canonical_page = name
        else:
            self.nav_status_var.set('')
        for btn in self.nav_buttons.values():
            btn.configure(style='Sidebar.TButton')
        if name in self.nav_buttons:
            self.nav_buttons[name].configure(style='SelectedSidebar.TButton')
        self.current_page_name = name

        page = self._ensure_page_built(canonical_page)
        page.tkraise()
        self._set_setting('last_page', name)
        self._move_accent(name)
        self.after_idle(lambda n=name: self._move_accent(n))
        self._cancel_all_page_jobs_except(canonical_page)
        self._schedule_page_refresh(canonical_page)
        self.apply_theme_to_process_form_widgets()

        if canonical_page == 'Model' and hasattr(self, 'model_tab_frames'):
            if requested_tab:
                # Validate against model_tab_frames (preserved across mode swaps),
                # not model_tab_ids — the latter is empty while in single-tab mode,
                # which would otherwise short-circuit single→single navigation.
                if requested_tab in self.model_tab_frames:
                    try:
                        if hasattr(self, 'set_single_tab_mode'):
                            self.set_single_tab_mode(requested_tab)
                        tab_id = self.model_tab_ids.get(requested_tab)
                        if tab_id:
                            self.model_notebook.select(tab_id)
                        self._ensure_model_tab_built(requested_tab)
                        self._refresh_model_tab(requested_tab)
                    except Exception:
                        pass
            else:
                # Direct navigation to Model (legacy): show all tabs and the
                # default Content Workshop header.
                if hasattr(self, 'set_multi_tab_mode'):
                    try:
                        self.set_multi_tab_mode()
                    except Exception:
                        pass
        self._perf(f'open_page:{name}', started)







    def _ensure_page_built(self, name):
        if name in self.pages:
            return self.pages[name]
        page = ttk.Frame(self.cont)
        page.grid(row=1, column=0, sticky='nsew')
        # Each builder configures its own row weights. Setting row 0 weight=1
        # here would stretch the page header on pages that put their header in
        # row 0 and content in row 1, leaving a huge gap below the subtitle.
        page.columnconfigure(0, weight=1)

        builder = self.page_builders.get(name)
        if builder is None:
            raise KeyError(f'Unknown page: {name}')
        timed = {
            'Process Form': 'build_process_form_page',
            'Search': 'build_search_page',
            'Governance': 'build_governance_page',
            'Administration': 'build_admin_page',
        }.get(name)
        if timed:
            self._timed_step(timed, lambda: builder(page))
        else:
            builder(page)

        self.pages[name] = page
        return page

    def _move_accent(self, name):
        if not self.sidebar_visible:
            self.accent.place_forget()
            return
        btn = self.nav_buttons.get(name)
        if not btn:
            self.accent.place_forget()
            return
        # nav_wrap lives inside nav_canvas; translate its scroll-adjusted
        # position back into self.sid coordinates for the accent bar.
        self.accent.place(
            x=0,
            y=self.nav_canvas.winfo_y() + self.nav_wrap.winfo_y() + btn.winfo_y(),
            height=btn.winfo_height(),
        )

    def _format_process_display(self, process):
        name = (process.get('name') or '').strip()
        version = process.get('version') or 'v1.0'
        status = process.get('status') or 'Draft'
        classification = process.get('classification') or 'Internal'
        if name == 'Untitled process' and status == 'Draft':
            return 'Untitled process'
        return f"{name} [{version}] ({status}) {{{classification}}}"

    def _can_view_process(self, process):
        actor_id, role = get_current_user(self)
        return can_view_process(process, actor_id, role)

    def _format_process_list_label(self, process):
        allowed, _reason = self._can_view_process(process)
        if allowed:
            return self._format_process_display(process)
        return self.tr('access.mask.process', id=process.get('id'))

    def format_asset_list_label(self, asset_row):
        asset = asset_row or {}
        asset_id = asset.get('id')
        allowed = bool(asset.get('_can_view_title', True))
        asset_type = (asset.get('asset_type') or 'ADR').upper()
        raw_version = str(asset.get('version') or '1.0').strip()
        version = raw_version if raw_version.lower().startswith('v') else f"v{raw_version}"
        status = normalize_status(asset.get('status') or 'Draft')
        classification = (asset.get('classification') or 'Internal').strip() or 'Internal'
        linked_pid = asset.get('process_id')

        if allowed:
            title = (asset.get('title') or '').strip() or f"Untitled {asset_type}"
        else:
            title = self.tr('access.mask.asset', id=asset_id)

        label = f"{title} [{asset_type} {version}] ({status}) {{{classification}}}"
        if linked_pid:
            label += f" ⟷ P{linked_pid}"
        return label

    def _asset_row_sort_key(self, asset):
        status_rank = {'Under Review': 0, 'Draft': 1, 'Published': 2, 'Retired': 3}
        return (status_rank.get(normalize_status(asset.get('status') or 'Draft'), 99), -(asset.get('id') or 0))

    def _restricted_process_placeholder(self, process, reason):
        placeholder = dict(process or {})
        placeholder['name'] = self.tr('access.mask.process', id=placeholder.get('id'))
        placeholder['description'] = ''
        placeholder['_restricted'] = True
        placeholder['_view_reason'] = reason
        return placeholder

    def _open_request_access_dialog(self, process):
        group_map = {gid: name for gid, name in get_access_groups()}
        group_id = (process or {}).get('access_group_id')
        group_name = group_map.get(group_id, f'id={group_id}' if group_id else 'an assigned access group')
        messagebox.showinfo(
            self.tr('common.dialog.info_title', default='Info'),
            self.tr('common.msg.request_access_group', default='Contact Admin to add you to access group: {group}', group=group_name),
        )

    def _accessible_tasks_for_process(self, pid):
        actor_id, role = get_current_user(self)
        tasks = get_tasks_by_process(pid)
        return filter_tasks_for_view(tasks, actor_id, role)

    def _process_row_sort_key(self, process):
        status_rank = {'Published': 0, 'Under Review': 1, 'Draft': 2, 'Superseded': 3, 'Retired': 4}
        return (status_rank.get(process.get('status') or '', 99), process.get('name', '').lower(), process.get('id') or 0)

    def _visible_process_rows(self):
        # Do not depend solely on Process Form state; other pages may open first or after actor changes.
        cached_rows = getattr(self, 'all_procs', None)
        if cached_rows:
            return list(cached_rows)
        actor_id, role = get_current_user(self)
        rows = [p for p in filter_processes_for_view(self._get_search_process_catalog(), actor_id, role) if p.get('_can_view')]
        rows.sort(key=self._process_row_sort_key)
        return rows

    # ── REFRESHERS ──────────────────────────────────────────────────────────
    def refresh_institutions(self):
        if hasattr(self, 'inst_cb'):
            previous = self.inst_cb.get().strip()
            vals = get_all_institutions()
            self.inst_cb['values'] = vals
            if previous and previous in vals:
                self.inst_cb.set(previous)
            elif vals:
                self.inst_cb.current(0)
            else:
                self.inst_cb.set('')

    def refresh_departments(self):
        if hasattr(self, 'dept_cb'):
            previous = self.dept_cb.get().strip()
            dept_values = list(get_all_departments())
            if not dept_values:
                seen = set()
                for proc in self._accessible_processes():
                    for task in self._accessible_tasks_for_process(proc['id']):
                        dept = (task.get('department') or '').strip()
                        if dept:
                            seen.add(dept)
                dept_values = sorted(seen)
            vals = ['All Departments'] + dept_values
            self.dept_cb['values'] = vals
            if previous and previous in vals:
                self.dept_cb.set(previous)
            else:
                self.dept_cb.set('All Departments')

    def refresh_all(self):
        self.refresh_employees()
        self._refresh_current_user_selector()
        self.refresh_list(caller='refresh_all')
        self.refresh_bpmn_list()
        self.refresh_interactions_list()
        self.refresh_institutions()
        self.refresh_departments()
        self.refresh_knowledge_assets_list()


    def _employees_index(self):
        rows = get_all_employees()
        by_id = {r[0]: r for r in rows}
        by_name = {r[1]: r for r in rows}
        return rows, by_id, by_name

    def _current_user_role(self):
        _actor_id, role = get_current_user(self)
        return normalize_role(role)

    def _current_user_group_ids(self):
        if not self.current_user_actor_id:
            return set()
        return get_actor_access_group_ids(self.current_user_actor_id)

    def _on_current_user_changed(self):
        selected = self.current_user_var.get()
        if not selected:
            return
        # PART 9 — guard against losing wizard work when switching role.
        if hasattr(self, '_wizard_confirm_leave') and not self._wizard_confirm_leave():
            # Roll the combobox back to the previous selection so the UI matches
            # the still-active actor.
            try:
                if self.current_user_actor_id is not None:
                    actor_label = next(
                        (f"{eid}: {nm}" for eid, nm, *_ in get_all_employees() if eid == self.current_user_actor_id),
                        None,
                    )
                    if actor_label and self.current_user_var.get() != actor_label:
                        self.current_user_var.set(actor_label)
            except Exception:
                pass
            return
        target = int(selected.split(':', 1)[0])
        if target == self.current_user_actor_id:
            return
        previous = next((f'{eid}: {nm}' for eid, nm, *_ in get_all_employees()
                         if eid == self.current_user_actor_id), '')
        self.current_user_var.set(previous)
        if not sign_in.challenge(self, target):
            return
        self.current_user_var.set(selected)
        self.current_user_actor_id = target
        self.cache.invalidate_global()
        self.last_search_results = []
        self._search_filter_cache = []
        self._search_row_meta = {}
        self._search_processes_by_id = {}
        self._search_has_run = False
        self.selected_process_id = self.current_asset_id = self.current_id = None
        self.all_procs = []
        self._wizard_asset_id = None
        self.wizard_draft = {}
        self.ka_draft_content = {}
        self.is_draft_session = self.ka_is_draft_session = False
        for key in ('Search', 'Dashboard'):
            previous_page = self.pages.pop(key, None)
            if previous_page is not None:
                previous_page.destroy()
        actor_name = selected.split(':', 1)[1].strip()
        role = self._current_user_role()
        # Mark visualize as needing a refresh banner so the user knows the
        # acting-as actor changed and that loaded diagrams may be stale.
        self._visualize_actor_changed_pending = True
        self._visualize_acting_as_label = actor_name
        print(f"[ui] acting_as changed actor_id={self.current_user_actor_id} role={role}")
        print(f"[ui-safe] role change begin old_page={getattr(self, 'current_page_name', None)} new_role={role}")
        self._set_current_role_label(actor_name, role)

        self._ui_rebuilding = True
        try:
            self._remove_process_traces()
            self._cancel_ui_after_callbacks()
            self._rebuild_sidebar_for_role()
            self._invalidate_role_scoped_pages()
            self._handle_role_change_navigation(role, actor_id=self.current_user_actor_id)
        finally:
            self._ui_rebuilding = False


        if self.is_model_tab_active('Process Form'):
            self._attach_process_traces()
        if hasattr(self, '_refresh_debug_panel'):
            self._refresh_debug_panel()
        print(f"[ui-safe] role change complete -> current page={getattr(self, 'current_page_name', 'Home')}")

    def refresh_current_page_after_role_change(self):
        refresh_current_page_after_role_change(self)
    def _refresh_current_user_selector(self):
        started = time.perf_counter()
        rows = get_all_employees()
        vals = [f"{eid}: {nm}" for eid, nm, *_ in rows]
        self.current_user_cb['values'] = vals
        if not rows:
            self.current_user_actor_id = None
            self.current_user_var.set('')
            self._set_current_role_label('—', 'Viewer')
            self._rebuild_sidebar_for_role()
            self._invalidate_role_scoped_pages()
            self._handle_role_change_navigation(self._current_user_role(), actor_id=self.current_user_actor_id)
            self._refresh_debug_panel()
            return
        ids = {r[0] for r in rows}
        if self.current_user_actor_id not in ids:
            # A removed actor never inherits a different account on refresh.
            self.destroy()
            return
        row = next(r for r in rows if r[0] == self.current_user_actor_id)
        self.current_user_var.set(f"{row[0]}: {row[1]}")
        self._set_current_role_label(row[1], normalize_role(row[5]))
        self._rebuild_sidebar_for_role()
        self._invalidate_role_scoped_pages()
        self._handle_role_change_navigation(self._current_user_role(), actor_id=self.current_user_actor_id)
        self._perf('load_actors_list', started)
        if hasattr(self, '_refresh_debug_panel'):
            self._refresh_debug_panel()

    def debounce(self, key, ms, callback):
        prev = self._debounce_ids.get(key)
        if prev:
            try:
                self.after_cancel(prev)
            except tk.TclError:
                pass
        self._debounce_ids[key] = self._after(ms, callback)

    def _mark_ka_selectors_dirty(self, *, processes=False, employees=False, access_groups=False, all_items=False):
        if all_items:
            for key in self._ka_selectors_dirty:
                self._ka_selectors_dirty[key] = True
            return
        if processes:
            self._ka_selectors_dirty['processes'] = True
        if employees:
            self._ka_selectors_dirty['employees'] = True
        if access_groups:
            self._ka_selectors_dirty['access_groups'] = True

    def _refresh_knowledge_asset_selectors(self, force=False):
        if not hasattr(self, 'ka_process_filter_cb'):
            return

        if force or self._ka_selectors_dirty['processes']:
            process_rows = get_process_catalog()
            proc_values = ['All'] + [f"{p['id']}: {p['name']}" for p in process_rows]
            self.ka_process_filter_cb['values'] = proc_values
            if self.ka_process_filter_var.get() not in proc_values:
                self.ka_process_filter_var.set('All')
            self.ka_process_cb['values'] = [''] + [f"{p['id']}: {p['name']}" for p in process_rows]
            self._ka_selectors_dirty['processes'] = False

        if force or self._ka_selectors_dirty['employees']:
            actor_values = [f"{eid}: {nm}" for eid, nm, *_ in get_all_employees()]
            self.ka_owner_cb['values'] = actor_values
            self.ka_validator_cb['values'] = actor_values
            self._ka_selectors_dirty['employees'] = False

        if force or self._ka_selectors_dirty['access_groups']:
            groups = get_access_groups()
            self.ka_access_group_cb['values'] = ['None'] + [f'{gid}: {name}' for gid, name in groups]
            self._ka_selectors_dirty['access_groups'] = False

    def _viewer_for_canvas(self, canvas):
        for name in ('bpmn_viewer', 'int_viewer', 'inst_viewer', 'dept_viewer', 'sys_viewer', 'heat_viewer'):
            viewer = getattr(self, name, None)
            if viewer is not None and viewer.canvas == canvas:
                return viewer
        return None

    def _set_loading(self, canvas, text):
        viewer = self._viewer_for_canvas(canvas)
        if viewer is not None:
            viewer.show_message(text)
            return
        canvas.delete('all')
        w = max(100, canvas.winfo_width() // 2)
        h = max(40, canvas.winfo_height() // 2)
        canvas.create_text(w, h, text=text, font=("Segoe UI", 12), fill="gray")


    def _graph_placeholder(self, viewer, text=None):
        if text is None:
            text = self.tr('ui.graph.placeholder.no_data', default='No data to render. Add processes/tasks first.')
        print(f"[ui] placeholder: {text}")
        viewer.show_message(text)

    def _graph_error(self, title, exc, viewer=None):
        message = str(exc)
        if viewer is not None:
            viewer.show_message(f'Error: {message}')

        # Background render tasks can briefly return missing-file errors while
        # switching tabs/startup refresh runs. Keep those non-blocking and avoid
        # interrupting users with modal popups.
        missing_file_error = (
            isinstance(exc, FileNotFoundError)
            or '[WinError 2]' in message
            or 'No such file or directory' in message
        )
        if missing_file_error:
            print(f"[ui] non-blocking graph error ({title}): {message}")
            return

        messagebox.showerror(title, message)

    def build_graph_page(self, parent, title, controls_builder, render_callback, buttons_builder=None, help_callback=None, legend_text=None, filter_builder=None):
        page = ttk.Frame(parent)
        page.grid(row=0, column=0, sticky='nsew')
        page.columnconfigure(0, weight=1)
        page.rowconfigure(3, weight=1)

        controls = ttk.Frame(page)
        controls.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 4))
        controls.columnconfigure(0, weight=0)
        controls.columnconfigure(1, weight=0)
        controls.columnconfigure(2, weight=1)
        controls.columnconfigure(3, weight=0)

        title_label = ttk.Label(controls, text=title, style='Title.TLabel')
        title_label.grid(row=0, column=0, sticky='w', padx=(0, 6), pady=4)

        if help_callback is not None:
            help_btn = create_help_button(
                controls,
                on_click=help_callback,
            )
            help_btn.grid(row=0, column=1, sticky='w', padx=(0, 10), pady=4)

        selectors = ttk.Frame(controls)
        selectors.grid(row=0, column=2, sticky='ew')
        selectors.columnconfigure(0, weight=1)
        controls_builder(selectors)

        actions = ttk.Frame(controls)
        actions.grid(row=0, column=3, sticky='e')
        if buttons_builder is not None:
            buttons_builder(actions)

        if filter_builder is not None or legend_text is not None:
            extras = ttk.Frame(page)
            extras.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, 4))
            extras.columnconfigure(1, weight=1)
            if filter_builder is not None:
                filter_frame = ttk.Frame(extras)
                filter_frame.grid(row=0, column=0, sticky='w')
                filter_builder(filter_frame)
            if legend_text is not None:
                legend_frame = ttk.Frame(extras, padding=(8, 4))
                legend_frame.grid(row=0, column=2, sticky='e')
                ttk.Label(
                    legend_frame,
                    text=legend_text,
                    foreground='#555',
                    justify='left',
                    font=('Segoe UI', 9),
                ).pack(anchor='w')

        viewer_toolbar = ttk.Frame(page)
        viewer_toolbar.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(0, 4))
        viewer_toolbar.columnconfigure(0, weight=1)
        inner = ttk.Frame(viewer_toolbar)
        inner.grid(row=0, column=0)

        viewer = ImageCanvasViewer(page, bg=self._canvas_bg(), show_toolbar=False)
        viewer.grid(row=3, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))

        btn_cfg = {'width': 12}
        ttk.Button(inner, text=self.tr('ui.graph.toolbar.fit', default='Fit'), command=viewer.fit_to_window, **btn_cfg).pack(side=tk.LEFT, padx=6, pady=4)
        ttk.Button(inner, text=self.tr('ui.graph.toolbar.hundred', default='100%'), command=lambda: viewer.set_zoom(1.0), **btn_cfg).pack(side=tk.LEFT, padx=6, pady=4)
        ttk.Button(inner, text=self.tr('ui.graph.toolbar.zoom_in', default='Zoom +'), command=lambda: viewer.set_zoom(viewer._scale * 1.1), **btn_cfg).pack(side=tk.LEFT, padx=6, pady=4)
        ttk.Button(inner, text=self.tr('ui.graph.toolbar.zoom_out', default='Zoom -'), command=lambda: viewer.set_zoom(viewer._scale * 0.9), **btn_cfg).pack(side=tk.LEFT, padx=6, pady=4)
        ttk.Button(inner, text=self.tr('ui.graph.toolbar.reset_pan', default='Reset pan'), command=viewer.reset_pan, **btn_cfg).pack(side=tk.LEFT, padx=6, pady=4)

        return page, viewer, viewer.canvas

    def _run_canvas_render_job(self, feature, canvas, loading_text, compute_fn, cache_key=None):
        if cache_key is not None and cache_key in self.cache.graph_image_cache:
            viewer = self._viewer_for_canvas(canvas)
            if viewer is not None:
                viewer.set_image(self.cache.graph_image_cache[cache_key])
            return
        self._set_loading(canvas, loading_text)

        def job_fn(is_cancelled):
            if is_cancelled():
                return None
            img = compute_fn()
            if is_cancelled():
                return None
            if isinstance(img, str):
                with Image.open(img) as tmp:
                    return tmp.copy()
            return img

        def on_success(img):
            if img is None:
                return
            if cache_key is not None:
                self.cache.graph_image_cache[cache_key] = img
            viewer = self._viewer_for_canvas(canvas)
            if viewer is not None:
                viewer.set_image(img)

        def on_error(exc):
            self._set_loading(canvas, f"Error: {exc}")

        self.job_manager.run_job(feature, job_fn, on_success, on_error)

    # ── HOME PAGE ────────────────────────────────────────────────────────────
    def _build_home_page(self, frm):
        if not hasattr(self, '_home_page_module'):
            self._home_page_module = HomePage(self)
        self._home_page_module.build(frm)

    def refresh_home(self):
        if not hasattr(self, '_home_page_module'):
            self._home_page_module = HomePage(self)
        self._home_page_module.refresh()
