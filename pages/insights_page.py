from data.clock import utc_now
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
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

from services.evidence_service import (
    export_framework_implementation_summary_file,
    export_governance_snapshot_file as export_governance_compliance_snapshot,
    export_queue_evidence_file as export_queue_evidence,
    export_unified_governance_snapshot_file,
)
from services.governance_service import build_compliance_snapshot as build_governance_compliance_snapshot
from services.process_service import (
    get_all_departments,
    get_all_institutions,
    get_all_processes,
    get_connection,
    get_departments_by_institution,
    get_process_by_id,
    get_tasks_by_process,
)
from data.repositories.task_repo import get_all_employees

from rendering.graph import generate_graph, generate_bpmn, generate_institution_bpmn
from analytics.metrics import (
    count_actors,
    count_departments,
    count_institutions,
    count_processes,
    count_tasks,
    generate_heatmap_image,
    get_task_counts_per_actor,
)
from analytics.kpi import get_monthly_review_snapshot
import database as _db
from services.strategy_service import build_strategy_progress_snapshot, get_active_strategy
from rendering.widgets import Tooltip, Image, ImageCanvasViewer, bind_mousewheel, async_render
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
from services.workflows.process_wizard import process_wizard_quality_report, process_wizard_auto_number
from ui_shared.forms.process_fields import get_process_field_options, bind_institution_department, build_process_governance_fields
from policy.navigation_policy import can_role_access_page, can_view_page, can_view_tab, get_allowed_pages, get_allowed_tabs
from ui_components.task_editor_dialog import open_task_editor
from ui_infra.ui_safe import safe_get_current_tab_name, widget_exists
from ui_components.scrollable_frame import ScrollableFrame
from ui_components.design_system import (
    create_empty_state,
    create_help_button,
    create_page_header,
    get_muted_foreground,
    get_theme_color,
)
from ui_shared.tokens import SPACING, SECTION_GAP, CARD_GAP, MIN_WINDOW_SIZE, FONT, make_section, make_card


PADX, PADY = 12, 8
LOGGER = logging.getLogger(__name__)


EVIDENCE_PACK_ITEM_KEYS = {
    'Approved KM scope and objectives': 'insights.evp.item.scope_objectives',
    'Governance roles/RACI + meeting minutes': 'insights.evp.item.governance_raci',
    'KM strategy with measurable objectives and KPIs': 'insights.evp.item.strategy',
    'Knowledge inventory / asset register (knowledge map)': 'insights.evp.item.inventory',
    'At least one documented process (BPMN / SOP)': 'insights.evp.item.bpmn_sop',
    'Knowledge capture in progress (templates, wizards used)': 'insights.evp.item.capture',
    'At least one published knowledge asset (KA/ADR/SOP/FAQ/AAR/Checklist)': 'insights.evp.item.published',
    'Review and validation workflow evidence': 'insights.evp.item.validation',
    'Search and retrieval evidence (query logs, feedback)': 'insights.evp.item.search',
    'KPI actuals recorded against targets': 'insights.evp.item.kpi_actuals',
    'Monthly review completed and on record': 'insights.evp.item.monthly_review',
}


class InsightsPageMixin:

    def _tr_evidence_item(self, check_item):
        """Translate an evidence pack check item for UI display.

        The database stores the canonical English text as the row key.
        """
        key = EVIDENCE_PACK_ITEM_KEYS.get(check_item)
        return self.tr(key, default=check_item) if key else check_item

    def show_insights(self, tab_name='Reports'):
        t = self.tr
        tab_aliases = {
            'Dashboard': 'Reports',
            'Overview': 'Reports',
            'MonthlyReview': 'Monthly Review',
            'Monthly Review': 'Monthly Review',
            'Reports': 'Reports',
            'Analysis': 'Analysis',
            'KPI Dashboard': 'KPI Dashboard',
            'Review Log': 'Review Log',
            'Evidence Pack': 'Evidence Pack',
            t('insights.tab.monthly_review', default='Monthly Review'): 'Monthly Review',
            t('insights.tab.reports', default='Reports'): 'Reports',
            t('insights.tab.analysis', default='Analysis'): 'Analysis',
        }
        target = tab_aliases.get(tab_name, 'Reports')
        self.show_page('Insights')
        if not hasattr(self, 'insights_tab_ids'):
            return
        if not can_view_tab(self._current_user_role(), 'Insights', target):
            allowed_tabs = get_allowed_tabs(self._current_user_role(), 'Insights')
            target = allowed_tabs[0] if allowed_tabs else None
            if not target:
                self.show_page(self._first_allowed_page())
                return
        tab_id = self.insights_tab_ids.get(target)
        if tab_id:
            self.insights_notebook.select(tab_id)
            self._ensure_insights_tab_built(target)
            self._refresh_insights_tab(target)

    def _build_insights_tab(self, frm):
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        page_header = create_page_header(
            frm,
            'insights.intro.title',
            'insights.intro.subtitle',
            tr_func=self.tr,
        )
        page_header.grid(row=0, column=0, sticky='ew')

        self.insights_notebook = ttk.Notebook(frm)
        self.insights_notebook.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))

        tab_names = get_allowed_tabs(self._current_user_role(), 'Insights')
        self.insights_tab_ids = {}
        self.insights_tab_frames = {}
        self.insights_tab_built = {}

        for tab_name in tab_names:
            scroll = ScrollableFrame(self.insights_notebook)
            self.insights_notebook.add(
                scroll,
                text=self.tr(f"insights.tab.{tab_name.lower().replace(' ', '_')}", default=tab_name),
            )
            tab_id = self.insights_notebook.tabs()[-1]
            self.insights_tab_ids[tab_name] = tab_id
            self.insights_tab_frames[tab_name] = scroll
            self.insights_tab_built[tab_name] = False

        default_tab = 'Reports' if 'Reports' in self.insights_tab_ids else (tab_names[0] if tab_names else None)
        if default_tab:
            self._ensure_insights_tab_built(default_tab)
        self.insights_notebook.bind('<<NotebookTabChanged>>', self._on_insights_tab_changed)

    def _current_insights_tab_name(self):
        tab_name = safe_get_current_tab_name(getattr(self, 'insights_notebook', None), getattr(self, 'insights_tab_ids', {}))
        if not tab_name:
            LOGGER.debug('[ui-safe] current Insights tab unavailable')
            return None
        LOGGER.debug(f'[ui-safe] current insights tab={tab_name}')
        return tab_name

    def _on_insights_tab_changed(self, _event=None):
        tab_name = self._select_allowed_tab(self.insights_notebook, self.insights_tab_ids, 'Insights', 'Reports')
        if not tab_name:
            LOGGER.debug('[ui-safe] skip Insights tab change: tab unavailable')
            return
        self._ensure_insights_tab_built(tab_name)
        self._refresh_insights_tab(tab_name)

    def _ensure_insights_tab_built(self, tab_name):
        if self.insights_tab_built.get(tab_name):
            return
        parent = self.insights_tab_frames[tab_name].content
        parent.grid_columnconfigure(0, weight=1)

        if tab_name == 'Reports':
            self.build_reports_tab(parent)
        elif tab_name == 'Monthly Review':
            self.build_monthly_review_tab(parent)
        elif tab_name == 'Analysis':
            self.build_analysis_tab(parent)
        elif tab_name == 'KPI Dashboard':
            self._build_kpi_dashboard_tab(parent)
        elif tab_name == 'Review Log':
            self._build_review_log_tab(parent)
        elif tab_name == 'Evidence Pack':
            self._build_evidence_pack_tab(parent)

        self.insights_tab_built[tab_name] = True

    def _refresh_insights_tab(self, tab_name):
        if getattr(self, '_ui_rebuilding', False):
            return
        if tab_name is None:
            LOGGER.debug('[ui-safe] skip Insights refresh: tab unavailable')
            return
        if not self.is_page_active('Insights'):
            return
        notebook = getattr(self, 'insights_notebook', None)
        if not widget_exists(notebook):
            LOGGER.debug('[ui-safe] skipped insights refresh: notebook/tab unavailable')
            return
        if tab_name not in getattr(self, 'insights_tab_frames', {}):
            return
        if not widget_exists(self.insights_tab_frames.get(tab_name)):
            return
        if not can_view_tab(self._current_user_role(), 'Insights', tab_name):
            tab_name = self._select_allowed_tab(notebook, self.insights_tab_ids, 'Insights', 'Reports')
            if not tab_name or not can_view_tab(self._current_user_role(), 'Insights', tab_name):
                self.show_page(self._first_allowed_page())
                return
        if tab_name not in self.insights_tab_frames or not widget_exists(self.insights_tab_frames.get(tab_name)):
            return
        self._ensure_insights_tab_built(tab_name)
        if tab_name == 'Reports' and hasattr(self, 'tv_bottle'):
            self.refresh_reports()
        elif tab_name == 'Monthly Review' and hasattr(self, 'monthly_success_var'):
            self.refresh_monthly_review()
        elif tab_name == 'Analysis' and hasattr(self, 'tv_paths'):
            self.refresh_analysis()
        elif tab_name == 'KPI Dashboard' and hasattr(self, 'tv_kpi_actuals'):
            self.refresh_kpi_dashboard()
        elif tab_name == 'Review Log' and hasattr(self, 'tv_review_log'):
            self.refresh_review_log()
        elif tab_name == 'Evidence Pack' and hasattr(self, '_evp_check_vars'):
            self.refresh_evidence_pack()

    def build_dashboard_tab(self, parent):
        self._build_dashboard_tab(parent)

    def build_reports_tab(self, parent):
        self._build_reports_tab(parent)

    def _build_tab_intro(self, parent, intro_key, intro_default, row=0):
        """Render a brief description at the top of an Insights tab."""
        intro_frame = ttk.Frame(parent)
        intro_frame.grid(row=row, column=0, sticky='ew', padx=PADX, pady=(PADY, SPACING['sm']))
        intro_frame.grid_columnconfigure(0, weight=1)
        ttk.Label(
            intro_frame,
            text=self.tr(intro_key, default=intro_default),
            style='Muted.TLabel',
            wraplength=900,
            justify='left',
        ).grid(row=0, column=0, sticky='w')
        return intro_frame

    def _bind_treeview_header_tooltip(self, tree, column_to_text):
        """Show a tooltip when hovering over Treeview column headers.

        Tk does not expose a direct hover event for a heading, so we approximate
        by tracking ``<Motion>`` over the widget and using ``identify_region`` to
        detect when the cursor is on a heading cell.
        """
        tip = {'win': None, 'col': None}

        def _hide():
            if tip['win'] is not None:
                try:
                    tip['win'].destroy()
                except tk.TclError:
                    pass
                tip['win'] = None
                tip['col'] = None

        def _show(text, x, y):
            _hide()
            try:
                tw = tk.Toplevel(tree)
                tw.wm_overrideredirect(True)
                tw.wm_geometry(f"+{x}+{y}")
                lbl = tk.Label(tw, text=text, bg='#ffffe0', relief=tk.SOLID, bd=1, padx=4, pady=2)
                lbl.pack()
                tip['win'] = tw
            except tk.TclError:
                tip['win'] = None

        def _on_motion(event):
            region = tree.identify_region(event.x, event.y)
            if region != 'heading':
                _hide()
                return
            col_id = tree.identify_column(event.x)
            try:
                col_index = int(col_id.lstrip('#')) - 1
            except (TypeError, ValueError):
                _hide()
                return
            col_keys = list(tree['columns'])
            if col_index < 0 or col_index >= len(col_keys):
                _hide()
                return
            col_name = col_keys[col_index]
            text = column_to_text.get(col_name)
            if not text:
                _hide()
                return
            if tip['col'] == col_name:
                return
            tip['col'] = col_name
            x = tree.winfo_rootx() + event.x + 12
            y = tree.winfo_rooty() + event.y + 18
            _show(text, x, y)

        tree.bind('<Motion>', _on_motion, add='+')
        tree.bind('<Leave>', lambda _e: _hide(), add='+')

    def _show_reports_help_popup(self, title_key, body_key, default_title, default_body, heading_key=None, default_heading=None, body_kwargs=None):
        """Open a modal Toplevel popup with title, body text, and a Close button.

        All Reports & Evidence "?" icons should call this helper so the popups stay
        consistent in width, fonts, and Close button placement.

        ``body_kwargs`` is forwarded to ``tr()`` for the body so callers can pass
        runtime values into formatted templates (e.g. live coverage counts).
        ``default_body`` must already be the resolved/formatted string the caller
        wants shown when neither EN nor FR has the key.
        """
        title_text = self.tr(title_key, default=default_title)
        heading_text = self.tr(heading_key, default=default_heading) if heading_key else title_text
        body_text = self.tr(body_key, default=default_body, **(body_kwargs or {}))

        dlg = tk.Toplevel(self)
        dlg.title(title_text)
        dlg.transient(self)
        dlg.resizable(False, False)
        try:
            dlg.grab_set()
        except tk.TclError:
            pass
        body = ttk.Frame(dlg, padding=(SPACING['lg'], SPACING['lg']))
        body.pack(fill='both', expand=True)
        body.grid_columnconfigure(0, weight=1)
        ttk.Label(
            body,
            text=heading_text,
            font=('Segoe UI', 12, 'bold'),
            wraplength=500,
            justify='left',
        ).grid(row=0, column=0, sticky='w')
        ttk.Label(
            body,
            text=body_text,
            justify='left',
            wraplength=500,
        ).grid(row=1, column=0, sticky='w', pady=(SPACING['sm'], SPACING['md']))
        ttk.Button(
            body,
            text=self.tr('common.action.close', default='Close'),
            style='Secondary.TButton',
            command=dlg.destroy,
        ).grid(row=2, column=0, sticky='e')

    def _add_help_icon(self, parent, row, column, title_key, body_key, default_title, default_body,
                       heading_key=None, default_heading=None, tooltip_key=None, default_tooltip=None,
                       sticky='w', padx=(6, 0)):
        """Place a small clickable "?" label next to a heading/label.

        Returns the created Label so callers can position siblings around it.
        """
        muted_fg = get_muted_foreground()
        accent_fg = get_theme_color('primary', '#2563eb')
        lbl = ttk.Label(
            parent,
            text='?',
            cursor='hand2',
            font=('Segoe UI', 10, 'bold'),
            foreground=muted_fg,
        )
        lbl.grid(row=row, column=column, sticky=sticky, padx=padx)

        def _on_enter(_e=None):
            try:
                lbl.configure(foreground=accent_fg)
            except tk.TclError:
                pass

        def _on_leave(_e=None):
            try:
                lbl.configure(foreground=muted_fg)
            except tk.TclError:
                pass

        lbl.bind('<Enter>', _on_enter)
        lbl.bind('<Leave>', _on_leave)
        lbl.bind(
            '<Button-1>',
            lambda _e: self._show_reports_help_popup(
                title_key, body_key, default_title, default_body,
                heading_key=heading_key, default_heading=default_heading,
            ),
        )
        tip_text = self.tr(tooltip_key, default=default_tooltip) if (tooltip_key or default_tooltip) else self.tr('reports.help.tooltip.click', default='Click for more details')
        Tooltip(lbl, tip_text)
        return lbl

    def _attach_section_help(self, section, title_label, **help_kwargs):
        """Replace a section's title label with a (title + "?") header row.

        ``section`` is the Frame returned by ``make_section`` (its row 0 holds
        the title). ``title_label`` is the original title Label. We hide the
        original label and create a new header frame that combines the title
        with a clickable help icon.
        """
        text = title_label.cget('text')
        try:
            font_value = title_label.cget('font')
        except tk.TclError:
            font_value = FONT['title']
        title_label.grid_remove()
        header = ttk.Frame(section)
        header.grid(row=0, column=0, sticky='ew')
        header.grid_columnconfigure(2, weight=1)
        ttk.Label(header, text=text, font=font_value).grid(row=0, column=0, sticky='w')
        self._add_help_icon(header, row=0, column=1, **help_kwargs)
        return header

    def _attach_card_help(self, card, **help_kwargs):
        """Add a "?" icon at the top-right of a card created by make_card."""
        top = getattr(card, 'top_frame', None)
        if top is None:
            return None
        cols = top.grid_size()[0] if hasattr(top, 'grid_size') else 0
        next_col = max(cols, 3)
        return self._add_help_icon(top, row=0, column=next_col, sticky='e', padx=(SPACING['sm'], 0), **help_kwargs)

    def _show_complexity_help_dialog(self):
        """Show a modal popup explaining how to read process complexity scores."""
        self._show_reports_help_popup(
            title_key='reports.v2.complexity.help.title',
            body_key='reports.v2.complexity.help.body',
            default_title='Process Complexity Scoring',
            default_body=(
                "Complexity is measured by:\n\n"
                "- Length — number of tasks in the process\n"
                "- Distinct Actors — number of different people involved\n"
                "- Handoffs — number of times work passes between actors\n\n"
                "Patterns to watch:\n"
                "- Long + few actors = potential bottleneck (one person doing too much)\n"
                "- Long + many handoffs = coordination overhead (slow execution)\n"
                "- Short + many actors = unclear ownership\n\n"
                "High complexity scores are candidates for process simplification."
            ),
            heading_key='reports.v2.complexity.help.heading',
            default_heading='Process Complexity Scoring',
        )

    def _show_bottlenecks_help_dialog(self):
        """Show a modal popup describing bottlenecks in plain language."""
        self._show_reports_help_popup(
            title_key='reports.v2.bottlenecks.help.title',
            body_key='reports.v2.bottlenecks.help.body',
            default_title='What is a bottleneck?',
            default_body=(
                "A bottleneck is a person whose workload could slow down processes "
                "if they're unavailable.\n\n"
                "In = how often they receive tasks (work flowing in)\n"
                "Out = how often they pass work to others\n"
                "Score = combined load indicator\n\n"
                "Use this view to:\n"
                "- Identify single points of failure\n"
                "- Plan backup coverage\n"
                "- Balance workload across the team"
            ),
            heading_key='reports.v2.bottlenecks.help.heading',
            default_heading='What is a bottleneck?',
        )

    def _build_reports_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)
        frm.grid_rowconfigure(7, weight=1)

        self._build_tab_intro(
            frm,
            'reports.v2.tab.reports.intro',
            'Identify workflow bottlenecks and high-load actors. Use this to balance team workload and reduce single points of failure.',
            row=0,
        )

        top = ttk.Frame(frm)
        top.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, 0))
        top.grid_columnconfigure(2, weight=1)
        ttk.Label(top, text=self.tr('insights.reports.bottlenecks.title', default='Bottlenecks')).grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            top, row=0, column=1,
            title_key='reports.help.bottlenecks.title',
            body_key='reports.help.bottlenecks.body',
            default_title='What is a bottleneck?',
            default_body=(
                "A bottleneck is a person whose workload could slow down processes "
                "if they're unavailable.\n\n"
                "In = how often they receive tasks (work flowing in)\n"
                "Out = how often they pass work to others\n"
                "Score = combined load indicator\n\n"
                "Use this view to:\n"
                "- Identify single points of failure\n"
                "- Plan backup coverage\n"
                "- Balance workload across the team"
            ),
            tooltip_key='reports.v2.bottlenecks.help.tooltip',
            default_tooltip='Click for an explanation of bottlenecks, In, Out, and Score.',
        )

        self.rep_help_open = tk.BooleanVar(value=False)
        ttk.Button(top, text=self.tr('insights.reports.help_button', default='What this means'), style='Link.TButton', command=self.toggle_reports_help).grid(row=0, column=3, sticky='e')

        self.rep_help_panel = ttk.LabelFrame(frm, text=self.tr('insights.reports.help_panel.title', default='What this means'))
        self.rep_help_panel.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(6, 8))
        help_text = self.tr(
            'insights.reports.help_panel.body',
            default=(
                "• In = how many times other actors hand work to this actor (incoming handoffs).\n"
                "• Out = how many times this actor hands work to others (outgoing handoffs).\n"
                "• High In suggests a potential bottleneck: many steps depend on this actor.\n"
                "• High Out suggests a coordinator/dispatcher role.\n"
                "• Balance matters: In >> Out = likely queueing; Out >> In = likely routing.\n"
                "• Score = In - Out. Positive values imply more incoming load than outgoing handoffs.\n"
                "• Computed from task sequence handoffs (adjacent tasks in each process)."
            ),
        )
        ttk.Label(self.rep_help_panel, text=help_text, justify='left').grid(row=0, column=0, sticky='w', padx=10, pady=8)
        self.rep_help_panel.grid_remove()

        self.rep_summary = ttk.Frame(frm)
        self.rep_summary.grid(row=3, column=0, sticky='ew', padx=PADX, pady=(0, 8))
        for idx in range(3):
            self.rep_summary.grid_columnconfigure(idx, weight=1)
        self.rep_card_vars = []
        card_specs = (
            (
                self.tr('reports.v2.card.top_in', default='Most In-Demand Person'),
                'reports.help.card.top_in.title', 'reports.help.card.top_in.body',
                'Most In-Demand Person',
                (
                    "This person receives many task handoffs. They might become a "
                    "workflow bottleneck if unavailable.\n\n"
                    "Consider documenting their work and having backup coverage so "
                    "the team can keep moving when they are out."
                ),
            ),
            (
                self.tr('reports.v2.card.top_out', default='Most Frequent Hand-Off Maker'),
                'reports.help.card.top_out.title', 'reports.help.card.top_out.body',
                'Most Frequent Hand-Off Maker',
                (
                    "This person frequently routes work to others. They're often a "
                    "coordinator or middle layer.\n\n"
                    "Look at whether their handoffs add value or can be automated to "
                    "reduce coordination overhead."
                ),
            ),
            (
                self.tr('reports.v2.card.top_central', default='Most Connected Person'),
                'reports.help.card.top_central.title', 'reports.help.card.top_central.body',
                'Most Connected Person',
                (
                    "This person is highly connected — both receiving and sending many "
                    "handoffs.\n\n"
                    "They may be a key knowledge holder or workflow hub. Make sure their "
                    "knowledge is captured and shared so it isn't a single point of failure."
                ),
            ),
        )
        for idx, (title, h_title_key, h_body_key, default_title, default_body) in enumerate(card_specs):
            card = ttk.LabelFrame(self.rep_summary, text=title)
            card.grid(row=0, column=idx, sticky='nsew', padx=(0 if idx == 0 else 6, 0))
            card.grid_columnconfigure(0, weight=1)
            header_row = ttk.Frame(card)
            header_row.grid(row=0, column=0, sticky='ew', padx=10, pady=(6, 0))
            header_row.grid_columnconfigure(0, weight=1)
            val_var = tk.StringVar(value='-')
            note_var = tk.StringVar(value='')
            ttk.Label(header_row, textvariable=val_var, style='Title.TLabel').grid(row=0, column=0, sticky='w')
            self._add_help_icon(
                header_row, row=0, column=1,
                title_key=h_title_key,
                body_key=h_body_key,
                default_title=default_title,
                default_body=default_body,
                sticky='e',
                padx=(6, 0),
            )
            ttk.Label(card, textvariable=note_var, style='Muted.TLabel').grid(row=1, column=0, sticky='w', padx=10, pady=(0, 8))
            self.rep_card_vars.append((val_var, note_var))

        self.rep_reco_var = tk.StringVar(value=self.tr('insights.reports.recommendations.default', default='Recommendations will appear based on current bottleneck patterns.'))
        self.rep_strategy_var = tk.StringVar(value=self.tr('insights.reports.strategy.default', default='Strategy: no active KM strategy.'))
        self.rep_reco_box = ttk.LabelFrame(frm, text=self.tr('insights.reports.recommendations.title', default='Recommendations'))
        self.rep_reco_box.grid(row=4, column=0, sticky='ew', padx=PADX)
        self.rep_reco_box.grid_columnconfigure(0, weight=1)
        reco_header_inner = ttk.Frame(self.rep_reco_box)
        reco_header_inner.grid(row=0, column=0, sticky='ew', padx=10, pady=(6, 0))
        reco_header_inner.grid_columnconfigure(1, weight=1)
        ttk.Label(
            reco_header_inner,
            text=self.tr('reports.help.recommendations.label', default='Recommendations details'),
            style='Muted.TLabel',
        ).grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            reco_header_inner, row=0, column=1,
            title_key='reports.help.recommendations.title',
            body_key='reports.help.recommendations.body',
            default_title='How recommendations are generated',
            default_body=(
                "Recommendations come from analyzing actor workload patterns:\n\n"
                "- High In count → suggests delegation or backup\n"
                "- High Out count → suggests automation review\n"
                "- Outlier patterns → suggests workflow review\n\n"
                "These are guidelines, not rules. Apply judgment based on your team's context."
            ),
            sticky='w',
        )
        ttk.Label(self.rep_reco_box, textvariable=self.rep_reco_var, justify='left').grid(row=1, column=0, sticky='w', padx=10, pady=8)
        ttk.Label(self.rep_reco_box, textvariable=self.rep_strategy_var, style='Muted.TLabel', justify='left').grid(row=2, column=0, sticky='w', padx=10, pady=(0, 8))

        filters = ttk.LabelFrame(frm, text=self.tr('insights.reports.filters.title', default='Filters'))
        filters.grid(row=5, column=0, sticky='ew', padx=PADX, pady=(8, 8))
        for idx in range(11):
            filters.grid_columnconfigure(idx, weight=1 if idx in (1, 3, 5) else 0)
        ttk.Label(filters, text=self.tr('insights.reports.filter.institution', default='Institution')).grid(row=0, column=0, sticky='w')
        self.rep_inst_cb = ttk.Combobox(filters, state='readonly', width=16)
        self.rep_inst_cb.grid(row=0, column=1, sticky='ew', padx=(4, 12))
        self.rep_inst_cb.bind('<<ComboboxSelected>>', lambda _e: self._on_report_filter_changed())
        ttk.Label(filters, text=self.tr('insights.reports.filter.department', default='Department')).grid(row=0, column=2, sticky='w')
        self.rep_dept_cb = ttk.Combobox(filters, state='readonly', width=16)
        self.rep_dept_cb.grid(row=0, column=3, sticky='ew', padx=(4, 12))
        self.rep_dept_cb.bind('<<ComboboxSelected>>', lambda _e: self._on_report_filter_changed())
        ttk.Label(filters, text=self.tr('insights.reports.filter.employee', default='Employee')).grid(row=0, column=4, sticky='w')
        self.rep_emp_cb = ttk.Combobox(filters, state='readonly', width=16)
        self.rep_emp_cb.grid(row=0, column=5, sticky='ew', padx=(4, 12))
        ttk.Button(filters, text=self.tr('insights.reports.filter.apply', default='Apply'), command=self.apply_report_filters, style='Secondary.TButton').grid(row=0, column=6, padx=(2, 8))
        ttk.Button(filters, text=self.tr('insights.reports.filter.reset', default='Reset'), command=self.reset_report_filters, style='Secondary.TButton').grid(row=0, column=7)

        table_wrap = ttk.Frame(frm)
        table_wrap.grid(row=6, column=0, sticky='nsew', padx=PADX)
        table_wrap.grid_columnconfigure(0, weight=1)
        table_wrap.grid_rowconfigure(0, weight=1)
        cols_b = ('Actor', 'In', 'Out', 'Score')
        bottle_col_labels = {
            'Actor': self.tr('insights.reports.col.actor', default='Actor'),
            'In': self.tr('insights.reports.col.in', default='In'),
            'Out': self.tr('insights.reports.col.out', default='Out'),
            'Score': self.tr('insights.reports.col.score', default='Score'),
        }
        self.tv_bottle = ttk.Treeview(table_wrap, columns=cols_b, show='headings', height=8)
        for c in cols_b:
            self.tv_bottle.heading(c, text=bottle_col_labels.get(c, c), command=lambda col=c: self._sort_bottlenecks(col))
        self.tv_bottle.column('Actor', width=220, anchor='w')
        self.tv_bottle.column('In', width=90, anchor='center')
        self.tv_bottle.column('Out', width=90, anchor='center')
        self.tv_bottle.column('Score', width=100, anchor='center')
        self.tv_bottle.grid(row=0, column=0, sticky='nsew')
        sb_b = ttk.Scrollbar(table_wrap, orient='vertical', command=self.tv_bottle.yview)
        sb_b.grid(row=0, column=1, sticky='ns')
        self.tv_bottle.configure(yscrollcommand=sb_b.set)
        self.tv_bottle.bind('<<TreeviewSelect>>', lambda _e: self._refresh_report_drilldown())

        detail = ttk.Panedwindow(frm, orient='horizontal')
        detail.grid(row=7, column=0, sticky='nsew', padx=PADX, pady=(8, PADY))

        left = ttk.LabelFrame(detail, text=self.tr('insights.reports.task_listing', default='Task listing'))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(0, weight=1)
        cols_t = ('PID', 'Process', 'Employee', 'Category', 'Subtype', 'Label')
        task_col_labels = {
            'PID': self.tr('insights.reports.col.pid', default='PID'),
            'Process': self.tr('insights.reports.col.process', default='Process'),
            'Employee': self.tr('insights.reports.col.employee', default='Employee'),
            'Category': self.tr('insights.reports.col.category', default='Category'),
            'Subtype': self.tr('insights.reports.col.subtype', default='Subtype'),
            'Label': self.tr('insights.reports.col.label', default='Label'),
        }
        self.tv_tasks = ttk.Treeview(left, columns=cols_t, show='headings')
        for c in cols_t:
            self.tv_tasks.heading(c, text=task_col_labels.get(c, c))
        self.tv_tasks.grid(row=0, column=0, sticky='nsew')
        self.tv_tasks.bind('<Double-1>', self._on_report_task_double_click)
        sb_tv_v = ttk.Scrollbar(left, orient='vertical', command=self.tv_tasks.yview)
        sb_tv_v.grid(row=0, column=1, sticky='ns')
        self.tv_tasks.configure(yscrollcommand=sb_tv_v.set)

        right = ttk.LabelFrame(detail, text=self.tr('insights.reports.why_bottleneck', default='Why this actor is a bottleneck'))
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)
        right.grid_rowconfigure(3, weight=1)
        self.rep_why_var = tk.StringVar(value=self.tr('insights.reports.select_actor', default='Select an actor in the Bottlenecks table.'))
        ttk.Label(right, textvariable=self.rep_why_var, style='Muted.TLabel').grid(row=0, column=0, sticky='w', padx=8, pady=(6, 4))

        in_cols = ('Process', 'Handoff', 'Count', 'PID')
        why_in_col_labels = {
            'Process': self.tr('insights.reports.col.process', default='Process'),
            'Handoff': self.tr('insights.reports.col.handoff', default='Handoff'),
            'Count': self.tr('insights.reports.col.count', default='Count'),
            'PID': self.tr('insights.reports.col.pid', default='PID'),
        }
        self.tv_why_in = ttk.Treeview(right, columns=in_cols, show='headings', height=6)
        for col, wd in (('Process', 160), ('Handoff', 180), ('Count', 70), ('PID', 0)):
            self.tv_why_in.heading(col, text=why_in_col_labels.get(col, col))
            self.tv_why_in.column(col, width=wd, anchor='w' if col != 'Count' else 'center', stretch=col != 'PID')
        self.tv_why_in.grid(row=1, column=0, sticky='nsew', padx=8)
        ttk.Button(right, text=self.tr('insights.reports.btn.open_incoming', default='Open selected incoming process'), style='Secondary.TButton', command=lambda: self._open_selected_process_from_tree(self.tv_why_in, 3)).grid(row=2, column=0, sticky='w', padx=8, pady=(4, 8))

        out_cols = ('Handoff', 'Count', 'PID')
        why_out_col_labels = {
            'Handoff': self.tr('insights.reports.col.handoff', default='Handoff'),
            'Count': self.tr('insights.reports.col.count', default='Count'),
            'PID': self.tr('insights.reports.col.pid', default='PID'),
        }
        self.tv_why_out = ttk.Treeview(right, columns=out_cols, show='headings', height=6)
        for col, wd in (('Handoff', 220), ('Count', 70), ('PID', 0)):
            self.tv_why_out.heading(col, text=why_out_col_labels.get(col, col))
            self.tv_why_out.column(col, width=wd, anchor='w' if col != 'Count' else 'center', stretch=col != 'PID')
        self.tv_why_out.grid(row=3, column=0, sticky='nsew', padx=8)
        ttk.Button(right, text=self.tr('insights.reports.btn.open_outgoing', default='Open selected outgoing process'), style='Secondary.TButton', command=lambda: self._open_selected_process_from_tree(self.tv_why_out, 2)).grid(row=4, column=0, sticky='w', padx=8, pady=(4, 8))

        detail.add(left, weight=2)
        detail.add(right, weight=3)

        self.rep_sort_col = 'In'
        self.rep_sort_desc = True
        self._report_employees = []
        self._report_tasks = []
        self._report_handoffs = []
        self._report_rows = []

    def refresh_reports(self):
        active = get_active_strategy()
        if active:
            progress = build_strategy_progress_snapshot(active['id'])
            self.rep_strategy_var.set(
                self.tr(
                    'insights.reports.strategy.link_fmt',
                    default='Strategy link: {title} | Objectives {done}/{total} complete | Overdue {overdue} | Next review {next_review}',
                    title=active.get('title'),
                    done=progress.get('objectives_completed', 0),
                    total=progress.get('objectives_total', 0),
                    overdue=progress.get('objectives_overdue', 0),
                    next_review=active.get('next_review_date') or '—',
                )
            )
        else:
            self.rep_strategy_var.set(self.tr('insights.reports.strategy.no_active', default='Strategy link: no active KM strategy defined yet.'))
        self._report_employees = get_all_employees()
        all_inst = self.tr('insights.reports.all_institutions', default='All Institutions')
        insts = [all_inst] + sorted({ix for _, _, _, _, ix, _ in self._report_employees if ix})
        self.rep_inst_cb['values'] = insts
        if self.rep_inst_cb.get() not in insts:
            self.rep_inst_cb.set(insts[0])
        self._on_report_filter_changed(reset_if_empty=True)
        self.apply_report_filters()

    def toggle_reports_help(self):
        self.rep_help_open.set(not self.rep_help_open.get())
        if self.rep_help_open.get():
            self.rep_help_panel.grid()
        else:
            self.rep_help_panel.grid_remove()

    def _on_report_filter_changed(self, reset_if_empty=False):
        all_inst = self.tr('insights.reports.all_institutions', default='All Institutions')
        all_dept = self.tr('insights.reports.all_departments', default='All Departments')
        all_emp = self.tr('insights.reports.all_employees', default='All Employees')
        inst = self.rep_inst_cb.get() or all_inst
        dept_values = [all_dept] + sorted({
            dp for _, _, _, dp, ix, _ in self._report_employees
            if dp and (inst == all_inst or ix == inst)
        })
        self.rep_dept_cb['values'] = dept_values
        if reset_if_empty or self.rep_dept_cb.get() not in dept_values:
            self.rep_dept_cb.set(dept_values[0])
        dept = self.rep_dept_cb.get() or all_dept
        emp_values = [all_emp] + sorted({
            nm for _, nm, _, dp, ix, _ in self._report_employees
            if nm and (inst == all_inst or ix == inst) and (dept == all_dept or dp == dept)
        })
        self.rep_emp_cb['values'] = emp_values
        if reset_if_empty or self.rep_emp_cb.get() not in emp_values:
            self.rep_emp_cb.set(emp_values[0])

    def reset_report_filters(self):
        self.rep_inst_cb.set(self.tr('insights.reports.all_institutions', default='All Institutions'))
        self._on_report_filter_changed(reset_if_empty=True)
        self.apply_report_filters()

    def _iter_report_process_tasks(self):
        for row in get_all_processes():
            pid = row[0]
            proc = get_process_by_id(pid) or {}
            process_label = f"{proc.get('name') or get_process_name(pid)} [{proc.get('version') or 'v1.0'}] ({proc.get('status') or 'Draft'})"
            tasks = get_tasks_by_process(pid)
            if not tasks:
                continue
            yield pid, process_label, tasks

    def apply_report_filters(self):
        self._on_report_filter_changed()
        all_inst = self.tr('insights.reports.all_institutions', default='All Institutions')
        all_dept = self.tr('insights.reports.all_departments', default='All Departments')
        all_emp = self.tr('insights.reports.all_employees', default='All Employees')
        inst = self.rep_inst_cb.get() or all_inst
        dept = self.rep_dept_cb.get() or all_dept
        emp = self.rep_emp_cb.get() or all_emp

        def task_matches(task):
            if inst != all_inst and task.get('institution') != inst:
                return False
            if dept != all_dept and task.get('department') != dept:
                return False
            if emp != all_emp and task.get('actor') != emp:
                return False
            return True

        tasks, handoffs = [], []
        for pid, process_label, proc_tasks in self._iter_report_process_tasks():
            filtered_tasks = [t for t in proc_tasks if task_matches(t)]
            for t in filtered_tasks:
                tasks.append({'pid': pid, 'process': process_label, **t})
            for a, b in zip(filtered_tasks, filtered_tasks[1:]):
                handoffs.append({'pid': pid, 'process': process_label, 'from': a['actor'], 'to': b['actor']})
        self._report_tasks = tasks
        self._report_handoffs = handoffs
        self._refresh_report_tables()

    def _refresh_report_tables(self):
        indeg, outdeg = {}, {}
        for handoff in self._report_handoffs:
            src, dst = handoff['from'], handoff['to']
            outdeg[src] = outdeg.get(src, 0) + 1
            indeg[dst] = indeg.get(dst, 0) + 1
            indeg.setdefault(src, indeg.get(src, 0))
            outdeg.setdefault(dst, outdeg.get(dst, 0))
        rows = [
            {'actor': actor, 'in': indeg.get(actor, 0), 'out': outdeg.get(actor, 0), 'score': indeg.get(actor, 0) - outdeg.get(actor, 0)}
            for actor in sorted(set(list(indeg.keys()) + list(outdeg.keys())))
        ]
        self._report_rows = rows
        self._sort_bottlenecks(self.rep_sort_col, refresh_only=True)
        self._refresh_summary_and_recommendations(rows)
        self._populate_task_listing()
        self._refresh_report_drilldown()

    def _sort_bottlenecks(self, col, refresh_only=False):
        if not refresh_only:
            if self.rep_sort_col == col:
                self.rep_sort_desc = not self.rep_sort_desc
            else:
                self.rep_sort_col = col
                self.rep_sort_desc = True
        key_map = {'Actor': 'actor', 'In': 'in', 'Out': 'out', 'Score': 'score'}
        col_key = key_map.get(self.rep_sort_col, 'in')
        rows = sorted(self._report_rows, key=lambda r: r[col_key], reverse=self.rep_sort_desc)
        self.tv_bottle.delete(*self.tv_bottle.get_children())
        max_in = max((r['in'] for r in rows), default=0)
        max_out = max((r['out'] for r in rows), default=0)
        self.tv_bottle.tag_configure('max_in', background='#fff3cd')
        self.tv_bottle.tag_configure('max_out', background='#dbeafe')
        self.tv_bottle.tag_configure('max_both', background='#ede9fe')
        for rec in rows:
            tags = ()
            is_in = max_in > 0 and rec['in'] == max_in
            is_out = max_out > 0 and rec['out'] == max_out
            if is_in and is_out:
                tags = ('max_both',)
            elif is_in:
                tags = ('max_in',)
            elif is_out:
                tags = ('max_out',)
            self.tv_bottle.insert('', 'end', values=(rec['actor'], rec['in'], rec['out'], rec['score']), tags=tags)

    def _refresh_summary_and_recommendations(self, rows):
        if not rows:
            for val_var, note_var in self.rep_card_vars:
                val_var.set(self.tr('insights.reports.summary.no_interactions_value', default='No interactions yet'))
                note_var.set(self.tr('insights.reports.summary.no_interactions_hint', default='Add processes with multi-actor tasks.'))
            self.rep_reco_var.set(self.tr('insights.reports.summary.no_interactions', default='No interactions yet. Add processes with multi-actor tasks.'))
            return
        top_in = max(rows, key=lambda r: r['in'])
        top_out = max(rows, key=lambda r: r['out'])
        top_central = max(rows, key=lambda r: r['in'] + r['out'])
        self.rep_card_vars[0][0].set(self.tr('insights.reports.summary.top_in_fmt', default='{actor} · In {count}', actor=top_in['actor'], count=top_in['in']))
        self.rep_card_vars[0][1].set(self.tr('reports.v2.summary.many_depend', default='Many tasks route TO this person.'))
        self.rep_card_vars[1][0].set(self.tr('insights.reports.summary.top_out_fmt', default='{actor} · Out {count}', actor=top_out['actor'], count=top_out['out']))
        self.rep_card_vars[1][1].set(self.tr('reports.v2.summary.hands_off', default='Frequently passes work TO others.'))
        self.rep_card_vars[2][0].set(self.tr('insights.reports.summary.top_central_fmt', default='{actor} · Total {count}', actor=top_central['actor'], count=top_central['in'] + top_central['out']))
        self.rep_card_vars[2][1].set(self.tr('reports.v2.summary.highly_connected', default='Both receives and gives many handoffs.'))

        actor_process_count = {}
        for t in self._report_tasks:
            actor_process_count.setdefault(t['actor'], set()).add(t['pid'])
        recs = []
        if top_in['in'] >= 5:
            recs.append(self.tr('insights.reports.reco.delegate', default='• Consider delegating tasks or adding a backup for {actor}.', actor=top_in['actor']))
        if len(actor_process_count.get(top_in['actor'], set())) >= 3 and top_in['in'] >= 3:
            recs.append(self.tr('insights.reports.reco.standardize', default='• {actor} appears across many processes. Standardize templates / Knowledge Articles for repeated work.', actor=top_in['actor']))
        if top_out['out'] >= 5:
            recs.append(self.tr('insights.reports.reco.routing_load', default='• {actor} has high routing load. Check if routing decisions can be automated or clarified.', actor=top_out['actor']))
        if not recs:
            recs.append(self.tr('insights.reports.reco.balanced', default='• Current handoff load looks balanced. Keep monitoring In and Score trends.'))
        self.rep_reco_var.set('\n'.join(recs))

    def _populate_task_listing(self):
        self.tv_tasks.delete(*self.tv_tasks.get_children())
        for row in self._report_tasks:
            self.tv_tasks.insert('', 'end', values=(
                row['pid'],
                row['process'],
                row['actor'],
                row.get('category') or '',
                row.get('subtype') or '',
                row.get('label') or '',
            ))

    def _refresh_report_drilldown(self):
        self.tv_why_in.delete(*self.tv_why_in.get_children())
        self.tv_why_out.delete(*self.tv_why_out.get_children())
        selected = self.tv_bottle.selection()
        if not selected:
            self.rep_why_var.set(self.tr('insights.reports.select_actor', default='Select an actor in the Bottlenecks table.'))
            return
        actor = self.tv_bottle.item(selected[0], 'values')[0]
        self.rep_why_var.set(self.tr('insights.reports.why_actor_fmt', default='Why {actor}: top incoming and outgoing handoff contributors (Top 5).', actor=actor))
        incoming_counts = {}
        outgoing_counts = {}
        for h in self._report_handoffs:
            if h['to'] == actor:
                key = (h['pid'], h['process'], h['from'], h['to'])
                incoming_counts[key] = incoming_counts.get(key, 0) + 1
            if h['from'] == actor:
                key = (h['pid'], h['process'], h['from'], h['to'])
                outgoing_counts[key] = outgoing_counts.get(key, 0) + 1
        for (pid, process, src, dst), cnt in sorted(incoming_counts.items(), key=lambda item: item[1], reverse=True)[:5]:
            self.tv_why_in.insert('', 'end', values=(process, f'{src} → {dst}', cnt, pid))
        for (pid, process, src, dst), cnt in sorted(outgoing_counts.items(), key=lambda item: item[1], reverse=True)[:5]:
            self.tv_why_out.insert('', 'end', values=(f'{src} → {dst}', cnt, pid))

    def _open_selected_process_from_tree(self, tree, pid_idx):
        sel = tree.selection()
        if not sel:
            return
        vals = tree.item(sel[0], 'values')
        if len(vals) <= pid_idx:
            return
        try:
            pid = int(vals[pid_idx])
        except (TypeError, ValueError):
            return
        self._process_wizard_open_process_form(pid)

    def _on_report_task_double_click(self, _event=None):
        sel = self.tv_tasks.selection()
        if not sel:
            return
        vals = self.tv_tasks.item(sel[0], 'values')
        if not vals:
            return
        try:
            pid = int(vals[0])
        except (TypeError, ValueError):
            return
        self._process_wizard_open_process_form(pid)
    def build_monthly_review_tab(self, parent):
        self._build_monthly_review_tab(parent)

    def build_analysis_tab(self, parent):
        self._build_analysis_tab(parent)

    def _build_dashboard_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)
        frm.grid_rowconfigure(0, weight=0)
        frm.grid_rowconfigure(1, weight=1)

        kpi_wrap = ttk.Frame(frm)
        kpi_wrap.grid(row=0, column=0, sticky='ew', padx=PADX, pady=PADY)
        for col in range(3):
            kpi_wrap.grid_columnconfigure(col, weight=1)

        self.lbl_p = ttk.Label(kpi_wrap, font=('Segoe UI', 16, 'bold'))
        self.lbl_a = ttk.Label(kpi_wrap, font=('Segoe UI', 16, 'bold'))
        self.lbl_t = ttk.Label(kpi_wrap, font=('Segoe UI', 16, 'bold'))
        self.lbl_i = ttk.Label(kpi_wrap, font=('Segoe UI', 16, 'bold'))
        self.lbl_d = ttk.Label(kpi_wrap, font=('Segoe UI', 16, 'bold'))

        self.lbl_p.grid(row=0, column=0, sticky='nsew', padx=6, pady=6)
        self.lbl_a.grid(row=0, column=1, sticky='nsew', padx=6, pady=6)
        self.lbl_t.grid(row=0, column=2, sticky='nsew', padx=6, pady=6)
        self.lbl_i.grid(row=1, column=0, sticky='nsew', padx=6, pady=6)
        self.lbl_d.grid(row=1, column=1, sticky='nsew', padx=6, pady=6)

        table_wrap = ttk.Frame(frm)
        table_wrap.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        table_wrap.grid_rowconfigure(1, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        ttk.Label(table_wrap, text=self.tr('insights.reports.top_actors_title', default='Top Actors by Tasks')).grid(row=0, column=0, sticky='w', pady=(0, 6))
        cols = ('Actor', 'Cnt')
        col_headings = {
            'Actor': self.tr('insights.reports.col.actor', default='Actor'),
            'Cnt': self.tr('insights.reports.col.task_count', default='Tasks'),
        }
        self.tv_top = ttk.Treeview(table_wrap, columns=cols, show='headings', height=8)
        for c in cols:
            self.tv_top.heading(c, text=col_headings[c])
        self.tv_top.grid(row=1, column=0, sticky='nsew')
        tv_sb = ttk.Scrollbar(table_wrap, orient='vertical', command=self.tv_top.yview)
        tv_sb.grid(row=1, column=1, sticky='ns')
        self.tv_top.configure(yscrollcommand=tv_sb.set)

    def refresh_dashboard(self):
        self.lbl_p.config(text=f"{self.tr('home.kpi.processes')}:    {count_processes()}")
        self.lbl_a.config(text=f"{self.tr('home.kpi.actors')}:       {count_actors()}")
        self.lbl_t.config(text=f"{self.tr('home.kpi.tasks')}:        {count_tasks()}")
        self.lbl_i.config(text=f"{self.tr('home.kpi.institutions')}: {count_institutions()}")
        self.lbl_d.config(text=f"{self.tr('home.kpi.departments')}:  {count_departments()}")
        for r in self.tv_top.get_children(): self.tv_top.delete(r)
        for nm, c in get_task_counts_per_actor()[:10]:
            self.tv_top.insert('', 'end', values=(nm,c))

    def _build_monthly_review_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)

        self._build_tab_intro(
            frm,
            'reports.v2.tab.monthly_review.intro',
            'At-a-glance health metrics for the last 30/90 days. Generate evidence packs and snapshots for compliance reviews.',
            row=0,
        )

        body = ttk.Frame(frm, padding=(SPACING['lg'], SPACING['md']))
        body.grid(row=1, column=0, sticky='nsew')
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=0, minsize=340)
        body.grid_rowconfigure(1, weight=1)

        header = ttk.Frame(body)
        header.grid(row=0, column=0, columnspan=2, sticky='ew', pady=(0, SPACING['md']))
        header.grid_columnconfigure(0, weight=1)
        ttk.Label(header, text=self.tr('insights.monthly.title', default='Monthly Review Dashboard'), style='Title.TLabel').grid(row=0, column=0, sticky='w')
        ttk.Label(header, text=self.tr('insights.monthly.subtitle', default='At-a-glance quality, freshness, and workflow health for the last 30/90 days.'), style='Muted.TLabel').grid(row=1, column=0, sticky='w')
        self.monthly_generated_var = tk.StringVar(value=self.tr('insights.monthly.generated.default', default='Generated: —'))
        self.monthly_success_var = tk.StringVar(value=self.tr('insights.monthly.success.default', default='Search success (30d): N/A'))
        ttk.Label(header, textvariable=self.monthly_generated_var, style='Muted.TLabel').grid(row=0, column=1, rowspan=2, sticky='e')

        left = ttk.Frame(body)
        left.grid(row=1, column=0, sticky='nsew', padx=(0, SPACING['md']))
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(0, weight=0)
        left.grid_rowconfigure(1, weight=0)
        left.grid_rowconfigure(2, weight=1)

        right = ttk.Frame(body)
        right.grid(row=1, column=1, sticky='nsew')
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(0, weight=0)
        right.grid_rowconfigure(1, weight=0)
        right.grid_rowconfigure(2, weight=0)
        right.grid_rowconfigure(3, weight=0)

        summary, summary_title = make_section(left, self.tr('insights.monthly.section.kpi_cards', default='Performance Indicators Summary Cards'))
        summary.grid(row=0, column=0, sticky='ew', pady=(0, SECTION_GAP))
        self._attach_section_help(
            summary, summary_title,
            title_key='reports.help.monthly.kpi_summary.title',
            body_key='reports.help.monthly.kpi_summary.body',
            default_title='About Performance Indicators',
            default_body=(
                "These KPIs measure the health of your knowledge management system "
                "over recent periods.\n\n"
                "Each card shows:\n"
                "- Metric name and the time window (30 days or 90 days)\n"
                "- Current value compared to target\n"
                "- Status: Good (target met), Bad (below target), or Info (no target set)\n\n"
                "Click each metric for trend details."
            ),
        )
        self.monthly_kpi_value_vars = {}
        self.monthly_kpi_sub_vars = {}
        self.monthly_kpi_badges = {}
        self.monthly_kpi_cards = {}
        self.monthly_kpi_container = ttk.Frame(summary.content)
        self.monthly_kpi_container.grid(row=0, column=0, sticky='ew')
        self.monthly_kpi_container.grid_columnconfigure(0, weight=1)
        default_val = self.tr('insights.monthly.kpi.default_value', default='N/A')
        default_sub_txt = self.tr('insights.monthly.kpi.default_sub', default='No data yet')
        kpi_items = [
            (
                'success',
                self.tr('reports.v2.kpi.success.title', default='Search Success Rate (last 30 days)'),
                default_val, default_sub_txt,
                'reports.help.monthly.success.title', 'reports.help.monthly.success.body',
                'Search Success Rate',
                (
                    "Percentage of searches that returned results the user found useful "
                    "(clicked or marked helpful).\n\n"
                    "Target: 70%+ — Indicates findability is good.\n"
                    "Below 70% — Investigate metadata gaps and search terms.\n\n"
                    "Source: Search interactions over the last 30 days."
                ),
            ),
            (
                'retrieval',
                self.tr('reports.v2.kpi.retrieval.title', default='Median Retrieval Time (last 30 days)'),
                default_val, default_sub_txt,
                'reports.help.monthly.retrieval.title', 'reports.help.monthly.retrieval.body',
                'Median Retrieval Time',
                (
                    "Time between starting a search and opening a result.\n\n"
                    "Target: Under 5 seconds — Quick decisions.\n"
                    "Above 5s — Search may be slow or results unclear.\n"
                    "Above 15s — Investigate UI or content quality."
                ),
            ),
            (
                'freshness',
                self.tr('reports.v2.kpi.freshness.title', default='Freshness Rate (last 30 days)'),
                default_val, default_sub_txt,
                'reports.help.monthly.freshness.title', 'reports.help.monthly.freshness.body',
                'Freshness Rate',
                (
                    "Percentage of published assets reviewed within their scheduled "
                    "review period.\n\n"
                    "Target: 90%+ — Knowledge stays current.\n"
                    "Below 90% — Schedule review of outdated items."
                ),
            ),
            (
                'throughput',
                self.tr('reports.v2.kpi.throughput.title', default='Validation Throughput (last 90 days)'),
                default_val, default_sub_txt,
                'reports.help.monthly.throughput.title', 'reports.help.monthly.throughput.body',
                'Validation Throughput',
                (
                    "Average days from draft submission to publication.\n\n"
                    "Lower is better — faster review cycles.\n"
                    "Above 7 days — investigate review bottlenecks."
                ),
            ),
            (
                'retrieval_type',
                self.tr('reports.v2.kpi.retrieval_type.title', default='Median Retrieval Time by Type'),
                default_val, default_sub_txt,
                'reports.help.monthly.retrieval_type.title', 'reports.help.monthly.retrieval_type.body',
                'Median Retrieval by Type',
                (
                    "Compares retrieval time across asset types:\n\n"
                    "- Process — usually longer (more content)\n"
                    "- Decision Record — should be fast\n"
                    "- Knowledge Article — should be fast\n\n"
                    "Significant differences indicate metadata or UI issues."
                ),
            ),
            (
                'ka_helpful',
                self.tr('reports.v2.kpi.ka_helpful.title', default='Knowledge Article Helpfulness Rate (last 30 days)'),
                default_val, default_sub_txt,
                'reports.help.monthly.ka_helpful.title', 'reports.help.monthly.ka_helpful.body',
                'Knowledge Article Helpfulness Rate',
                (
                    "Percentage of Knowledge Articles users marked Helpful vs Not helpful.\n\n"
                    "Target: 80%+ helpful.\n"
                    "Lower indicates content quality or relevance issues."
                ),
            ),
        ]
        for (key, title, default_value, default_sub,
             h_title_key, h_body_key, h_default_title, h_default_body) in kpi_items:
            value_var = tk.StringVar(value=default_value)
            sub_var = tk.StringVar(value=default_sub)
            card = make_card(
                self.monthly_kpi_container,
                title=title,
                value=value_var,
                subtitle=sub_var,
                style='secondary',
                badge_text=self.tr('insights.monthly.badge.info', default='Info'),
                badge_style='info',
            )
            self._attach_card_help(
                card,
                title_key=h_title_key,
                body_key=h_body_key,
                default_title=h_default_title,
                default_body=h_default_body,
            )
            self.monthly_kpi_value_vars[key] = value_var
            self.monthly_kpi_sub_vars[key] = sub_var
            self.monthly_kpi_badges[key] = getattr(card, 'badge_label', None)
            self.monthly_kpi_cards[key] = card
        self._layout_monthly_kpi_cards()

        # Retrieval time breakdown (replaces "P xx | A xx | K xx" cryptic format)
        breakdown_section, _ = make_section(left, self.tr('reports.v2.retrieval_breakdown.title', default='Median Retrieval Time by Type'))
        breakdown_section.grid(row=1, column=0, sticky='ew', pady=(0, SECTION_GAP))
        breakdown_section.grid_columnconfigure(0, weight=1)
        breakdown_box = ttk.Frame(breakdown_section.content)
        breakdown_box.grid(row=0, column=0, sticky='ew')
        breakdown_box.grid_columnconfigure(1, weight=1)
        self.monthly_retrieval_breakdown_vars = {}
        breakdown_rows = [
            ('Process', self.tr('reports.v2.retrieval_breakdown.process', default='Process')),
            ('ADR', self.tr('reports.v2.retrieval_breakdown.adr', default='ADR (Decision Record)')),
            ('KA', self.tr('reports.v2.retrieval_breakdown.ka', default='Knowledge Article')),
        ]
        for idx, (key, label) in enumerate(breakdown_rows):
            ttk.Label(breakdown_box, text=f'• {label}').grid(row=idx, column=0, sticky='w', padx=(0, SPACING['md']), pady=2)
            v = tk.StringVar(value=default_val)
            ttk.Label(breakdown_box, textvariable=v, font=('Segoe UI', 10, 'bold')).grid(row=idx, column=1, sticky='w', pady=2)
            self.monthly_retrieval_breakdown_vars[key] = v

        # Trend chart section (replaces duplicate bar charts) - shows last 6 months trend
        bars, _ = make_section(left, self.tr('reports.v2.trend.title', default='Performance Trend (last 6 months)'))
        bars.grid(row=2, column=0, sticky='nsew', pady=(0, SECTION_GAP))
        bars.grid_columnconfigure(0, weight=1)
        bars.content.grid_columnconfigure(0, weight=1)
        bars.content.grid_rowconfigure(0, weight=1)
        self.monthly_trend_canvas_frame = ttk.Frame(bars.content, height=240)
        self.monthly_trend_canvas_frame.grid(row=0, column=0, sticky='nsew')
        self.monthly_trend_canvas_frame.grid_columnconfigure(0, weight=1)
        self.monthly_trend_canvas_frame.grid_rowconfigure(0, weight=1)
        self.monthly_trend_label_var = tk.StringVar(
            value=self.tr('reports.v2.trend.placeholder', default='Trend will appear once monthly snapshots are available.')
        )
        ttk.Label(
            self.monthly_trend_canvas_frame,
            textvariable=self.monthly_trend_label_var,
            style='Muted.TLabel',
            wraplength=560,
            justify='left',
        ).grid(row=0, column=0, sticky='nw', padx=8, pady=8)
        self.monthly_trend_image_label = None

        # Keep progress vars accessible for backward-compatible refresh code paths
        self.monthly_progress_success = tk.DoubleVar(value=0)
        self.monthly_progress_freshness = tk.DoubleVar(value=0)
        self.monthly_progress_ka_helpful = tk.DoubleVar(value=0)
        self.monthly_progress_sub_vars = {
            'success': tk.StringVar(value=''),
            'freshness': tk.StringVar(value=''),
            'ka_helpful': tk.StringVar(value=''),
        }

        status_box, _ = make_section(left, self.tr('insights.monthly.section.status', default="This month's status distribution"))
        status_box.grid(row=3, column=0, sticky='nsew')
        status_box.content.grid_rowconfigure(0, weight=1)
        status_col_labels = {
            'status': self.tr('insights.monthly.col.status', default='Status'),
            'current': self.tr('insights.monthly.col.current', default='Current'),
            'delta': self.tr('insights.monthly.col.delta', default='Delta'),
        }
        self.monthly_status_tree = ttk.Treeview(status_box.content, columns=('status', 'current', 'delta'), show='headings', height=4)
        for col, width, anchor in (('status', 140, 'w'), ('current', 90, 'center'), ('delta', 90, 'center')):
            self.monthly_status_tree.heading(col, text=status_col_labels.get(col, col.title()))
            self.monthly_status_tree.column(col, width=width, anchor=anchor, stretch=(col == 'status'))
        self.monthly_status_tree.grid(row=0, column=0, sticky='ew')
        status_box.content.grid_columnconfigure(0, weight=1)
        self.monthly_counts_var = tk.StringVar(value=self.tr('insights.monthly.counts.default', default='Counts — Published: 0 | Draft: 0 | Under Review: 0 | Retired: 0'))
        ttk.Label(status_box.content, textvariable=self.monthly_counts_var, style='Muted.TLabel').grid(row=1, column=0, sticky='w', pady=(SPACING['sm'], 0))

        rec_box, rec_box_title = make_section(right, self.tr('insights.monthly.section.recommendations', default='Action Recommendations'))
        rec_box.grid(row=0, column=0, sticky='ew', pady=(0, SECTION_GAP))
        rec_box.grid_columnconfigure(0, weight=1)
        self._attach_section_help(
            rec_box, rec_box_title,
            title_key='reports.help.monthly.recommendations.title',
            body_key='reports.help.monthly.recommendations.body',
            default_title='About recommendations',
            default_body=(
                "Recommendations are auto-generated based on metric thresholds:\n\n"
                "- Below target metrics trigger improvement suggestions\n"
                "- Pattern anomalies trigger investigation prompts\n"
                "- Compliance gaps trigger evidence pack reminders\n\n"
                "Use these as starting points, not mandates. Click each recommendation "
                "to navigate to the relevant action."
            ),
        )
        self.monthly_reco_container = ttk.Frame(rec_box.content)
        self.monthly_reco_container.grid(row=0, column=0, sticky='ew')

        # Refresh KPIs primary button (separate from export menu)
        ttk.Button(
            right,
            text=self.tr('insights.monthly.btn.refresh', default='Refresh Performance Indicators'),
            command=self.refresh_monthly_review,
            style='Action.TButton',
        ).grid(row=1, column=0, sticky='ew', pady=(0, SECTION_GAP))

        # Export menu - single dropdown grouping all 4 export buttons
        export_section, _ = make_section(right, self.tr('reports.v2.export.title', default='Export'))
        export_section.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))
        export_section.grid_columnconfigure(0, weight=1)
        self.monthly_export_menu_btn = ttk.Menubutton(
            export_section.content,
            text=self.tr('reports.v2.export.menu', default='Export ▼'),
            style='Secondary.TButton',
        )
        self.monthly_export_menu_btn.grid(row=0, column=0, sticky='ew')
        export_menu = tk.Menu(self.monthly_export_menu_btn, tearoff=0)
        export_menu.add_command(
            label=self.tr('insights.monthly.btn.export_csv', default='Export Monthly Review (CSV)'),
            command=self.export_monthly_review_csv,
        )
        export_menu.add_command(
            label=self.tr('reports.v2.export.gov_csv', default='Export Governance Compliance Snapshot (CSV)'),
            command=self.export_governance_snapshot,
        )
        export_menu.add_command(
            label=self.tr('insights.monthly.btn.export_unified', default='Export Unified Governance Snapshot (JSON)'),
            command=self.export_unified_governance_snapshot,
        )
        export_menu.add_command(
            label=self.tr('insights.monthly.btn.export_framework', default='Export Framework Implementation Summary (JSON)'),
            command=self.export_framework_implementation_summary,
        )
        self.monthly_export_menu_btn['menu'] = export_menu

        # Data coverage as collapsed tooltip with "?" icon
        coverage_row = ttk.Frame(right)
        coverage_row.grid(row=3, column=0, sticky='ew')
        coverage_row.grid_columnconfigure(0, weight=1)
        ttk.Label(
            coverage_row,
            text=self.tr('insights.monthly.data_coverage', default='Data coverage'),
            style='Muted.TLabel',
        ).grid(row=0, column=0, sticky='w')
        # Track current coverage counts so the help popup can show live numbers.
        self._monthly_coverage_counts = {'r': 0, 'q': 0, 'k': 0}

        def _open_coverage_help(_event=None):
            counts = self._monthly_coverage_counts
            default_body_template = (
                "Metrics are calculated from available data in the system:\n\n"
                "- Search responses (30d): {r} — search interactions logged\n"
                "- Retrieval samples (30d): {q} — opened items measured\n"
                "- Knowledge Article feedback (30d): {k} — feedback submissions\n\n"
                "If counts are very low, metrics may not be statistically reliable. "
                "Encourage team usage to improve data quality."
            )
            self._show_reports_help_popup(
                title_key='reports.help.monthly.coverage.title',
                body_key='reports.help.monthly.coverage.body_fmt',
                default_title='Data Coverage',
                default_body=default_body_template.format(r=counts['r'], q=counts['q'], k=counts['k']),
                body_kwargs={'r': counts['r'], 'q': counts['q'], 'k': counts['k']},
            )

        coverage_muted_fg = get_muted_foreground()
        coverage_accent_fg = get_theme_color('primary', '#2563eb')
        coverage_help = ttk.Label(
            coverage_row, text='?', cursor='hand2',
            font=('Segoe UI', 10, 'bold'), foreground=coverage_muted_fg,
        )
        coverage_help.grid(row=0, column=1, sticky='e', padx=(SPACING['sm'], 0))
        coverage_help.bind('<Button-1>', _open_coverage_help)
        coverage_help.bind('<Enter>', lambda _e: coverage_help.configure(foreground=coverage_accent_fg))
        coverage_help.bind('<Leave>', lambda _e: coverage_help.configure(foreground=coverage_muted_fg))
        Tooltip(coverage_help, self.tr(
            'reports.help.monthly.coverage.tooltip',
            default='Click for details on the data backing these metrics.',
        ))
        self.monthly_coverage_var = tk.StringVar(value=self.tr('insights.monthly.coverage.default', default='Data coverage: Search responses (30d): 0 | Retrieval samples (30d): 0 | Knowledge Article feedback (30d): 0'))
        self.monthly_info_var = tk.StringVar(value=self.tr('insights.monthly.info.not_enough', default='Not enough activity data yet. Run searches and capture feedback to populate this view.'))
        self._monthly_coverage_tooltip = Tooltip(coverage_help, '')
        self._monthly_coverage_help_widget = coverage_help

        body.bind('<Configure>', self._on_monthly_resize, add='+')

    def _build_monthly_progress_row(self, parent, row, title, value_var, subtitle_var, bootstyle):
        wrap = ttk.Frame(parent)
        wrap.grid(row=row, column=0, sticky='ew', pady=(0, SPACING['sm']))
        wrap.grid_columnconfigure(0, weight=1)
        ttk.Label(wrap, text=title).grid(row=0, column=0, sticky='w')
        ttk.Label(wrap, textvariable=subtitle_var, style='Muted.TLabel').grid(row=0, column=1, sticky='e')
        ttk.Progressbar(wrap, variable=value_var, maximum=100, bootstyle=bootstyle, length=220).grid(row=1, column=0, columnspan=2, sticky='ew', pady=(SPACING['xs'], 0), ipady=4)

    def _monthly_card_columns(self):
        width = self.monthly_kpi_container.winfo_width() if hasattr(self, 'monthly_kpi_container') else 0
        if width >= 980:
            return 3
        if width >= 620:
            return 2
        return 1

    def _layout_monthly_kpi_cards(self):
        if not hasattr(self, 'monthly_kpi_container'):
            return
        cards = list(self.monthly_kpi_cards.values()) if hasattr(self, 'monthly_kpi_cards') else []
        if not cards:
            return
        cols = self._monthly_card_columns()
        for i in range(6):
            self.monthly_kpi_container.grid_columnconfigure(i, weight=0)
        for col in range(cols):
            self.monthly_kpi_container.grid_columnconfigure(col, weight=1)
        for idx, card in enumerate(cards):
            row, col = divmod(idx, cols)
            card.grid(row=row, column=col, sticky='nsew', padx=(0, CARD_GAP if col < cols - 1 else 0), pady=(0, CARD_GAP))

    def _on_monthly_resize(self, _event=None):
        self._layout_monthly_kpi_cards()

    def _monthly_badge_for_metric(self, metric_name, value):
        info_txt = self.tr('insights.monthly.badge.info', default='Info')
        good_txt = self.tr('insights.monthly.badge.good', default='Good')
        warn_txt = self.tr('insights.monthly.badge.warning', default='Warning')
        bad_txt = self.tr('insights.monthly.badge.bad', default='Bad')
        above_txt = self.tr('reports.v2.badge.above_target', default='Above target')
        below_txt = self.tr('reports.v2.badge.below_target', default='Below target')
        meet_txt = self.tr('reports.v2.badge.meeting_target', default='Meeting target')
        too_slow_txt = self.tr('reports.v2.badge.too_slow', default='Above target — too slow')
        if value is None:
            return info_txt, 'info'
        if metric_name == 'search_success':
            if value >= 80:
                return above_txt, 'success'
            if value >= 50:
                return meet_txt, 'warning'
            return below_txt, 'danger'
        if metric_name == 'freshness':
            if value >= 90:
                return above_txt, 'success'
            if value >= 70:
                return meet_txt, 'warning'
            return below_txt, 'danger'
        if metric_name == 'retrieval_median':
            if value <= 4:
                return self.tr('reports.v2.badge.fast', default='Within target'), 'success'
            if value <= 8:
                return warn_txt, 'warning'
            return too_slow_txt, 'danger'
        if metric_name == 'throughput_days':
            if value <= 7:
                return self.tr('reports.v2.badge.fast', default='Within target'), 'success'
            if value <= 21:
                return warn_txt, 'warning'
            return bad_txt, 'danger'
        return info_txt, 'info'

    def _load_previous_month_counts(self):
        conn = get_connection()
        c = conn.cursor()
        table = c.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('monthly_review_snapshots', 'monthly_snapshots') LIMIT 1"
        ).fetchone()
        if not table:
            return None
        table_name = table[0]
        columns = {row[1] for row in c.execute(f'PRAGMA table_info({table_name})').fetchall()}
        required = {'published_count', 'draft_count', 'under_review_count', 'retired_count'}
        if not required.issubset(columns):
            return None
        ts_col = 'snapshot_month' if 'snapshot_month' in columns else ('created_at' if 'created_at' in columns else None)
        if not ts_col:
            return None
        try:
            row = c.execute(
                f"SELECT published_count, draft_count, under_review_count, retired_count FROM {table_name} ORDER BY {ts_col} DESC LIMIT 1"
            ).fetchone()
        except sqlite3.Error:
            return None
        if not row:
            return None
        return {'Published': row[0] or 0, 'Draft': row[1] or 0, 'Under Review': row[2] or 0, 'Retired': row[3] or 0}

    def _load_monthly_trend_data(self):
        """Return up to last 6 months of (period, success%, freshness%, ka_helpful%) snapshots."""
        try:
            conn = get_connection()
            c = conn.cursor()
            row = c.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name IN ('monthly_review_snapshots', 'monthly_snapshots') LIMIT 1"
            ).fetchone()
            if not row:
                return []
            table = row[0]
            cols = {r[1] for r in c.execute(f'PRAGMA table_info({table})').fetchall()}
            ts_col = 'snapshot_month' if 'snapshot_month' in cols else ('created_at' if 'created_at' in cols else None)
            if not ts_col:
                return []
            value_cols = []
            for cand in ('search_success_rate', 'freshness_rate', 'ka_helpful_rate_30d'):
                if cand in cols:
                    value_cols.append(cand)
            if not value_cols:
                return []
            q = f"SELECT {ts_col}, {', '.join(value_cols)} FROM {table} ORDER BY {ts_col} DESC LIMIT 6"
            rows = c.execute(q).fetchall()
            rows = list(reversed(rows))
            data = []
            for r in rows:
                rec = {'period': r[0]}
                for idx, col in enumerate(value_cols, start=1):
                    rec[col] = r[idx]
                data.append(rec)
            return data
        except Exception:
            return []

    def _render_monthly_trend_chart(self):
        if not hasattr(self, 'monthly_trend_canvas_frame'):
            return
        data = self._load_monthly_trend_data()
        for child in self.monthly_trend_canvas_frame.winfo_children():
            child.destroy()
        if not data or len(data) < 2:
            ttk.Label(
                self.monthly_trend_canvas_frame,
                text=self.tr('reports.v2.trend.placeholder', default='Trend will appear once monthly snapshots are available.'),
                style='Muted.TLabel',
                wraplength=560,
                justify='left',
            ).grid(row=0, column=0, sticky='nw', padx=8, pady=8)
            return
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            from PIL import ImageTk
            fig, ax = plt.subplots(figsize=(6.0, 2.6), dpi=90)
            periods = [d.get('period') or '' for d in data]
            x = list(range(len(periods)))
            for label_key, col_name, color in (
                (self.tr('reports.v2.trend.legend.success', default='Search success'), 'search_success_rate', '#2563eb'),
                (self.tr('reports.v2.trend.legend.freshness', default='Freshness'), 'freshness_rate', '#10b981'),
                (self.tr('reports.v2.trend.legend.ka_helpful', default='KA helpfulness'), 'ka_helpful_rate_30d', '#f59e0b'),
            ):
                ys = [d.get(col_name) for d in data]
                ys_clean = [(xi, y) for xi, y in zip(x, ys) if y is not None]
                if not ys_clean:
                    continue
                xi_clean, y_clean = zip(*ys_clean)
                ax.plot(xi_clean, y_clean, marker='o', label=label_key, color=color, linewidth=2)
            ax.set_xticks(x)
            ax.set_xticklabels(periods, rotation=30, ha='right', fontsize=8)
            ax.set_ylabel('%')
            ax.set_ylim(0, 105)
            ax.grid(True, alpha=0.3)
            ax.legend(loc='lower left', fontsize=8, frameon=False)
            fig.tight_layout()
            import io
            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=90)
            plt.close(fig)
            buf.seek(0)
            from PIL import Image as PILImage
            img = PILImage.open(buf)
            tk_img = ImageTk.PhotoImage(img)
            label = ttk.Label(self.monthly_trend_canvas_frame, image=tk_img)
            label.image = tk_img  # prevent GC
            label.grid(row=0, column=0, sticky='nsew', padx=4, pady=4)
            self.monthly_trend_image_label = label
        except Exception as exc:
            ttk.Label(
                self.monthly_trend_canvas_frame,
                text=self.tr('reports.v2.trend.error', default='Could not render trend chart: {error}', error=str(exc)),
                style='Muted.TLabel',
                wraplength=560,
                justify='left',
            ).grid(row=0, column=0, sticky='nw', padx=8, pady=8)

    def _render_monthly_recommendations(self, recommendations):
        for child in self.monthly_reco_container.winfo_children():
            child.destroy()
        if not recommendations:
            ttk.Label(self.monthly_reco_container, text=self.tr('insights.monthly.reco.healthy', default='✅ Metrics look healthy. Keep the current cadence and monitoring.'), wraplength=380).grid(row=0, column=0, sticky='w')
            return
        for idx, rec in enumerate(recommendations):
            row = ttk.Frame(self.monthly_reco_container)
            row.grid(row=idx, column=0, sticky='ew', pady=4)
            row.grid_columnconfigure(0, weight=1)
            ttk.Label(row, text=f"{rec['icon']} {rec['text']}", wraplength=330).grid(row=0, column=0, sticky='w')
            nav_page = rec.get('target_page')
            if nav_page:
                nav_widget = self.make_nav_label(
                    row,
                    rec['button_text'],
                    nav_page,
                    rec.get('target_tab'),
                )
                nav_widget.grid(row=0, column=1, sticky='e', padx=(8, 0))
            else:
                ttk.Button(row, text=rec['button_text'], style='Link.TButton', command=rec['command']).grid(row=0, column=1, sticky='e', padx=(8, 0))

    def refresh_monthly_review(self):
        if not hasattr(self, 'monthly_success_var'):
            return
        snap = get_monthly_review_snapshot()
        self._monthly_snapshot = snap

        na_text = self.tr('insights.monthly.kpi.default_value', default='N/A')

        def fmt_pct(value):
            return na_text if value is None else f'{value:.1f}%'

        def fmt_num(value, suffix=''):
            return na_text if value is None else f'{value:.2f}{suffix}'

        success = snap.get('search_success_rate')
        retrieval = snap.get('median_retrieval_seconds')
        freshness = snap.get('freshness_rate')
        throughput = snap.get('avg_validation_throughput_days')
        by_type = snap.get('median_retrieval_by_asset_type', {})
        ka_helpful = snap.get('ka_helpful_rate_30d')

        self.monthly_generated_var.set(self.tr('insights.monthly.generated.fmt', default='Generated: {timestamp}', timestamp=time.strftime('%Y-%m-%d %H:%M:%S')))
        self.monthly_success_var.set(self.tr(
            'insights.monthly.success.fmt',
            default='Search success (30d): {pct} [{count} responses]',
            pct=fmt_pct(success),
            count=snap.get('feedback_count_30d', 0),
        ))

        self.monthly_kpi_value_vars['success'].set(fmt_pct(success))
        self.monthly_kpi_sub_vars['success'].set(self.tr(
            'reports.v2.kpi.success.sub',
            default='Target: 70% | Window: last 30 days',
        ))
        self.monthly_kpi_value_vars['retrieval'].set(fmt_num(retrieval, 's'))
        self.monthly_kpi_sub_vars['retrieval'].set(self.tr(
            'reports.v2.kpi.retrieval.sub',
            default='Target: under 5s | Window: last 30 days',
        ))
        self.monthly_kpi_value_vars['freshness'].set(fmt_pct(freshness))
        self.monthly_kpi_sub_vars['freshness'].set(self.tr(
            'reports.v2.kpi.freshness.sub',
            default='Target: 90% | Window: last 30 days',
        ))
        self.monthly_kpi_value_vars['throughput'].set(fmt_num(throughput, ' days'))
        self.monthly_kpi_sub_vars['throughput'].set(self.tr(
            'reports.v2.kpi.throughput.sub',
            default='Target: under 7 days | Window: last 90 days',
        ))
        # Compact aggregate value for retrieval-by-type card; full breakdown lives in dedicated section.
        self.monthly_kpi_value_vars['retrieval_type'].set(
            self.tr(
                'reports.v2.kpi.retrieval_type.value',
                default='P {p} · A {a} · K {k}',
                p=fmt_num(by_type.get('Process'), 's'),
                a=fmt_num(by_type.get('ADR'), 's'),
                k=fmt_num(by_type.get('KA'), 's'),
            )
        )
        self.monthly_kpi_sub_vars['retrieval_type'].set(self.tr(
            'reports.v2.kpi.retrieval_type.sub',
            default='Process / ADR (Decision Record) / Knowledge Article',
        ))
        self.monthly_kpi_value_vars['ka_helpful'].set(fmt_pct(ka_helpful))
        self.monthly_kpi_sub_vars['ka_helpful'].set(self.tr(
            'reports.v2.kpi.ka_helpful.sub',
            default='Target: 80% | Window: last 30 days',
        ))

        # Update plain-language retrieval breakdown cards
        if hasattr(self, 'monthly_retrieval_breakdown_vars'):
            self.monthly_retrieval_breakdown_vars['Process'].set(fmt_num(by_type.get('Process'), 's'))
            self.monthly_retrieval_breakdown_vars['ADR'].set(fmt_num(by_type.get('ADR'), 's'))
            self.monthly_retrieval_breakdown_vars['KA'].set(fmt_num(by_type.get('KA'), 's'))

        info_txt = self.tr('insights.monthly.badge.info', default='Info')
        badge_map = {
            'success': self._monthly_badge_for_metric('search_success', success),
            'retrieval': self._monthly_badge_for_metric('retrieval_median', retrieval),
            'freshness': self._monthly_badge_for_metric('freshness', freshness),
            'throughput': self._monthly_badge_for_metric('throughput_days', throughput),
            'retrieval_type': (info_txt, 'info'),
            'ka_helpful': (info_txt, 'info' if ka_helpful is None else 'primary'),
        }
        for key, (txt, bootstyle) in badge_map.items():
            if self.monthly_kpi_badges.get(key):
                self.monthly_kpi_badges[key].configure(text=txt, bootstyle=bootstyle)

        self.monthly_progress_success.set(max(0, min(100, success or 0)))
        self.monthly_progress_freshness.set(max(0, min(100, freshness or 0)))
        self.monthly_progress_ka_helpful.set(max(0, min(100, ka_helpful or 0)))
        self.monthly_progress_sub_vars['success'].set(fmt_pct(success) if success is not None else self.tr('insights.monthly.progress.success.no_data', default='Not enough search feedback yet. Run searches and collect feedback.'))
        self.monthly_progress_sub_vars['freshness'].set(fmt_pct(freshness) if freshness is not None else self.tr('insights.monthly.progress.freshness.no_data', default='No published process data is available yet.'))
        self.monthly_progress_sub_vars['ka_helpful'].set(fmt_pct(ka_helpful) if ka_helpful is not None else self.tr('insights.monthly.progress.ka_helpful.no_data', default='Not enough Knowledge Article feedback yet. Open Knowledge Article results and capture feedback.'))

        counts = snap.get('counts', {})
        self.monthly_counts_var.set(self.tr(
            'insights.monthly.counts.fmt',
            default='Counts — Published: {published} | Draft: {draft} | Under Review: {under_review} | Retired: {retired}',
            published=counts.get('Published', 0),
            draft=counts.get('Draft', 0),
            under_review=counts.get('Under Review', 0),
            retired=counts.get('Retired', 0),
        ))
        previous_counts = self._load_previous_month_counts()
        for row in self.monthly_status_tree.get_children():
            self.monthly_status_tree.delete(row)
        for status in ('Published', 'Draft', 'Under Review', 'Retired'):
            current = counts.get(status, 0)
            if previous_counts is None:
                delta = '—'
            else:
                diff = current - previous_counts.get(status, 0)
                delta = f"{diff:+d}"
            self.monthly_status_tree.insert('', 'end', values=(self.tr_status(status), current, delta))

        responses_count = snap.get('feedback_count_30d', 0)
        retrieval_count = snap.get('retrieval_samples_30d', 0)
        ka_count = snap.get('ka_feedback_count_30d', 0)
        total_points = responses_count + retrieval_count + ka_count
        self.monthly_coverage_var.set(self.tr(
            'insights.monthly.coverage.fmt',
            default='Data coverage: Search responses (30d): {responses} | Retrieval samples (30d): {retrieval} | Knowledge Article feedback (30d): {ka}',
            responses=responses_count,
            retrieval=retrieval_count,
            ka=ka_count,
        ))
        if total_points == 0:
            self.monthly_info_var.set(self.tr('insights.monthly.info.not_enough', default='Not enough activity data yet. Run searches and capture feedback to populate this view.'))
        else:
            self.monthly_info_var.set(snap.get('freshness_rule', 'Fresh = next_review_date is NULL or today <= next_review_date'))
        # Update the data-coverage hover tooltip
        if hasattr(self, '_monthly_coverage_tooltip') and self._monthly_coverage_tooltip is not None:
            self._monthly_coverage_tooltip.text = self.tr(
                'reports.v2.coverage.tooltip',
                default='Based on {n} data points covering the last 30 days (search responses: {r}, retrieval samples: {q}, KA feedback: {k}).',
                n=total_points,
                r=responses_count,
                q=retrieval_count,
                k=ka_count,
            )
        # Track current coverage counts so the help popup shows live data.
        if hasattr(self, '_monthly_coverage_counts'):
            self._monthly_coverage_counts['r'] = responses_count
            self._monthly_coverage_counts['q'] = retrieval_count
            self._monthly_coverage_counts['k'] = ka_count

        # Render the trend chart for the last 6 months
        self._render_monthly_trend_chart()

        recommendations = []
        if success is not None and success < 80:
            recommendations.append({
                'icon': '🔎',
                'text': self.tr('insights.monthly.reco.findability.text', default='Improve findability: add tags/synonyms to top 5 assets with low search success.'),
                'button_text': self.tr('insights.monthly.reco.findability.btn', default='Open Search'),
                'command': lambda: self.show_page('Search'),
                'target_page': 'Search',
            })
        if freshness is not None and freshness < 90:
            overdue = max(0, snap.get('published_total', 0) - snap.get('published_fresh_count', 0))
            recommendations.append({
                'icon': '🗓️',
                'text': self.tr('insights.monthly.reco.overdue.text', default='Review overdue assets: {count} items are past next_review_date.', count=overdue),
                'button_text': self.tr('insights.monthly.reco.overdue.btn', default='Open Knowledge Assets'),
                'command': lambda: self.show_model('Knowledge Assets'),
                'target_page': 'Model',
                'target_tab': 'Knowledge Assets',
            })
        if retrieval is not None and retrieval > 4:
            recommendations.append({
                'icon': '⚡',
                'text': self.tr('insights.monthly.reco.retrieval.text', default='Optimize search ranking or add Knowledge Articles for repeated slow-to-open queries.'),
                'button_text': self.tr('insights.monthly.reco.retrieval.btn', default='Open Model → Process Form'),
                'command': lambda: self.show_model('Process Form'),
                'target_page': 'Model',
                'target_tab': 'Process Form',
            })
        if throughput is not None and throughput > 7:
            recommendations.append({
                'icon': '🧭',
                'text': self.tr('insights.monthly.reco.throughput.text', default='Reduce review bottleneck: assign additional reviewers and monitor approvals.'),
                'button_text': self.tr('insights.monthly.reco.throughput.btn', default='Open Admin → Audit Log'),
                'command': lambda: self.show_admin('Audit Log'),
                'target_page': 'Administration',
                'target_tab': 'Audit Log',
            })
        self._render_monthly_recommendations(recommendations)

    def export_monthly_review_csv(self):
        snap = getattr(self, '_monthly_snapshot', None) or get_monthly_review_snapshot()
        out = filedialog.asksaveasfilename(
            title=self.tr('insights.monthly.export.title', default='Export Monthly Review'),
            defaultextension='.csv',
            filetypes=[
                (self.tr('insights.filetype.csv', default='CSV files'), '*.csv'),
                (self.tr('insights.filetype.all', default='All files'), '*.*'),
            ],
            initialfile=f"monthly_review_{time.strftime('%Y%m%d')}.csv",
        )
        if not out:
            return

        with open(out, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['generated_at', time.strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow(['window', 'last_30_days_for_search_and_retrieval'])
            writer.writerow(['search_success_rate_pct', snap.get('search_success_rate')])
            writer.writerow(['median_retrieval_seconds', snap.get('median_retrieval_seconds')])
            writer.writerow(['freshness_rate_pct', snap.get('freshness_rate')])
            writer.writerow(['freshness_rule', snap.get('freshness_rule')])
            writer.writerow(['avg_validation_throughput_days_last_90d', snap.get('avg_validation_throughput_days')])
            writer.writerow(['feedback_count_30d', snap.get('feedback_count_30d')])
            writer.writerow(['retrieval_samples_30d', snap.get('retrieval_samples_30d')])
            by_type = snap.get('median_retrieval_by_asset_type', {})
            writer.writerow(['median_retrieval_seconds_process', by_type.get('Process')])
            writer.writerow(['median_retrieval_seconds_adr', by_type.get('ADR')])
            writer.writerow(['median_retrieval_seconds_ka', by_type.get('KA')])
            writer.writerow(['ka_helpful_rate_30d_pct', snap.get('ka_helpful_rate_30d')])
            writer.writerow(['published_fresh_count', snap.get('published_fresh_count')])
            writer.writerow(['published_total', snap.get('published_total')])
            counts = snap.get('counts', {})
            writer.writerow(['published_count', counts.get('Published', 0)])
            writer.writerow(['draft_count', counts.get('Draft', 0)])
            writer.writerow(['under_review_count', counts.get('Under Review', 0)])
            writer.writerow(['retired_count', counts.get('Retired', 0)])
        messagebox.showinfo(
            self.tr('insights.dialog.monthly_review_title', default='Monthly Review'),
            self.tr('insights.dialog.csv_exported_to', default='CSV exported to:\n{path}', path=out),
        )

    def export_governance_queue_report(self, queue_type='Validation Queue'):
        queue_type = queue_type or 'Validation Queue'
        filename = queue_type.lower().replace(' ', '_').replace('/', '_')
        out = filedialog.asksaveasfilename(
            title=self.tr('insights.export.queue.title', default='Export Queue Report'),
            defaultextension='.csv',
            filetypes=[
                (self.tr('insights.filetype.csv', default='CSV files'), '*.csv'),
                (self.tr('insights.filetype.all', default='All files'), '*.*'),
            ],
            initialfile=f"queue_{filename}_{time.strftime('%Y%m%d')}.csv",
        )
        if not out:
            return
        try:
            export_queue_evidence(queue_type, out, actor_id=self.current_user_actor_id)
        except Exception as exc:
            return messagebox.showerror(
                self.tr('insights.dialog.queue_export_title', default='Queue Export'),
                self.tr('insights.dialog.export_failed', default='Export failed\n{error}', error=exc),
            )
        messagebox.showinfo(
            self.tr('insights.dialog.queue_export_title', default='Queue Export'),
            self.tr('insights.dialog.queue_exported_to', default='Queue report exported to\n{path}', path=out),
        )

    def export_governance_snapshot(self):
        out = filedialog.asksaveasfilename(
            title=self.tr('insights.export.gov_snapshot.title', default='Export Governance Compliance Snapshot'),
            defaultextension='.md',
            filetypes=[
                (self.tr('insights.filetype.markdown', default='Markdown'), '*.md'),
                (self.tr('insights.filetype.all', default='All files'), '*.*'),
            ],
            initialfile=f"governance_snapshot_{time.strftime('%Y%m%d')}.md",
        )
        if not out:
            return
        try:
            export_governance_compliance_snapshot(out, actor_id=self.current_user_actor_id)
            snap = build_governance_compliance_snapshot(actor_id=self.current_user_actor_id)
        except Exception as exc:
            return messagebox.showerror(
                self.tr('insights.dialog.governance_snapshot_title', default='Governance Snapshot'),
                self.tr('insights.dialog.export_failed', default='Export failed\n{error}', error=exc),
            )
        messagebox.showinfo(
            self.tr('insights.dialog.governance_snapshot_title', default='Governance Snapshot'),
            self.tr(
                'insights.dialog.governance_snapshot_exported_to',
                default='Snapshot exported to\n{path}\n\nPublished: {published}\nOverdue: {overdue}\nReturned: {returned}',
                path=out,
                published=snap.get('total_published_items'),
                overdue=snap.get('overdue_reviews_count'),
                returned=snap.get('returned_for_changes_count'),
            ),
        )

    def export_unified_governance_snapshot(self):
        out = filedialog.asksaveasfilename(
            title=self.tr('insights.export.unified.title', default='Export Unified Governance Snapshot'),
            defaultextension='.json',
            filetypes=[
                (self.tr('insights.filetype.json', default='JSON'), '*.json'),
                (self.tr('insights.filetype.all', default='All files'), '*.*'),
            ],
            initialfile=f"unified_governance_snapshot_{time.strftime('%Y%m%d')}.json",
        )
        if not out:
            return
        try:
            export_unified_governance_snapshot_file(out, actor_id=self.current_user_actor_id)
        except Exception as exc:
            return messagebox.showerror(
                self.tr('insights.dialog.unified_snapshot_title', default='Unified Snapshot'),
                self.tr('insights.dialog.export_failed', default='Export failed\n{error}', error=exc),
            )
        messagebox.showinfo(
            self.tr('insights.dialog.unified_snapshot_title', default='Unified Snapshot'),
            self.tr('insights.dialog.unified_snapshot_exported_to', default='Unified governance snapshot exported to\n{path}', path=out),
        )

    def export_framework_implementation_summary(self):
        out = filedialog.asksaveasfilename(
            title=self.tr('insights.export.framework.title', default='Export Framework Implementation Summary'),
            defaultextension='.json',
            filetypes=[
                (self.tr('insights.filetype.json', default='JSON'), '*.json'),
                (self.tr('insights.filetype.all', default='All files'), '*.*'),
            ],
            initialfile=f"framework_implementation_summary_{time.strftime('%Y%m%d')}.json",
        )
        if not out:
            return
        try:
            export_framework_implementation_summary_file(out, actor_id=self.current_user_actor_id)
        except Exception as exc:
            return messagebox.showerror(
                self.tr('insights.dialog.framework_summary_title', default='Framework Summary'),
                self.tr('insights.dialog.export_failed', default='Export failed\n{error}', error=exc),
            )
        messagebox.showinfo(
            self.tr('insights.dialog.framework_summary_title', default='Framework Summary'),
            self.tr('insights.dialog.framework_summary_exported_to', default='Framework implementation summary exported to\n{path}', path=out),
        )

    def _build_analysis_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)
        frm.grid_rowconfigure(2, weight=2)
        frm.grid_rowconfigure(4, weight=1)
        frm.grid_rowconfigure(6, weight=1)

        self._build_tab_intro(
            frm,
            'reports.v2.tab.analysis.intro',
            'Visualize knowledge handoffs between actors and processes. Identify communication patterns and process complexity.',
            row=0,
        )

        self.analysis_scope_var = tk.StringVar(value=self.tr('insights.analysis.scope.global', default='Global'))
        self.analysis_inst_var = tk.StringVar()
        self.analysis_dept_var = tk.StringVar()
        self.analysis_proc_var = tk.StringVar()
        self.analysis_threshold_var = tk.IntVar(value=1)
        self.analysis_legend_var = tk.StringVar(value=self.tr('insights.analysis.legend.default', default='Heatmap shows handoffs from row actor → column actor.'))
        self._analysis_scope_cache = {}
        self._analysis_last_payload = {}

        filters = ttk.Frame(frm)
        filters.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, 6))
        for col in range(12):
            filters.grid_columnconfigure(col, weight=0)
        filters.grid_columnconfigure(11, weight=1)

        ttk.Label(filters, text=self.tr('insights.analysis.filter.scope', default='Scope:')).grid(row=0, column=0, sticky='w', padx=(0, 4))
        self.analysis_scope_cb = ttk.Combobox(
            filters,
            textvariable=self.analysis_scope_var,
            state='readonly',
            width=16,
            values=(
                self.tr('insights.analysis.scope.global', default='Global'),
                self.tr('insights.analysis.scope.by_institution', default='By Institution'),
                self.tr('insights.analysis.scope.by_department', default='By Department'),
                self.tr('insights.analysis.scope.by_process', default='By Process'),
            ),
        )
        self.analysis_scope_cb.grid(row=0, column=1, sticky='w', padx=(0, 8))

        ttk.Label(filters, text=self.tr('insights.analysis.filter.institution', default='Institution:')).grid(row=0, column=2, sticky='w', padx=(0, 4))
        self.analysis_inst_cb = ttk.Combobox(filters, textvariable=self.analysis_inst_var, state='readonly', width=18)
        self.analysis_inst_cb.grid(row=0, column=3, sticky='w', padx=(0, 8))

        ttk.Label(filters, text=self.tr('insights.analysis.filter.department', default='Department:')).grid(row=0, column=4, sticky='w', padx=(0, 4))
        self.analysis_dept_cb = ttk.Combobox(filters, textvariable=self.analysis_dept_var, state='readonly', width=18)
        self.analysis_dept_cb.grid(row=0, column=5, sticky='w', padx=(0, 8))

        ttk.Label(filters, text=self.tr('insights.analysis.filter.process', default='Process:')).grid(row=0, column=6, sticky='w', padx=(0, 4))
        self.analysis_proc_cb = ttk.Combobox(filters, textvariable=self.analysis_proc_var, state='readonly', width=24)
        self.analysis_proc_cb.grid(row=0, column=7, sticky='w', padx=(0, 8))

        ttk.Label(filters, text=self.tr('insights.analysis.filter.min_count', default='Min count:')).grid(row=0, column=8, sticky='w', padx=(0, 4))
        self.analysis_threshold_spn = ttk.Spinbox(filters, from_=1, to=999, textvariable=self.analysis_threshold_var, width=6)
        self.analysis_threshold_spn.grid(row=0, column=9, sticky='w', padx=(0, 8))

        ttk.Button(filters, text=self.tr('insights.analysis.btn.refresh', default='Refresh'), width=10, command=lambda: self.refresh_analysis(force_refresh=True)).grid(row=0, column=10, sticky='w')

        heat_wrap = ttk.Frame(frm)
        heat_wrap.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        heat_wrap.columnconfigure(0, weight=4)
        heat_wrap.columnconfigure(1, weight=2)
        heat_wrap.rowconfigure(1, weight=1)

        heat_title_row = ttk.Frame(heat_wrap)
        heat_title_row.grid(row=0, column=0, sticky='w', pady=(0, 4))
        ttk.Label(heat_title_row, text=self.tr('insights.analysis.heatmap.title', default='Analysis Heatmap'), style='Title.TLabel').grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            heat_title_row, row=0, column=1,
            title_key='reports.help.analysis.heatmap.title',
            body_key='reports.help.analysis.heatmap.body',
            default_title='Reading the Heatmap',
            default_body=(
                "This heatmap shows how often work passes from one person (row) to "
                "another (column).\n\n"
                "How to read it:\n"
                "- Darker color = more handoffs\n"
                "- Diagonal cells = self-loops (same person handling consecutive steps)\n"
                "- Empty cells = no handoffs between those people\n\n"
                "What to look for:\n"
                "- Bright row = person who hands off to many others (coordinator)\n"
                "- Bright column = person who receives many handoffs (potential bottleneck)\n"
                "- Dense diagonals = isolated workflows\n"
                "- Scattered patterns = healthy collaboration"
            ),
        )
        self.heat_ctrl = ttk.Frame(heat_wrap)
        self.heat_ctrl.grid(row=0, column=1, sticky='e', pady=(0, 4))
        for txt, cmd in (
            (self.tr('insights.analysis.btn.fit', default='Fit'), lambda: self.heat_viewer.fit_to_window()),
            ('100%', lambda: self.heat_viewer.set_zoom(1.0)),
            ('+', lambda: self.heat_viewer.set_zoom(self.heat_viewer._scale * 1.1)),
            ('−', lambda: self.heat_viewer.set_zoom(self.heat_viewer._scale * 0.9)),
            (self.tr('insights.analysis.btn.reset', default='Reset'), lambda: self.heat_viewer.reset_pan()),
        ):
            ttk.Button(self.heat_ctrl, text=txt, width=7, command=cmd).pack(side=tk.LEFT, padx=2)

        self.heat_viewer = ImageCanvasViewer(heat_wrap, bg=self._canvas_bg(), show_toolbar=False)
        self.heat_viewer.grid(row=1, column=0, sticky='nsew', padx=(0, 8))
        self.heat_canvas = self.heat_viewer.canvas

        legend = ttk.LabelFrame(heat_wrap, text=self.tr('insights.analysis.legend.notes', default='Legend & Notes'))
        legend.grid(row=1, column=1, sticky='nsew')
        legend.columnconfigure(0, weight=1)
        ttk.Label(legend, textvariable=self.analysis_legend_var, justify='left', wraplength=320).grid(row=0, column=0, sticky='nw', padx=8, pady=8)

        pairs_title_row = ttk.Frame(frm)
        pairs_title_row.grid(row=3, column=0, sticky='w', padx=PADX)
        ttk.Label(pairs_title_row, text=self.tr('insights.analysis.top_pairs', default='Top Interaction Pairs')).grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            pairs_title_row, row=0, column=1,
            title_key='reports.help.analysis.pairs.title',
            body_key='reports.help.analysis.pairs.body',
            default_title='About interaction pairs',
            default_body=(
                "Pairs of people who frequently exchange work in the same processes.\n\n"
                "High counts indicate:\n"
                "- Tight coordination — usually good\n"
                "- Single relationship dependency — risky if one person leaves\n"
                "- Specialized teams — review if handoffs add value\n\n"
                "Click 'Examples' to see which processes generate these handoffs."
            ),
        )
        pairs_wrap = ttk.Frame(frm)
        pairs_wrap.grid(row=4, column=0, sticky='nsew', padx=PADX, pady=(4, PADY))
        pairs_wrap.grid_columnconfigure(0, weight=1)
        pairs_wrap.grid_rowconfigure(0, weight=1)
        pair_cols = ('Rank', 'From', 'To', 'Count', 'Examples')
        pair_col_labels = {
            'Rank': self.tr('insights.analysis.col.rank', default='Rank'),
            'From': self.tr('insights.analysis.col.from', default='From'),
            'To': self.tr('insights.analysis.col.to', default='To'),
            'Count': self.tr('insights.analysis.col.count', default='Count'),
            'Examples': self.tr('insights.analysis.col.examples', default='Examples'),
        }
        self.tv_top_pairs = ttk.Treeview(pairs_wrap, columns=pair_cols, show='headings', height=8)
        for col, w in (('Rank', 60), ('From', 180), ('To', 180), ('Count', 80), ('Examples', 360)):
            self.tv_top_pairs.heading(col, text=pair_col_labels.get(col, col))
            self.tv_top_pairs.column(col, width=w, anchor='w')
        self.tv_top_pairs.grid(row=0, column=0, sticky='nsew')
        self.tv_top_pairs_scroll = ttk.Scrollbar(pairs_wrap, orient='vertical', command=self.tv_top_pairs.yview)
        self.tv_top_pairs_scroll.grid(row=0, column=1, sticky='ns')
        self.tv_top_pairs.configure(yscrollcommand=self.tv_top_pairs_scroll.set)

        complexity_header = ttk.Frame(frm)
        complexity_header.grid(row=5, column=0, sticky='ew', padx=PADX)
        complexity_header.grid_columnconfigure(2, weight=1)
        ttk.Label(complexity_header, text=self.tr('insights.analysis.complexity', default='Process Complexity')).grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            complexity_header, row=0, column=1,
            title_key='reports.v2.complexity.help.title',
            body_key='reports.v2.complexity.help.body',
            default_title='Process Complexity Scoring',
            default_body=(
                "Complexity is measured by:\n\n"
                "- Length — number of tasks in the process\n"
                "- Distinct Actors — number of different people involved\n"
                "- Handoffs — number of times work passes between actors\n\n"
                "Patterns to watch:\n"
                "- Long + few actors = potential bottleneck (one person doing too much)\n"
                "- Long + many handoffs = coordination overhead (slow execution)\n"
                "- Short + many actors = unclear ownership\n\n"
                "High complexity scores are candidates for process simplification."
            ),
            tooltip_key='reports.v2.complexity.help.tooltip',
            default_tooltip='Click to learn how to read complexity scores.',
        )

        complexity_wrap = ttk.Frame(frm)
        complexity_wrap.grid(row=6, column=0, sticky='nsew', padx=PADX, pady=(4, PADY))
        complexity_wrap.grid_columnconfigure(0, weight=1)
        complexity_wrap.grid_rowconfigure(0, weight=1)
        cols = ('PID', 'Process Name', 'Status', 'Length', 'Distinct Actors', 'Handoffs', 'Classification')
        complexity_col_labels = {
            'PID': self.tr('insights.analysis.col.pid', default='PID'),
            'Process Name': self.tr('insights.analysis.col.process_name', default='Process Name'),
            'Status': self.tr('insights.analysis.col.status', default='Status'),
            'Length': self.tr('insights.analysis.col.length', default='Length'),
            'Distinct Actors': self.tr('insights.analysis.col.distinct_actors', default='Distinct Actors'),
            'Handoffs': self.tr('insights.analysis.col.handoffs', default='Handoffs'),
            'Classification': self.tr('insights.analysis.col.classification', default='Classification'),
        }
        self.tv_paths = ttk.Treeview(complexity_wrap, columns=cols, show='headings', height=10)
        for col, w in (('PID', 60), ('Process Name', 240), ('Status', 110), ('Length', 80), ('Distinct Actors', 120), ('Handoffs', 90), ('Classification', 110)):
            self.tv_paths.heading(col, text=complexity_col_labels.get(col, col))
            self.tv_paths.column(col, width=w, anchor='w')
        self.tv_paths.grid(row=0, column=0, sticky='nsew')
        self.tv_paths_scroll = ttk.Scrollbar(complexity_wrap, orient='vertical', command=self.tv_paths.yview)
        self.tv_paths_scroll.grid(row=0, column=1, sticky='ns')
        self.tv_paths.configure(yscrollcommand=self.tv_paths_scroll.set)
        ttk.Button(complexity_wrap, text=self.tr('insights.analysis.btn.open_selected', default='Open Selected Process'), command=self._open_selected_analysis_process).grid(row=1, column=0, sticky='e', pady=(6, 0))

        # Hover tooltips on the complexity columns explaining what they mean.
        self._bind_treeview_header_tooltip(
            self.tv_paths,
            {
                'Length': self.tr('reports.v2.complexity.col.length.tooltip', default='Number of tasks in the process'),
                'Distinct Actors': self.tr('reports.v2.complexity.col.distinct_actors.tooltip', default='Number of different people involved'),
                'Handoffs': self.tr('reports.v2.complexity.col.handoffs.tooltip', default='Number of times work passes between actors'),
            },
        )

        self.analysis_scope_cb.bind('<<ComboboxSelected>>', self._on_analysis_scope_changed)
        self.analysis_inst_cb.bind('<<ComboboxSelected>>', self._on_analysis_filter_changed)
        self.analysis_dept_cb.bind('<<ComboboxSelected>>', self._on_analysis_filter_changed)
        self.analysis_proc_cb.bind('<<ComboboxSelected>>', self._on_analysis_filter_changed)
        self.analysis_threshold_spn.bind('<Return>', lambda _e: self.refresh_analysis())
        self.tv_paths.bind('<Double-1>', lambda _e: self._open_selected_analysis_process())
        self.tv_top_pairs.bind('<Double-1>', lambda _e: self._open_selected_pair_detail())

        self._refresh_analysis_filter_options()
        self._on_analysis_scope_changed()
        self._graph_placeholder(self.heat_viewer)

    def _refresh_analysis_filter_options(self):
        institutions = get_all_institutions()
        self.analysis_inst_cb['values'] = institutions
        if institutions and self.analysis_inst_var.get() not in institutions:
            self.analysis_inst_var.set(institutions[0])

        processes = [(pid, nm) for pid, nm, *_ in get_all_processes()]
        proc_values = [f'{pid}: {name}' for pid, name in processes]
        self.analysis_proc_cb['values'] = proc_values
        if proc_values and self.analysis_proc_var.get() not in proc_values:
            self.analysis_proc_var.set(proc_values[0])

        self._refresh_analysis_department_values()

    def _refresh_analysis_department_values(self):
        scope = self.analysis_scope_var.get()
        inst = self.analysis_inst_var.get().strip()
        by_department = self.tr('insights.analysis.scope.by_department', default='By Department')
        if scope == by_department and inst:
            departments = get_departments_by_institution(inst)
        else:
            departments = get_all_departments()
        self.analysis_dept_cb['values'] = departments
        if departments and self.analysis_dept_var.get() not in departments:
            self.analysis_dept_var.set(departments[0])

    def _on_analysis_scope_changed(self, _event=None):
        scope = self.analysis_scope_var.get()
        by_institution = self.tr('insights.analysis.scope.by_institution', default='By Institution')
        by_department = self.tr('insights.analysis.scope.by_department', default='By Department')
        by_process = self.tr('insights.analysis.scope.by_process', default='By Process')
        self._refresh_analysis_department_values()
        self.analysis_inst_cb.configure(state='readonly' if scope in (by_institution, by_department) else 'disabled')
        self.analysis_dept_cb.configure(state='readonly' if scope == by_department else 'disabled')
        self.analysis_proc_cb.configure(state='readonly' if scope == by_process else 'disabled')
        self.refresh_analysis()

    def _on_analysis_filter_changed(self, _event=None):
        by_department = self.tr('insights.analysis.scope.by_department', default='By Department')
        if self.analysis_scope_var.get() == by_department:
            self._refresh_analysis_department_values()
        self.refresh_analysis()

    def _analysis_scope_key(self):
        scope = self.analysis_scope_var.get()
        by_institution = self.tr('insights.analysis.scope.by_institution', default='By Institution')
        by_department = self.tr('insights.analysis.scope.by_department', default='By Department')
        by_process = self.tr('insights.analysis.scope.by_process', default='By Process')
        threshold = max(1, int(self.analysis_threshold_var.get() or 1))
        inst = self.analysis_inst_var.get().strip() if scope in (by_institution, by_department) else ''
        dept = self.analysis_dept_var.get().strip() if scope == by_department else ''
        proc = self.analysis_proc_var.get().strip() if scope == by_process else ''
        return scope, inst, dept, proc, threshold

    def _analysis_scope_match(self, scope, tasks, inst, dept, proc_pid, pid):
        by_institution = self.tr('insights.analysis.scope.by_institution', default='By Institution')
        by_department = self.tr('insights.analysis.scope.by_department', default='By Department')
        by_process = self.tr('insights.analysis.scope.by_process', default='By Process')
        if scope == by_process:
            return proc_pid == pid
        if scope == by_institution:
            return any((t.get('institution') or '').strip() == inst for t in tasks)
        if scope == by_department:
            if inst and not any((t.get('institution') or '').strip() == inst for t in tasks):
                return False
            return any((t.get('department') or '').strip() == dept for t in tasks)
        return True

    def _compute_analysis_payload(self, scope_key):
        scope, inst, dept, proc_value, threshold = scope_key
        by_process = self.tr('insights.analysis.scope.by_process', default='By Process')
        proc_pid = None
        if scope == by_process:
            try:
                proc_pid = int(proc_value.split(':', 1)[0])
            except (TypeError, ValueError, AttributeError):
                proc_pid = None

        process_rows = []
        pair_counts = {}
        pair_examples = {}
        complexity_rows = []

        for pid, name, _desc, status, classification, *_ in get_all_processes():
            tasks = get_tasks_by_process(pid)
            if not tasks or not self._analysis_scope_match(scope, tasks, inst, dept, proc_pid, pid):
                continue

            actors = [t.get('actor') or '' for t in tasks]
            actor_keys = [t.get('actor_id') or t.get('actor') for t in tasks]
            handoffs = 0
            for idx in range(1, len(tasks)):
                prev_actor = actor_keys[idx - 1]
                curr_actor = actor_keys[idx]
                if curr_actor != prev_actor:
                    handoffs += 1
                pair = (actors[idx - 1], actors[idx])
                pair_counts[pair] = pair_counts.get(pair, 0) + 1
                pair_examples.setdefault(pair, set()).add(f'{pid}:{name}')

            complexity_rows.append({
                'pid': pid,
                'name': name,
                'status': status,
                'length': len(tasks),
                'distinct_actors': len({a for a in actor_keys if a not in (None, '')}),
                'handoffs': handoffs,
                'classification': classification or 'Internal',
            })

        filtered_pairs = [
            (pair, cnt) for pair, cnt in pair_counts.items() if cnt >= threshold
        ]
        filtered_pairs.sort(key=lambda item: item[1], reverse=True)
        interactions = [{'from': src, 'to': dst, 'weight': cnt} for (src, dst), cnt in filtered_pairs]
        total_interactions = sum(cnt for _pair, cnt in filtered_pairs)

        complexity_rows.sort(key=lambda r: (-r['handoffs'], -r['length'], r['name']))

        process_rows = []
        for rank, ((src, dst), cnt) in enumerate(filtered_pairs[:20], start=1):
            examples = sorted(pair_examples.get((src, dst), set()))[:3]
            process_rows.append((rank, src, dst, cnt, ', '.join(examples)))

        return {
            'interactions': interactions,
            'total_interactions': total_interactions,
            'top_pairs_rows': process_rows,
            'pair_examples': pair_examples,
            'complexity_rows': complexity_rows,
        }

    def _open_selected_pair_detail(self):
        sel = self.tv_top_pairs.selection()
        if not sel:
            return
        vals = self.tv_top_pairs.item(sel[0], 'values')
        if len(vals) < 4:
            return
        messagebox.showinfo(
            self.tr('insights.dialog.top_pair_title', default='Top Interaction Pair'),
            self.tr('insights.dialog.top_pair_detail', default='From: {src}\nTo: {dst}\nCount: {count}\nExamples: {examples}', src=vals[1], dst=vals[2], count=vals[3], examples=vals[4]),
        )

    def _open_selected_analysis_process(self):
        sel = self.tv_paths.selection()
        if not sel:
            return
        vals = self.tv_paths.item(sel[0], 'values')
        if not vals:
            return
        try:
            pid = int(vals[0])
        except (TypeError, ValueError):
            return
        self._process_wizard_open_process_form(pid)

    def refresh_analysis(self, force_refresh=False):
        if force_refresh:
            self._analysis_scope_cache.clear()

        scope_key = self._analysis_scope_key()
        payload = self._analysis_scope_cache.get(scope_key)
        if payload is None:
            payload = self._compute_analysis_payload(scope_key)
            self._analysis_scope_cache[scope_key] = payload
        self._analysis_last_payload = payload

        legend_lines = [
            self.tr('insights.analysis.legend.default', default='Heatmap shows handoffs from row actor → column actor.'),
            self.tr('insights.analysis.legend.darker', default='Darker = more frequent.'),
            self.tr('insights.analysis.legend.diagonal', default='Diagonal = self (same actor consecutive steps).'),
            self.tr('insights.analysis.legend.total_fmt', default='Total interactions counted in this scope: {total}', total=payload.get('total_interactions', 0)),
        ]
        self.analysis_legend_var.set('\n'.join(legend_lines))

        interactions = payload.get('interactions', [])
        if not interactions:
            self._graph_placeholder(self.heat_viewer, self.tr('insights.analysis.no_interactions', default='No interactions for this scope/threshold.'))
        else:
            cache_key = ('analysis_heatmap',) + scope_key

            def render_heatmap():
                cached = self.cache.heatmap_cache.get(cache_key)
                if cached is not None:
                    return cached
                img = generate_heatmap_image(interactions)
                self.cache.heatmap_cache[cache_key] = img
                return img

            async_render(
                self,
                self.heat_canvas,
                render_heatmap,
                loading_text=self.tr('insights.analysis.loading', default='Computing heatmap…'),
                on_error=lambda exc: self._graph_error(self.tr('insights.analysis.heatmap_error', default='Heatmap Error'), exc, self.heat_viewer),
            )

        self.tv_top_pairs.delete(*self.tv_top_pairs.get_children())
        for row in payload.get('top_pairs_rows', []):
            self.tv_top_pairs.insert('', 'end', values=row)

        self.tv_paths.delete(*self.tv_paths.get_children())
        for row in payload.get('complexity_rows', []):
            self.tv_paths.insert('', 'end', values=(
                row['pid'],
                row['name'],
                row['status'],
                row['length'],
                row['distinct_actors'],
                row['handoffs'],
                row['classification'],
            ))

    # -----------------------------------------------------------------------
    # KPI Dashboard Tab
    # -----------------------------------------------------------------------

    def _build_kpi_dashboard_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)
        frm.grid_rowconfigure(4, weight=1)

        self._build_tab_intro(
            frm,
            'reports.v2.tab.kpi_dashboard.intro',
            'Track KPI performance against targets over time. Record monthly readings to monitor progress.',
            row=0,
        )

        # Header row
        header = ttk.Frame(frm)
        header.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, 0))
        header.grid_columnconfigure(2, weight=1)
        title_row = ttk.Frame(header)
        title_row.grid(row=0, column=0, columnspan=3, sticky='w')
        ttk.Label(title_row, text=self.tr('insights.kpi.title', default='Performance Indicators (KPIs) Target vs Actual Dashboard'), style='Title.TLabel').grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            title_row, row=0, column=1,
            title_key='reports.help.kpi_dashboard.title',
            body_key='reports.help.kpi_dashboard.body',
            default_title='About the KPI Dashboard',
            default_body=(
                "Track Performance Indicators (KPIs) over time. Each row shows one "
                "period's reading for one metric.\n\n"
                "Workflow:\n"
                "1. Define KPIs in the Strategy page (Performance Indicator Targets tab)\n"
                "2. Record actual readings here each review period\n"
                "3. The Gap column shows distance from target — negative means below target\n\n"
                "Color coding:\n"
                "- Red rows: actual is significantly below target\n"
                "- White rows: at or near target\n"
                "- Green rows: exceeding target"
            ),
        )
        ttk.Label(
            header,
            text=self.tr('insights.kpi.subtitle', default='Track recorded Performance Indicator actuals against targets. Rows in red missed their target; green met or exceeded it.'),
            style='Muted.TLabel',
        ).grid(row=1, column=0, columnspan=3, sticky='w')

        # Summary cards (best, worst, most improved)
        summary_row = ttk.Frame(frm)
        summary_row.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(SPACING['md'], 0))
        for idx in range(3):
            summary_row.grid_columnconfigure(idx, weight=1)
        self.kpi_summary_vars = {
            'best': (tk.StringVar(value='—'), tk.StringVar(value=self.tr('reports.v2.kpi.summary.no_data', default='No data yet'))),
            'worst': (tk.StringVar(value='—'), tk.StringVar(value=self.tr('reports.v2.kpi.summary.no_data', default='No data yet'))),
            'improved': (tk.StringVar(value='—'), tk.StringVar(value=self.tr('reports.v2.kpi.summary.no_data', default='No data yet'))),
        }
        summary_card_specs = [
            ('best', self.tr('reports.v2.kpi.summary.best.title', default='Best performing metric')),
            ('worst', self.tr('reports.v2.kpi.summary.worst.title', default='Worst performing metric')),
            ('improved', self.tr('reports.v2.kpi.summary.improved.title', default='Most improved this period')),
        ]
        for idx, (key, title) in enumerate(summary_card_specs):
            card = ttk.LabelFrame(summary_row, text=title)
            card.grid(row=0, column=idx, sticky='nsew', padx=(0 if idx == 0 else SPACING['sm'], 0))
            ttk.Label(card, textvariable=self.kpi_summary_vars[key][0], font=('Segoe UI', 12, 'bold')).grid(row=0, column=0, sticky='w', padx=10, pady=(8, 2))
            ttk.Label(card, textvariable=self.kpi_summary_vars[key][1], style='Muted.TLabel', wraplength=240, justify='left').grid(row=1, column=0, sticky='w', padx=10, pady=(0, 8))

        # Filters + action bar
        controls = ttk.Frame(frm)
        controls.grid(row=3, column=0, sticky='ew', padx=PADX, pady=(SPACING['md'], SPACING['sm']))
        for col in range(9):
            controls.grid_columnconfigure(col, weight=0)
        controls.grid_columnconfigure(8, weight=1)

        period_label = ttk.Label(controls, text=self.tr('insights.kpi.filter.period', default='Period:'))
        period_label.grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            controls, row=0, column=1,
            title_key='reports.help.kpi_dashboard.filter_period.title',
            body_key='reports.help.kpi_dashboard.filter_period.body',
            default_title='Period filter',
            default_body=(
                "Select a specific reporting period to filter the table. "
                "Periods follow YYYY-MM format."
            ),
            padx=(2, 4),
        )
        self.kpi_period_cb = ttk.Combobox(controls, state='readonly', width=14)
        self.kpi_period_cb.grid(row=0, column=2, sticky='w', padx=(4, 12))
        self.kpi_period_cb.bind('<<ComboboxSelected>>', lambda _e: self.refresh_kpi_dashboard())

        metric_label = ttk.Label(controls, text=self.tr('insights.kpi.filter.metric', default='Metric:'))
        metric_label.grid(row=0, column=3, sticky='w')
        self._add_help_icon(
            controls, row=0, column=4,
            title_key='reports.help.kpi_dashboard.filter_metric.title',
            body_key='reports.help.kpi_dashboard.filter_metric.body',
            default_title='Metric filter',
            default_body=(
                "Filter to show only readings for a specific metric. "
                "Useful for trend analysis."
            ),
            padx=(2, 4),
        )
        self.kpi_metric_cb = ttk.Combobox(controls, state='readonly', width=22)
        self.kpi_metric_cb.grid(row=0, column=5, sticky='w', padx=(4, 12))
        self.kpi_metric_cb.bind('<<ComboboxSelected>>', lambda _e: self.refresh_kpi_dashboard())

        ttk.Button(
            controls, text=self.tr('insights.kpi.action.reset_filters', default='Reset Filters'), style='Secondary.TButton',
            command=self._reset_kpi_filters,
        ).grid(row=0, column=6, padx=(0, 8))

        self.kpi_record_btn = ttk.Button(
            controls, text=self.tr('insights.kpi.action.record', default='Record Performance Indicator'), style='Action.TButton',
            command=self._open_record_kpi_dialog,
        )
        self.kpi_record_btn.grid(row=0, column=7, sticky='e')
        self._add_help_icon(
            controls, row=0, column=8,
            title_key='reports.help.kpi_dashboard.record_button.title',
            body_key='reports.help.kpi_dashboard.record_button.body',
            default_title='Record Performance Indicator',
            default_body=(
                "Open a form to record a new KPI reading. You'll need: period, metric, "
                "actual value, and optional notes."
            ),
            sticky='w',
            padx=(6, 0),
        )

        # Treeview
        tree_wrap = ttk.Frame(frm)
        tree_wrap.grid(row=4, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        tree_wrap.grid_columnconfigure(0, weight=1)
        tree_wrap.grid_rowconfigure(0, weight=1)

        kpi_cols = ('Period', 'Metric', 'Target', 'Actual', 'Unit', 'Gap', 'Notes', 'Recorded By')
        kpi_col_labels = {
            'Period': self.tr('insights.kpi.col.period', default='Period'),
            'Metric': self.tr('insights.kpi.col.metric', default='Metric'),
            'Target': self.tr('insights.kpi.col.target', default='Target'),
            'Actual': self.tr('insights.kpi.col.actual', default='Actual'),
            'Unit': self.tr('insights.kpi.col.unit', default='Unit'),
            'Gap': self.tr('insights.kpi.col.gap', default='Gap'),
            'Notes': self.tr('insights.kpi.col.notes', default='Notes'),
            'Recorded By': self.tr('insights.kpi.col.recorded_by', default='Recorded By'),
        }
        self.tv_kpi_actuals = ttk.Treeview(tree_wrap, columns=kpi_cols, show='headings')
        for col, width in (
            ('Period', 90), ('Metric', 200), ('Target', 80), ('Actual', 80),
            ('Unit', 80), ('Gap', 80), ('Notes', 260), ('Recorded By', 120),
        ):
            self.tv_kpi_actuals.heading(col, text=kpi_col_labels.get(col, col))
            self.tv_kpi_actuals.column(
                col, width=width,
                anchor='center' if col in ('Target', 'Actual', 'Gap') else 'w',
            )
        self.tv_kpi_actuals.grid(row=0, column=0, sticky='nsew')
        sb = ttk.Scrollbar(tree_wrap, orient='vertical', command=self.tv_kpi_actuals.yview)
        sb.grid(row=0, column=1, sticky='ns')
        self.tv_kpi_actuals.configure(yscrollcommand=sb.set)

        self.tv_kpi_actuals.tag_configure('miss', background='#fde8e8')
        self.tv_kpi_actuals.tag_configure('meet', background='#d1fae5')

        self.kpi_empty_state = create_empty_state(
            tree_wrap,
            icon='📊',
            message_key='insights.kpi.empty',
            tr_func=self.tr,
        )
        self.kpi_empty_state.grid(row=0, column=0, sticky='nsew')
        self.kpi_empty_state.grid_remove()

        # Trend chart container below the table
        trend_section = ttk.LabelFrame(
            frm,
            text=self.tr('reports.v2.kpi.trend.title', default='KPI Trend (last 6 periods)'),
        )
        trend_section.grid(row=5, column=0, sticky='ew', padx=PADX, pady=(0, PADY))
        trend_section.grid_columnconfigure(0, weight=1)
        self.kpi_trend_canvas_frame = ttk.Frame(trend_section, height=240)
        self.kpi_trend_canvas_frame.grid(row=0, column=0, sticky='nsew', padx=4, pady=4)
        self.kpi_trend_canvas_frame.grid_columnconfigure(0, weight=1)
        self.kpi_trend_canvas_frame.grid_rowconfigure(0, weight=1)
        ttk.Label(
            self.kpi_trend_canvas_frame,
            text=self.tr('reports.v2.kpi.trend.placeholder', default='Trend will appear once at least two periods of data exist.'),
            style='Muted.TLabel',
            wraplength=700,
            justify='left',
        ).grid(row=0, column=0, sticky='nw', padx=8, pady=8)
        self.kpi_trend_image_label = None

        # Role-gate the Record KPI button
        role = self._current_user_role()
        if role not in ('Reviewer', 'Admin'):
            self.kpi_record_btn.configure(state='disabled')

    def _reset_kpi_filters(self):
        self.kpi_period_cb.set('')
        self.kpi_metric_cb.set('')
        self.refresh_kpi_dashboard()

    def refresh_kpi_dashboard(self):
        if not hasattr(self, 'tv_kpi_actuals'):
            return

        # Populate filter options from DB
        all_rows = _db.list_kpi_actuals(limit=1000)
        periods = [''] + sorted({r['period'] for r in all_rows if r.get('period')}, reverse=True)
        metrics = [''] + sorted({r['metric_name'] for r in all_rows if r.get('metric_name')})

        cur_period = self.kpi_period_cb.get()
        cur_metric = self.kpi_metric_cb.get()
        self.kpi_period_cb['values'] = periods
        if cur_period not in periods:
            self.kpi_period_cb.set('')
        self.kpi_metric_cb['values'] = metrics
        if cur_metric not in metrics:
            self.kpi_metric_cb.set('')

        period_filter = self.kpi_period_cb.get() or None
        metric_filter = self.kpi_metric_cb.get() or None
        rows = _db.list_kpi_actuals(period_filter=period_filter, metric_filter=metric_filter)

        self.tv_kpi_actuals.delete(*self.tv_kpi_actuals.get_children())
        for r in rows:
            actual = r.get('actual_value')
            target = r.get('target_value')
            if actual is not None and target is not None:
                gap = actual - target
                gap_str = f'{gap:+.2f}'
                tag = 'meet' if actual >= target else 'miss'
            else:
                gap_str = '—'
                tag = ''
            self.tv_kpi_actuals.insert(
                '', 'end',
                values=(
                    r.get('period', ''),
                    r.get('metric_name', ''),
                    f"{target:.2f}" if target is not None else '—',
                    f"{actual:.2f}" if actual is not None else '—',
                    r.get('unit', ''),
                    gap_str,
                    r.get('notes', ''),
                    r.get('recorder_name', ''),
                ),
                tags=(tag,) if tag else (),
            )

        # Update Record KPI button state based on current role
        role = self._current_user_role()
        if hasattr(self, 'kpi_record_btn') and widget_exists(self.kpi_record_btn):
            self.kpi_record_btn.configure(
                state='normal' if role in ('Reviewer', 'Admin') else 'disabled'
            )

        if hasattr(self, 'kpi_empty_state') and widget_exists(self.kpi_empty_state):
            if self.tv_kpi_actuals.get_children():
                self.kpi_empty_state.grid_remove()
                self.tv_kpi_actuals.grid()
            else:
                self.tv_kpi_actuals.grid_remove()
                self.kpi_empty_state.grid()

        # Update summary cards & trend chart from the unfiltered dataset.
        self._refresh_kpi_summary_cards(all_rows)
        self._render_kpi_trend_chart(all_rows)

    def _refresh_kpi_summary_cards(self, all_rows):
        if not hasattr(self, 'kpi_summary_vars'):
            return
        no_data = self.tr('reports.v2.kpi.summary.no_data', default='No data yet')
        # Use the latest reading per metric for "best/worst"
        latest_by_metric = {}
        for r in sorted(all_rows, key=lambda x: x.get('period') or ''):
            metric = r.get('metric_name')
            if not metric:
                continue
            latest_by_metric[metric] = r
        scored = []
        for metric, r in latest_by_metric.items():
            actual = r.get('actual_value')
            target = r.get('target_value')
            if actual is None or target is None:
                continue
            ratio = (actual - target) / abs(target) if target else 0
            scored.append((metric, actual, target, ratio, r.get('unit') or ''))
        if scored:
            best = max(scored, key=lambda s: s[3])
            worst = min(scored, key=lambda s: s[3])
            self.kpi_summary_vars['best'][0].set(best[0])
            self.kpi_summary_vars['best'][1].set(self.tr(
                'reports.v2.kpi.summary.value_fmt',
                default='Current: {actual:.2f}{unit} · Target: {target:.2f}{unit}',
                actual=best[1], target=best[2], unit=best[4],
            ))
            self.kpi_summary_vars['worst'][0].set(worst[0])
            self.kpi_summary_vars['worst'][1].set(self.tr(
                'reports.v2.kpi.summary.gap_fmt',
                default='Current: {actual:.2f}{unit} · Target: {target:.2f}{unit} (gap {gap:+.2f})',
                actual=worst[1], target=worst[2], unit=worst[4], gap=worst[1] - worst[2],
            ))
        else:
            for key in ('best', 'worst'):
                self.kpi_summary_vars[key][0].set('—')
                self.kpi_summary_vars[key][1].set(no_data)

        # Most-improved: compare last vs previous reading for each metric.
        per_metric_chrono = {}
        for r in sorted(all_rows, key=lambda x: x.get('period') or ''):
            metric = r.get('metric_name')
            if not metric:
                continue
            per_metric_chrono.setdefault(metric, []).append(r)
        improvements = []
        for metric, rs in per_metric_chrono.items():
            if len(rs) < 2:
                continue
            last = rs[-1]
            prev = rs[-2]
            la = last.get('actual_value')
            pa = prev.get('actual_value')
            if la is None or pa is None:
                continue
            improvements.append((metric, la - pa, la, pa, last.get('unit') or ''))
        if improvements:
            top = max(improvements, key=lambda s: s[1])
            self.kpi_summary_vars['improved'][0].set(top[0])
            self.kpi_summary_vars['improved'][1].set(self.tr(
                'reports.v2.kpi.summary.improved_fmt',
                default='{prev:.2f} → {curr:.2f}{unit} (+{delta:.2f})',
                prev=top[3], curr=top[2], unit=top[4], delta=top[1],
            ))
        else:
            self.kpi_summary_vars['improved'][0].set('—')
            self.kpi_summary_vars['improved'][1].set(no_data)

    def _render_kpi_trend_chart(self, all_rows):
        if not hasattr(self, 'kpi_trend_canvas_frame'):
            return
        for child in self.kpi_trend_canvas_frame.winfo_children():
            child.destroy()
        per_metric = {}
        target_map = {}
        for r in sorted(all_rows, key=lambda x: x.get('period') or ''):
            metric = r.get('metric_name')
            period = r.get('period')
            actual = r.get('actual_value')
            target = r.get('target_value')
            if not metric or not period or actual is None:
                continue
            per_metric.setdefault(metric, []).append((period, actual))
            if target is not None:
                target_map[metric] = target
        # Limit to last 6 periods overall
        all_periods = sorted({p for vals in per_metric.values() for p, _ in vals})
        if not all_periods or len(all_periods) < 2:
            ttk.Label(
                self.kpi_trend_canvas_frame,
                text=self.tr('reports.v2.kpi.trend.placeholder', default='Trend will appear once at least two periods of data exist.'),
                style='Muted.TLabel',
                wraplength=700,
                justify='left',
            ).grid(row=0, column=0, sticky='nw', padx=8, pady=8)
            return
        recent_periods = all_periods[-6:]
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            from PIL import Image as PILImage, ImageTk
            fig, ax = plt.subplots(figsize=(8.0, 2.8), dpi=90)
            colors = ['#2563eb', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#0891b2']
            for idx, (metric, points) in enumerate(per_metric.items()):
                period_to_value = {p: v for p, v in points}
                ys = [period_to_value.get(p) for p in recent_periods]
                if not any(y is not None for y in ys):
                    continue
                xs = list(range(len(recent_periods)))
                xs_clean = [x for x, y in zip(xs, ys) if y is not None]
                ys_clean = [y for y in ys if y is not None]
                color = colors[idx % len(colors)]
                ax.plot(xs_clean, ys_clean, marker='o', label=metric, color=color, linewidth=2)
                if metric in target_map:
                    ax.axhline(target_map[metric], color=color, linestyle='--', alpha=0.4)
            ax.set_xticks(range(len(recent_periods)))
            ax.set_xticklabels(recent_periods, rotation=30, ha='right', fontsize=8)
            ax.set_xlabel(self.tr('reports.v2.kpi.trend.x_label', default='Period'))
            ax.set_ylabel(self.tr('reports.v2.kpi.trend.y_label', default='Value'))
            ax.grid(True, alpha=0.3)
            ax.legend(loc='upper left', fontsize=7, frameon=False, ncol=2)
            fig.tight_layout()
            import io
            buf = io.BytesIO()
            fig.savefig(buf, format='png', dpi=90)
            plt.close(fig)
            buf.seek(0)
            img = PILImage.open(buf)
            tk_img = ImageTk.PhotoImage(img)
            label = ttk.Label(self.kpi_trend_canvas_frame, image=tk_img)
            label.image = tk_img
            label.grid(row=0, column=0, sticky='nsew', padx=4, pady=4)
            self.kpi_trend_image_label = label
        except Exception as exc:
            ttk.Label(
                self.kpi_trend_canvas_frame,
                text=self.tr('reports.v2.kpi.trend.error', default='Could not render trend chart: {error}', error=str(exc)),
                style='Muted.TLabel',
                wraplength=700,
                justify='left',
            ).grid(row=0, column=0, sticky='nw', padx=8, pady=8)

    def _open_record_kpi_dialog(self):
        role = self._current_user_role()
        if role not in ('Reviewer', 'Admin'):
            messagebox.showwarning(
                self.tr('insights.dialog.not_allowed_title', default='Not Allowed'),
                self.tr('insights.kpi.error.only_reviewer_admin', default='Only Reviewers and Admins can record Performance Indicator actuals.'),
            )
            return

        dlg = tk.Toplevel(self)
        dlg.title(self.tr('insights.kpi.dialog.record_title', default='Record Performance Indicator Actual'))
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.grid_columnconfigure(1, weight=1)

        fields = [
            (self.tr('insights.kpi.field.period', default='Period (e.g. 2025-04, 2025-Q1):'), 'period', 'entry'),
            (self.tr('insights.kpi.field.metric_name', default='Metric name:'), 'metric_name', 'entry'),
            (self.tr('insights.kpi.field.target_value', default='Target value:'), 'target_value', 'entry'),
            (self.tr('insights.kpi.field.actual_value', default='Actual value:'), 'actual_value', 'entry'),
            (self.tr('insights.kpi.field.unit', default='Unit (e.g. percent, minutes, count):'), 'unit', 'entry'),
            (self.tr('insights.kpi.field.notes', default='Notes:'), 'notes', 'text'),
        ]
        vars_ = {}
        text_widgets = {}
        for idx, (label, key, kind) in enumerate(fields):
            ttk.Label(dlg, text=label).grid(row=idx, column=0, sticky='w', padx=(12, 6), pady=4)
            if kind == 'entry':
                v = tk.StringVar()
                ttk.Entry(dlg, textvariable=v, width=34).grid(row=idx, column=1, sticky='ew', padx=(0, 12), pady=4)
                vars_[key] = v
            else:
                t = tk.Text(dlg, width=34, height=4)
                t.grid(row=idx, column=1, sticky='ew', padx=(0, 12), pady=4)
                text_widgets[key] = t

        def _save():
            period = vars_['period'].get().strip()
            metric = vars_['metric_name'].get().strip()
            if not period or not metric:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self.tr('insights.kpi.validation.period_metric_required', default='Period and Metric name are required.'),
                    parent=dlg,
                )
                return
            try:
                actual_val = float(vars_['actual_value'].get().strip()) if vars_['actual_value'].get().strip() else None
                target_val = float(vars_['target_value'].get().strip()) if vars_['target_value'].get().strip() else None
            except ValueError:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self.tr('insights.kpi.validation.numeric_values', default='Target and Actual values must be numbers.'),
                    parent=dlg,
                )
                return
            _db.insert_kpi_actual({
                'period': period,
                'metric_name': metric,
                'actual_value': actual_val,
                'target_value': target_val,
                'unit': vars_['unit'].get().strip(),
                'notes': text_widgets['notes'].get('1.0', 'end').strip(),
                'recorded_by_actor_id': self.current_user_actor_id,
            })
            dlg.destroy()
            self.refresh_kpi_dashboard()

        btn_row = len(fields)
        ttk.Button(dlg, text=self.tr('common.action.save', default='Save'), style='Action.TButton', command=_save).grid(
            row=btn_row, column=0, pady=(8, 12), padx=12, sticky='w')
        ttk.Button(dlg, text=self.tr('common.action.cancel', default='Cancel'), style='Secondary.TButton', command=dlg.destroy).grid(
            row=btn_row, column=1, pady=(8, 12), padx=(0, 12), sticky='e')

    # -----------------------------------------------------------------------
    # Review Log Tab  (Annex F monthly review forms)
    # -----------------------------------------------------------------------

    def _build_review_log_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)
        frm.grid_rowconfigure(4, weight=1)

        self._build_tab_intro(
            frm,
            'reports.v2.tab.review_log.intro',
            'Log periodic governance reviews. Document decisions, scope, and outcomes for audit traceability.',
            row=0,
        )

        # Header
        header = ttk.Frame(frm)
        header.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, SPACING['md']))
        header.grid_columnconfigure(0, weight=1)
        title_row = ttk.Frame(header)
        title_row.grid(row=0, column=0, sticky='w')
        ttk.Label(title_row, text=self.tr('insights.review.title', default='KM Monthly Review Log'), style='Title.TLabel').grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            title_row, row=0, column=1,
            title_key='reports.help.review_log.title',
            body_key='reports.help.review_log.body',
            default_title='About the Review Log',
            default_body=(
                "Documents periodic governance reviews held by the KM team.\n\n"
                "What to log:\n"
                "- Quarterly KM strategy reviews\n"
                "- Monthly KPI reviews\n"
                "- Department-level knowledge audits\n"
                "- Special review meetings\n\n"
                "For each entry, capture: period, scope, reviewer, top findings.\n\n"
                "This log provides traceability for audits and shows governance is active."
            ),
        )
        ttk.Label(
            header,
            text=self.tr('insights.review.subtitle', default='Formal monthly review records per Annex F. Double-click a row to view full details.'),
            style='Muted.TLabel',
        ).grid(row=1, column=0, sticky='w')

        new_btn_wrap = ttk.Frame(header)
        new_btn_wrap.grid(row=0, column=1, rowspan=2, sticky='e')
        self.review_log_new_btn = ttk.Button(
            new_btn_wrap, text=self.tr('insights.review.action.new', default='New Review'), style='Action.TButton',
            command=self._open_new_review_dialog,
        )
        self.review_log_new_btn.grid(row=0, column=0, sticky='e')
        self._add_help_icon(
            new_btn_wrap, row=0, column=1,
            title_key='reports.help.review_log.new_button.title',
            body_key='reports.help.review_log.new_button.body',
            default_title='New Review',
            default_body=(
                "Create a new review log entry. You'll be prompted for period, scope, "
                "top findings, and any actions resulting from the review."
            ),
            sticky='w',
            padx=(6, 0),
        )

        # Filters: period, scope, reviewer + view toggle
        filter_row = ttk.Frame(frm)
        filter_row.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(0, SPACING['sm']))
        filter_row.grid_columnconfigure(7, weight=1)
        ttk.Label(filter_row, text=self.tr('reports.v2.review.filter.period', default='Period:')).grid(row=0, column=0, sticky='w')
        self.review_filter_period = ttk.Combobox(filter_row, state='readonly', width=14)
        self.review_filter_period.grid(row=0, column=1, sticky='w', padx=(4, 12))
        self.review_filter_period.bind('<<ComboboxSelected>>', lambda _e: self.refresh_review_log())
        ttk.Label(filter_row, text=self.tr('reports.v2.review.filter.scope', default='Scope:')).grid(row=0, column=2, sticky='w')
        self.review_filter_scope = ttk.Entry(filter_row, width=18)
        self.review_filter_scope.grid(row=0, column=3, sticky='w', padx=(4, 12))
        self.review_filter_scope.bind('<KeyRelease>', lambda _e: self.refresh_review_log())
        ttk.Label(filter_row, text=self.tr('reports.v2.review.filter.reviewer', default='Reviewer:')).grid(row=0, column=4, sticky='w')
        self.review_filter_reviewer = ttk.Combobox(filter_row, state='readonly', width=18)
        self.review_filter_reviewer.grid(row=0, column=5, sticky='w', padx=(4, 12))
        self.review_filter_reviewer.bind('<<ComboboxSelected>>', lambda _e: self.refresh_review_log())
        ttk.Button(
            filter_row,
            text=self.tr('reports.v2.review.filter.reset', default='Reset filters'),
            style='Secondary.TButton',
            command=self._reset_review_log_filters,
        ).grid(row=0, column=6, padx=(0, 12))
        # View toggle
        self.review_view_var = tk.StringVar(value='table')
        view_toggle = ttk.Frame(filter_row)
        view_toggle.grid(row=0, column=8, sticky='e')
        ttk.Radiobutton(
            view_toggle, text=self.tr('reports.v2.review.view.table', default='Table'),
            variable=self.review_view_var, value='table', command=self._on_review_view_changed,
        ).grid(row=0, column=0, padx=(0, 4))
        ttk.Radiobutton(
            view_toggle, text=self.tr('reports.v2.review.view.timeline', default='Timeline'),
            variable=self.review_view_var, value='timeline', command=self._on_review_view_changed,
        ).grid(row=0, column=1)

        # Treeview
        tree_wrap = ttk.Frame(frm)
        tree_wrap.grid(row=4, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        tree_wrap.grid_columnconfigure(0, weight=1)
        tree_wrap.grid_rowconfigure(0, weight=1)
        self._review_table_wrap = tree_wrap

        rev_cols = ('Period', 'Scope Covered', 'Reviewer', 'Created At', 'Summary')
        rev_col_labels = {
            'Period': self.tr('insights.review.col.period', default='Period'),
            'Scope Covered': self.tr('insights.review.col.scope', default='Scope Covered'),
            'Reviewer': self.tr('insights.review.col.reviewer', default='Reviewer'),
            'Created At': self.tr('insights.review.col.created_at', default='Created At'),
            'Summary': self.tr('reports.v2.review.col.summary', default='Quick summary'),
        }
        self.tv_review_log = ttk.Treeview(tree_wrap, columns=rev_cols, show='headings')
        for col, width in (('Period', 100), ('Scope Covered', 240), ('Reviewer', 140), ('Created At', 140), ('Summary', 320)):
            self.tv_review_log.heading(col, text=rev_col_labels.get(col, col))
            self.tv_review_log.column(col, width=width, anchor='w')
        self.tv_review_log.grid(row=0, column=0, sticky='nsew')
        sb = ttk.Scrollbar(tree_wrap, orient='vertical', command=self.tv_review_log.yview)
        sb.grid(row=0, column=1, sticky='ns')
        self.tv_review_log.configure(yscrollcommand=sb.set)
        self.tv_review_log.bind('<Double-1>', lambda _e: self._open_review_detail_dialog())
        self.tv_review_log.bind('<<TreeviewSelect>>', lambda _e: self._open_review_detail_dialog())

        # Timeline frame (alternative to table)
        self._review_timeline_wrap = ttk.Frame(frm)
        self._review_timeline_wrap.grid(row=4, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        self._review_timeline_wrap.grid_columnconfigure(0, weight=1)
        self._review_timeline_wrap.grid_rowconfigure(0, weight=1)
        self._review_timeline_inner = ScrollableFrame(self._review_timeline_wrap)
        self._review_timeline_inner.grid(row=0, column=0, sticky='nsew')
        self._review_timeline_wrap.grid_remove()  # default: table view

        self.review_log_empty_state = create_empty_state(
            tree_wrap,
            icon='📝',
            message_key='insights.review.empty',
            tr_func=self.tr,
        )
        self.review_log_empty_state.grid(row=0, column=0, sticky='nsew')
        self.review_log_empty_state.grid_remove()

        # Role-gate New Review button
        role = self._current_user_role()
        if role not in ('Reviewer', 'Admin'):
            self.review_log_new_btn.configure(state='disabled')

        self._review_log_rows = []

    def _reset_review_log_filters(self):
        if hasattr(self, 'review_filter_period'):
            self.review_filter_period.set('')
        if hasattr(self, 'review_filter_scope'):
            self.review_filter_scope.delete(0, 'end')
        if hasattr(self, 'review_filter_reviewer'):
            self.review_filter_reviewer.set('')
        self.refresh_review_log()

    def _on_review_view_changed(self):
        if not hasattr(self, '_review_table_wrap'):
            return
        view = self.review_view_var.get() if hasattr(self, 'review_view_var') else 'table'
        if view == 'timeline':
            self._review_table_wrap.grid_remove()
            self._review_timeline_wrap.grid()
            self._render_review_timeline()
        else:
            self._review_timeline_wrap.grid_remove()
            self._review_table_wrap.grid()

    def _summarize_review_row(self, row):
        for key in ('top_kpi_results', 'decisions_taken', 'improvement_actions', 'issues_observed', 'scope_covered'):
            txt = (row.get(key) or '').strip()
            if txt:
                first_line = txt.splitlines()[0] if txt else ''
                return first_line[:120]
        return ''

    def _render_review_timeline(self):
        if not hasattr(self, '_review_timeline_inner'):
            return
        body = self._review_timeline_inner.content
        for child in body.winfo_children():
            child.destroy()
        body.grid_columnconfigure(0, weight=0)
        body.grid_columnconfigure(1, weight=1)
        rows = getattr(self, '_review_log_rows_filtered', []) or []
        if not rows:
            ttk.Label(
                body,
                text=self.tr('insights.review.empty', default='No monthly reviews completed yet.'),
                style='Muted.TLabel',
                wraplength=600,
                justify='left',
            ).grid(row=0, column=0, columnspan=2, sticky='w', padx=8, pady=8)
            return
        for idx, r in enumerate(rows):
            dot = ttk.Label(body, text='●', foreground='#2563eb', font=('Segoe UI', 14))
            dot.grid(row=idx, column=0, sticky='n', padx=(8, 8), pady=(8, 0))
            entry = ttk.LabelFrame(body, text=self.tr(
                'reports.v2.review.timeline.entry_title',
                default='{period} · {reviewer}',
                period=r.get('period', '—'),
                reviewer=r.get('reviewer_name', '—'),
            ))
            entry.grid(row=idx, column=1, sticky='ew', padx=(0, 8), pady=(8, 0))
            entry.grid_columnconfigure(0, weight=1)
            ttk.Label(
                entry,
                text=self.tr(
                    'reports.v2.review.timeline.created_fmt',
                    default='Created: {created}',
                    created=(r.get('created_at') or '—')[:16],
                ),
                style='Muted.TLabel',
            ).grid(row=0, column=0, sticky='w', padx=8, pady=(4, 0))
            scope = (r.get('scope_covered') or '').strip()
            if scope:
                ttk.Label(
                    entry,
                    text=self.tr('reports.v2.review.timeline.scope_label', default='Scope:') + ' ' + scope[:200],
                    wraplength=560,
                    justify='left',
                ).grid(row=1, column=0, sticky='w', padx=8, pady=(2, 0))
            summary = self._summarize_review_row(r)
            if summary:
                ttk.Label(
                    entry,
                    text=summary,
                    style='Muted.TLabel',
                    wraplength=560,
                    justify='left',
                ).grid(row=2, column=0, sticky='w', padx=8, pady=(2, 0))
            row_index = idx
            ttk.Button(
                entry,
                text=self.tr('reports.v2.review.timeline.view_full', default='View full review'),
                style='Link.TButton',
                command=lambda i=row_index: self._open_review_detail_by_index(i),
            ).grid(row=3, column=0, sticky='e', padx=8, pady=(2, 6))

    def _open_review_detail_by_index(self, idx):
        rows = getattr(self, '_review_log_rows_filtered', []) or []
        if idx < 0 or idx >= len(rows):
            return
        r = rows[idx]
        self._show_review_detail(r)

    def refresh_review_log(self):
        if not hasattr(self, 'tv_review_log'):
            return
        rows = _db.list_monthly_reviews(limit=200)
        self._review_log_rows = rows

        # Populate filter values
        if hasattr(self, 'review_filter_period'):
            periods = [''] + sorted({r.get('period', '') for r in rows if r.get('period')}, reverse=True)
            cur = self.review_filter_period.get()
            self.review_filter_period['values'] = periods
            if cur not in periods:
                self.review_filter_period.set('')
        if hasattr(self, 'review_filter_reviewer'):
            reviewers = [''] + sorted({r.get('reviewer_name', '') for r in rows if r.get('reviewer_name')})
            cur = self.review_filter_reviewer.get()
            self.review_filter_reviewer['values'] = reviewers
            if cur not in reviewers:
                self.review_filter_reviewer.set('')

        # Apply filters
        period_filter = self.review_filter_period.get() if hasattr(self, 'review_filter_period') else ''
        reviewer_filter = self.review_filter_reviewer.get() if hasattr(self, 'review_filter_reviewer') else ''
        scope_filter = self.review_filter_scope.get().lower() if hasattr(self, 'review_filter_scope') else ''
        filtered = []
        for r in rows:
            if period_filter and r.get('period') != period_filter:
                continue
            if reviewer_filter and r.get('reviewer_name') != reviewer_filter:
                continue
            if scope_filter and scope_filter not in (r.get('scope_covered') or '').lower():
                continue
            filtered.append(r)
        self._review_log_rows_filtered = filtered

        # Populate table view
        self.tv_review_log.delete(*self.tv_review_log.get_children())
        for r in filtered:
            self.tv_review_log.insert(
                '', 'end',
                values=(
                    r.get('period', ''),
                    (r.get('scope_covered') or '')[:80],
                    r.get('reviewer_name', ''),
                    (r.get('created_at') or '')[:16],
                    self._summarize_review_row(r),
                ),
            )
        role = self._current_user_role()
        if hasattr(self, 'review_log_new_btn') and widget_exists(self.review_log_new_btn):
            self.review_log_new_btn.configure(
                state='normal' if role in ('Reviewer', 'Admin') else 'disabled'
            )

        if hasattr(self, 'review_log_empty_state') and widget_exists(self.review_log_empty_state):
            if self.tv_review_log.get_children():
                self.review_log_empty_state.grid_remove()
                self.tv_review_log.grid()
            else:
                self.tv_review_log.grid_remove()
                self.review_log_empty_state.grid()

        # Re-render timeline if currently shown
        if hasattr(self, 'review_view_var') and self.review_view_var.get() == 'timeline':
            self._render_review_timeline()

    def _open_new_review_dialog(self):
        role = self._current_user_role()
        if role not in ('Reviewer', 'Admin'):
            messagebox.showwarning(
                self.tr('insights.dialog.not_allowed_title', default='Not Allowed'),
                self.tr('insights.review.error.only_reviewer_admin', default='Only Reviewers and Admins can create monthly reviews.'),
            )
            return

        dlg = tk.Toplevel(self)
        dlg.title(self.tr('insights.review.dialog.new_title', default='New KM Monthly Review'))
        dlg.resizable(True, True)
        dlg.grab_set()
        dlg.geometry('680x720')
        dlg.grid_columnconfigure(0, weight=1)
        dlg.grid_rowconfigure(0, weight=1)

        scroll = ScrollableFrame(dlg)
        scroll.grid(row=0, column=0, sticky='nsew')
        body = scroll.content
        body.grid_columnconfigure(0, weight=1)

        # Structured sections
        sections = [
            (self.tr('reports.v2.review.section.basics', default='1. Period & Scope'), [
                ('period', self.tr('insights.review.field.period', default='Period (e.g. 2025-04):'), 'entry', True),
                ('scope_covered', self.tr('insights.review.field.scope_covered', default='Scope covered:'), 'text', False),
            ]),
            (self.tr('reports.v2.review.section.results', default='2. Results & Issues'), [
                ('top_kpi_results', self.tr('insights.review.field.top_kpi_results', default='Top Performance Indicator results:'), 'text', False),
                ('issues_observed', self.tr('insights.review.field.issues_observed', default='Issues observed:'), 'text', False),
            ]),
            (self.tr('reports.v2.review.section.decisions', default='3. Decisions & Actions'), [
                ('decisions_taken', self.tr('insights.review.field.decisions_taken', default='Decisions taken:'), 'text', False),
                ('improvement_actions', self.tr('insights.review.field.improvement_actions', default='Improvement actions:'), 'text', False),
            ]),
            (self.tr('reports.v2.review.section.followup', default='4. Follow-up'), [
                ('assets_to_create_update_retire', self.tr('insights.review.field.assets_changes', default='Assets to create / update / retire:'), 'text', False),
                ('risks_and_escalations', self.tr('insights.review.field.risks_escalations', default='Risks and escalations:'), 'text', False),
            ]),
        ]

        vars_ = {}
        text_widgets = {}
        row_idx = 0
        for section_title, items in sections:
            section, _ = make_section(body, section_title)
            section.grid(row=row_idx, column=0, sticky='ew', padx=8, pady=(0, SPACING['md']))
            row_idx += 1
            section.content.grid_columnconfigure(1, weight=1)
            for i, (key, label, kind, required) in enumerate(items):
                lbl_text = label + (' *' if required else '')
                ttk.Label(section.content, text=lbl_text).grid(row=i, column=0, sticky='nw', padx=(0, 8), pady=4)
                if kind == 'entry':
                    v = tk.StringVar()
                    ttk.Entry(section.content, textvariable=v, width=40).grid(row=i, column=1, sticky='ew', pady=4)
                    vars_[key] = v
                else:
                    t = tk.Text(section.content, width=40, height=3, wrap='word')
                    t.grid(row=i, column=1, sticky='ew', pady=4)
                    text_widgets[key] = t

        def _get_text(key):
            return text_widgets[key].get('1.0', 'end').strip()

        def _save():
            period = vars_['period'].get().strip()
            if not period:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self.tr('insights.review.validation.period_required', default='Period is required.'),
                    parent=dlg,
                )
                return
            _db.insert_monthly_review({
                'period': period,
                'scope_covered': _get_text('scope_covered'),
                'top_kpi_results': _get_text('top_kpi_results'),
                'issues_observed': _get_text('issues_observed'),
                'decisions_taken': _get_text('decisions_taken'),
                'improvement_actions': _get_text('improvement_actions'),
                'assets_to_create_update_retire': _get_text('assets_to_create_update_retire'),
                'risks_and_escalations': _get_text('risks_and_escalations'),
                'reviewed_by_actor_id': self.current_user_actor_id,
            })
            dlg.destroy()
            self.refresh_review_log()

        # Sticky bottom action bar
        action_bar = ttk.Frame(dlg)
        action_bar.grid(row=1, column=0, sticky='ew', padx=12, pady=12)
        action_bar.grid_columnconfigure(0, weight=1)
        ttk.Button(action_bar, text=self.tr('common.action.cancel', default='Cancel'), style='Secondary.TButton', command=dlg.destroy).grid(row=0, column=1, sticky='e', padx=(0, 8))
        ttk.Button(action_bar, text=self.tr('common.action.save', default='Save'), style='Action.TButton', command=_save).grid(row=0, column=2, sticky='e')

    def _show_review_detail(self, r):
        dlg = tk.Toplevel(self)
        dlg.title(self.tr('insights.review.dialog.detail_title', default='Review — {period}', period=r.get('period', '')))
        dlg.resizable(True, True)
        dlg.geometry('600x650')

        scroll = ScrollableFrame(dlg)
        scroll.pack(fill='both', expand=True)
        body = scroll.content
        body.grid_columnconfigure(1, weight=1)

        detail_fields = [
            (self.tr('insights.review.detail.period', default='Period:'), 'period'),
            (self.tr('insights.review.field.scope_covered', default='Scope covered:'), 'scope_covered'),
            (self.tr('insights.review.field.top_kpi_results', default='Top Performance Indicator results:'), 'top_kpi_results'),
            (self.tr('insights.review.field.issues_observed', default='Issues observed:'), 'issues_observed'),
            (self.tr('insights.review.field.decisions_taken', default='Decisions taken:'), 'decisions_taken'),
            (self.tr('insights.review.field.improvement_actions', default='Improvement actions:'), 'improvement_actions'),
            (self.tr('insights.review.field.assets_changes', default='Assets to create / update / retire:'), 'assets_to_create_update_retire'),
            (self.tr('insights.review.field.risks_escalations', default='Risks and escalations:'), 'risks_and_escalations'),
            (self.tr('insights.review.detail.reviewed_by', default='Reviewed by:'), 'reviewer_name'),
            (self.tr('insights.review.detail.created_at', default='Created at:'), 'created_at'),
        ]
        for idx2, (label, key) in enumerate(detail_fields):
            ttk.Label(body, text=label, font=('Segoe UI', 9, 'bold')).grid(
                row=idx2, column=0, sticky='nw', padx=(12, 6), pady=(6, 0))
            val = r.get(key) or '—'
            ttk.Label(body, text=val, wraplength=380, justify='left').grid(
                row=idx2, column=1, sticky='nw', padx=(0, 12), pady=(6, 0))

        ttk.Button(body, text=self.tr('insights.review.action.close', default='Close'), command=dlg.destroy).grid(
            row=len(detail_fields), column=0, columnspan=2, pady=(12, 12))

    def _open_review_detail_dialog(self):
        sel = self.tv_review_log.selection()
        if not sel:
            return
        idx = self.tv_review_log.index(sel[0])
        rows = getattr(self, '_review_log_rows_filtered', None) or self._review_log_rows
        if idx >= len(rows):
            return
        self._show_review_detail(rows[idx])

    # -----------------------------------------------------------------------
    # Evidence Pack Tab
    # -----------------------------------------------------------------------

    # Logical groupings for the Evidence Pack rows
    EVIDENCE_PACK_GROUPS = [
        ('strategy', 'reports.v2.evp.group.strategy', 'Strategy & Governance', [
            'Approved KM scope and objectives',
            'Governance roles/RACI + meeting minutes',
            'KM strategy with measurable objectives and KPIs',
        ]),
        ('assets', 'reports.v2.evp.group.assets', 'Asset Management', [
            'Knowledge inventory / asset register (knowledge map)',
            'At least one documented process (BPMN / SOP)',
            'Knowledge capture in progress (templates, wizards used)',
        ]),
        ('operations', 'reports.v2.evp.group.operations', 'Operations & Reviews', [
            'At least one published knowledge asset (KA/ADR/SOP/FAQ/AAR/Checklist)',
            'Review and validation workflow evidence',
            'Search and retrieval evidence (query logs, feedback)',
        ]),
        ('compliance', 'reports.v2.evp.group.compliance', 'Compliance & Quality', [
            'KPI actuals recorded against targets',
            'Monthly review completed and on record',
        ]),
    ]

    EVIDENCE_PACK_HELP = {
        'Approved KM scope and objectives': (
            'reports.v2.evp.help.scope_objectives',
            'Documentation showing leadership approval of KM scope, target outcomes, and success criteria. '
            'Examples: signed strategy document, approval email, board minutes.',
        ),
        'Governance roles/RACI + meeting minutes': (
            'reports.v2.evp.help.governance_raci',
            'A RACI/role matrix for KM governance plus minutes from at least one governance review meeting.',
        ),
        'KM strategy with measurable objectives and KPIs': (
            'reports.v2.evp.help.strategy',
            'Active KM strategy document listing measurable objectives, KPIs, owners, and target dates.',
        ),
        'Knowledge inventory / asset register (knowledge map)': (
            'reports.v2.evp.help.inventory',
            'A current register/map of knowledge assets: type, owner, status, and review cadence.',
        ),
        'At least one documented process (BPMN / SOP)': (
            'reports.v2.evp.help.bpmn_sop',
            'At least one process documented as BPMN diagram or SOP, with tasks and actors mapped.',
        ),
        'Knowledge capture in progress (templates, wizards used)': (
            'reports.v2.evp.help.capture',
            'Evidence that capture templates or the capture wizard are being used (e.g. recent drafts).',
        ),
        'At least one published knowledge asset (KA/ADR/SOP/FAQ/AAR/Checklist)': (
            'reports.v2.evp.help.published',
            'At least one published asset: Knowledge Article, ADR, SOP, FAQ, AAR, or checklist.',
        ),
        'Review and validation workflow evidence': (
            'reports.v2.evp.help.validation',
            'Records of reviewer assignments, approvals, and validation outcomes for at least one asset.',
        ),
        'Search and retrieval evidence (query logs, feedback)': (
            'reports.v2.evp.help.search',
            'Search query logs and feedback indicating users are finding and using assets.',
        ),
        'KPI actuals recorded against targets': (
            'reports.v2.evp.help.kpi_actuals',
            'Recorded KPI actuals for at least one period, with associated targets.',
        ),
        'Monthly review completed and on record': (
            'reports.v2.evp.help.monthly_review',
            'A completed monthly review entry with scope, decisions, and actions captured.',
        ),
    }

    # Detailed per-requirement help shown in the new "?" popup. Each entry is
    # (popup_title_key, popup_body_key, default_title, default_body) and replaces
    # the old single-line message box used by ``_evp_show_item_help``.
    EVIDENCE_PACK_HELP_DETAILED = {
        'Approved KM scope and objectives': (
            'reports.help.evp.scope_objectives.title',
            'reports.help.evp.scope_objectives.body',
            'Approved KM scope and objectives',
            (
                "Required evidence: Documentation showing leadership has formally "
                "approved your KM strategy, scope, and target outcomes.\n\n"
                "Examples of acceptable evidence:\n"
                "- Signed KM strategy document\n"
                "- Board or steering committee minutes approving the strategy\n"
                "- Email approval from senior management\n"
                "- Strategy document with approval signatures\n\n"
                "Where to find this: Strategy page → Strategy Editor tab → Activate strategy."
            ),
        ),
        'Governance roles/RACI + meeting minutes': (
            'reports.help.evp.governance_raci.title',
            'reports.help.evp.governance_raci.body',
            'Governance roles/RACI Responsibility Matrix + meeting minutes',
            (
                "Required evidence: A RACI matrix (Responsible, Accountable, Consulted, "
                "Informed) for KM activities plus minutes from at least one recent "
                "governance review meeting.\n\n"
                "Examples of acceptable evidence:\n"
                "- RACI matrix spreadsheet for KM activities\n"
                "- Governance committee meeting minutes\n"
                "- Org chart with KM roles assigned\n"
                "- Documented KM steward / curator responsibilities\n\n"
                "Where to find this: Review & Approve page → Governance Meetings tab."
            ),
        ),
        'KM strategy with measurable objectives and KPIs': (
            'reports.help.evp.strategy.title',
            'reports.help.evp.strategy.body',
            'KM strategy with measurable objectives and Performance Indicators (KPIs)',
            (
                "Required evidence: An active KM strategy with at least one "
                "measurable objective and KPI per priority area.\n\n"
                "Examples of acceptable evidence:\n"
                "- KM strategy document with SMART objectives\n"
                "- Performance Indicator Targets list (with target values and dates)\n"
                "- Annual KM plan with measurable outcomes\n\n"
                "Where to find this: Strategy page → Performance Indicator Targets tab."
            ),
        ),
        'Knowledge inventory / asset register (knowledge map)': (
            'reports.help.evp.inventory.title',
            'reports.help.evp.inventory.body',
            'Knowledge inventory / asset register',
            (
                "Required evidence: A current register or map of knowledge assets "
                "showing type, owner, status, and review cadence.\n\n"
                "Examples of acceptable evidence:\n"
                "- Knowledge inventory spreadsheet or database\n"
                "- Knowledge map / mind map of domains\n"
                "- Asset register with metadata (type, owner, sensitivity, review date)\n\n"
                "Where to find this: Knowledge Audit page or Knowledge Assets list."
            ),
        ),
        'At least one documented process (BPMN / SOP)': (
            'reports.help.evp.bpmn_sop.title',
            'reports.help.evp.bpmn_sop.body',
            'At least one documented process (BPMN / SOP)',
            (
                "Required evidence: At least one business process documented as a "
                "BPMN diagram or SOP, with tasks and actors mapped.\n\n"
                "Examples of acceptable evidence:\n"
                "- Process diagram in BPMN format\n"
                "- Standard Operating Procedure document\n"
                "- Step-by-step workflow with assigned roles\n\n"
                "Where to find this: Model page → Process Wizard or Visualizations page."
            ),
        ),
        'Knowledge capture in progress (templates, wizards used)': (
            'reports.help.evp.capture.title',
            'reports.help.evp.capture.body',
            'Knowledge capture in progress',
            (
                "Required evidence: Active use of capture templates or the capture "
                "wizard, with at least one recent draft as proof.\n\n"
                "Examples of acceptable evidence:\n"
                "- Drafts created in the Capture Wizard\n"
                "- Knowledge Article templates filled out\n"
                "- After-Action Review templates with content\n\n"
                "Where to find this: Capture Wizard or My Work → Drafts tab."
            ),
        ),
        'At least one published knowledge asset (KA/ADR/SOP/FAQ/AAR/Checklist)': (
            'reports.help.evp.published.title',
            'reports.help.evp.published.body',
            'At least one published knowledge asset',
            (
                "Required evidence: At least one published asset of any type — "
                "Knowledge Article, Architecture Decision Record (ADR), SOP, FAQ, "
                "After-Action Review (AAR), or Checklist.\n\n"
                "Examples of acceptable evidence:\n"
                "- Published Knowledge Article visible in search\n"
                "- Approved ADR in the decisions library\n"
                "- Published checklist in the assets list\n\n"
                "Where to find this: Knowledge Assets list → filter by status 'Published'."
            ),
        ),
        'Review and validation workflow evidence': (
            'reports.help.evp.validation.title',
            'reports.help.evp.validation.body',
            'Review and validation workflow evidence',
            (
                "Required evidence: Records showing reviewers were assigned, "
                "reviews were completed, and validation outcomes were captured "
                "for at least one asset.\n\n"
                "Examples of acceptable evidence:\n"
                "- Reviewer assignments visible in the validation queue\n"
                "- Approval / rejection decisions on submitted assets\n"
                "- Comments and feedback recorded during review\n\n"
                "Where to find this: Review & Approve page → Validation Queue tab."
            ),
        ),
        'Search and retrieval evidence (query logs, feedback)': (
            'reports.help.evp.search.title',
            'reports.help.evp.search.body',
            'Search and retrieval evidence',
            (
                "Required evidence: Logs showing users searched and opened assets, "
                "ideally with helpfulness feedback.\n\n"
                "Examples of acceptable evidence:\n"
                "- Search query log entries\n"
                "- Click-through events from results\n"
                "- Helpfulness feedback (👍 / 👎) on Knowledge Articles\n\n"
                "Where to find this: Search page activity and Reports & Evidence → "
                "Monthly Review (Search Success Rate, Median Retrieval Time)."
            ),
        ),
        'KPI actuals recorded against targets': (
            'reports.help.evp.kpi_actuals.title',
            'reports.help.evp.kpi_actuals.body',
            'KPI actuals recorded against targets',
            (
                "Required evidence: Recorded KPI actuals for at least one period, "
                "with the corresponding targets.\n\n"
                "Examples of acceptable evidence:\n"
                "- KPI actuals table with period, target, and actual values\n"
                "- Periodic readings logged for each strategic metric\n"
                "- Variance / gap analysis between actual and target\n\n"
                "Where to find this: Reports & Evidence page → Performance "
                "Indicators (KPIs) Dashboard tab."
            ),
        ),
        'Monthly review completed and on record': (
            'reports.help.evp.monthly_review.title',
            'reports.help.evp.monthly_review.body',
            'Monthly review completed and on record',
            (
                "Required evidence: A completed monthly governance / KM review "
                "entry covering scope, decisions, improvement actions, and risks.\n\n"
                "Examples of acceptable evidence:\n"
                "- Monthly review log entry with scope and findings\n"
                "- Recorded decisions and improvement actions\n"
                "- Documented risks and escalations\n\n"
                "Where to find this: Reports & Evidence page → Review Log tab → "
                "New Review."
            ),
        ),
    }

    DISPOSAL_TRACEABILITY_HELP = (
        'reports.help.evp.disposal_traceability.title',
        'reports.help.evp.disposal_traceability.body',
        'Disposal traceability',
        (
            "Public-sector record disposal must be auditable per Annex E and "
            "ISO 27001 §A.8.10. The Evidence Pack confirms the Disposal "
            "Register is in active use (entries within the last 12 months) "
            "and that disposals are logged in the audit trail."
        ),
    )

    def _compute_disposal_traceability_status(self):
        """Return a dict describing disposal traceability status.

        Reads the disposal_register table when present and the audit_log
        DISPOSE entries as a complementary source. Status is computed as:
          - 'met': any disposal_register entry within last 12 months OR any
            audit_log DISPOSE event ever
          - 'partial': disposal_register entries exist but none in the last
            12 months (active disposal practice has lapsed)
          - 'missing': no disposal records anywhere
        """
        recent_disposal_count = 0
        total_disposal_count = 0
        dispose_audit_count = 0
        last_disposal_date = None
        disposal_table_present = False
        try:
            conn = _db.get_connection()
            cur = conn.cursor()
            row = cur.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='disposal_register' LIMIT 1"
            ).fetchone()
            disposal_table_present = bool(row)
            if disposal_table_present:
                try:
                    total_disposal_count = cur.execute(
                        'SELECT COUNT(*) FROM disposal_register'
                    ).fetchone()[0] or 0
                except sqlite3.Error:
                    total_disposal_count = 0
                try:
                    cutoff = (utc_now() - timedelta(days=365)).isoformat(timespec='seconds')
                    recent_disposal_count = cur.execute(
                        'SELECT COUNT(*) FROM disposal_register WHERE disposal_date >= ?',
                        (cutoff,),
                    ).fetchone()[0] or 0
                except sqlite3.Error:
                    recent_disposal_count = 0
                try:
                    last_row = cur.execute(
                        'SELECT MAX(disposal_date) FROM disposal_register'
                    ).fetchone()
                    last_disposal_date = last_row[0] if last_row else None
                except sqlite3.Error:
                    last_disposal_date = None
            try:
                dispose_audit_count = cur.execute(
                    "SELECT COUNT(*) FROM audit_log WHERE action='DISPOSE'"
                ).fetchone()[0] or 0
            except sqlite3.Error:
                dispose_audit_count = 0
        except Exception:
            LOGGER.exception('Failed to compute disposal traceability status')

        if recent_disposal_count > 0 or dispose_audit_count > 0:
            status = 'met'
        elif total_disposal_count > 0:
            status = 'partial'
        else:
            status = 'missing'
        return {
            'status': status,
            'recent_count': recent_disposal_count,
            'total_count': total_disposal_count,
            'audit_count': dispose_audit_count,
            'last_date': last_disposal_date,
            'disposal_table_present': disposal_table_present,
        }

    def _evp_render_disposal_status(self):
        info = getattr(self, '_evp_disposal_info', None)
        if not info:
            return
        info_data = self._compute_disposal_traceability_status()
        self._evp_disposal_state = info_data
        status = info_data['status']
        badge = info.get('badge')
        detail = info.get('detail_var')
        if badge is not None:
            if status == 'met':
                badge.configure(
                    text=self.tr('reports.v2.evp.disposal.badge.met', default='✓ Met'),
                    foreground='#15803d',
                )
            elif status == 'partial':
                badge.configure(
                    text=self.tr('reports.v2.evp.disposal.badge.partial', default='△ Partial'),
                    foreground='#b45309',
                )
            else:
                badge.configure(
                    text=self.tr('reports.v2.evp.disposal.badge.missing', default='✗ Missing'),
                    foreground='#b91c1c',
                )
        if detail is not None:
            recent = info_data['recent_count']
            total = info_data['total_count']
            audit = info_data['audit_count']
            if status == 'met':
                if recent > 0:
                    detail.set(self.tr(
                        'reports.v2.evp.disposal.detail.met_recent',
                        default='{recent} disposal(s) in the last 12 months · {audit} audit DISPOSE event(s)',
                        recent=recent, audit=audit,
                    ))
                else:
                    detail.set(self.tr(
                        'reports.v2.evp.disposal.detail.met_audit_only',
                        default='No recent register entries, but {audit} audit DISPOSE event(s) recorded',
                        audit=audit,
                    ))
            elif status == 'partial':
                detail.set(self.tr(
                    'reports.v2.evp.disposal.detail.partial',
                    default='{total} historical disposal(s); none in the last 12 months — active practice has lapsed',
                    total=total,
                ))
            else:
                detail.set(self.tr(
                    'reports.v2.evp.disposal.detail.missing',
                    default='No disposal records found in the Disposal Register or audit log',
                ))

    def _evp_show_disposal_help(self):
        title_key, body_key, default_title, default_body = self.DISPOSAL_TRACEABILITY_HELP
        self._show_reports_help_popup(
            title_key=title_key,
            body_key=body_key,
            default_title=default_title,
            default_body=default_body,
        )

    def _evp_open_disposal_register(self):
        if hasattr(self, 'show_admin'):
            self.show_admin('Disposal Register')

    def _build_evp_disposal_traceability_section(self, parent, row):
        section = ttk.LabelFrame(
            parent,
            text=self.tr(
                'reports.v2.evp.group.retention_disposal',
                default='Retention & Disposal (Annex E)',
            ),
        )
        section.grid(row=row, column=0, sticky='ew', pady=(0, SPACING['md']))
        section.grid_columnconfigure(1, weight=1)

        title_row = ttk.Frame(section)
        title_row.grid(row=0, column=0, columnspan=3, sticky='ew', padx=8, pady=(6, 0))
        title_row.grid_columnconfigure(0, weight=1)
        title_lbl = ttk.Label(
            title_row,
            text=self.tr('reports.v2.evp.disposal.title', default='Disposal traceability'),
            font=('Segoe UI', 10, 'bold'),
        )
        title_lbl.grid(row=0, column=0, sticky='w')

        muted_fg = get_muted_foreground()
        accent_fg = get_theme_color('primary', '#2563eb')
        help_lbl = ttk.Label(
            title_row,
            text='?',
            cursor='hand2',
            font=('Segoe UI', 10, 'bold'),
            foreground=muted_fg,
        )
        help_lbl.grid(row=0, column=1, sticky='w', padx=(6, 0))
        help_lbl.bind('<Button-1>', lambda _e: self._evp_show_disposal_help())
        help_lbl.bind('<Enter>', lambda _e, w=help_lbl, c=accent_fg: w.configure(foreground=c))
        help_lbl.bind('<Leave>', lambda _e, w=help_lbl, c=muted_fg: w.configure(foreground=c))
        Tooltip(help_lbl, self.tr(
            'reports.v2.evp.disposal.help.tooltip',
            default='What this requirement covers',
        ))

        badge = ttk.Label(section, text='', font=('Segoe UI', 10, 'bold'))
        badge.grid(row=1, column=0, sticky='w', padx=(12, 12), pady=(4, 6))

        detail_var = tk.StringVar(value='')
        detail_lbl = ttk.Label(section, textvariable=detail_var, style='Muted.TLabel', wraplength=520, justify='left')
        detail_lbl.grid(row=1, column=1, sticky='w', pady=(4, 6))

        drill_btn = ttk.Button(
            section,
            text=self.tr('reports.v2.evp.disposal.action.view_register', default='View Disposal Register'),
            style='Link.TButton',
            command=self._evp_open_disposal_register,
        )
        drill_btn.grid(row=1, column=2, sticky='e', padx=(0, 8), pady=(4, 6))

        source_var = tk.StringVar(
            value=self.tr(
                'reports.v2.evp.disposal.source_note',
                default='Auto-verified from the disposal_register table and the audit log (action=DISPOSE).',
            )
        )
        source_lbl = ttk.Label(section, textvariable=source_var, style='Muted.TLabel', wraplength=720, justify='left')
        source_lbl.grid(row=2, column=0, columnspan=3, sticky='w', padx=(12, 8), pady=(0, 6))

        self._evp_disposal_info = {
            'badge': badge,
            'detail_var': detail_var,
            'source_var': source_var,
        }
        self._evp_render_disposal_status()

    def _build_evidence_pack_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)
        frm.grid_rowconfigure(4, weight=1)

        self._build_tab_intro(
            frm,
            'reports.v2.tab.evidence_pack.intro',
            'Track completion of governance requirements. Required for ISO 30401 / ISO 9001 audit readiness.',
            row=0,
        )

        # Header
        header = ttk.Frame(frm)
        header.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, 0))
        header.grid_columnconfigure(0, weight=1)
        title_row = ttk.Frame(header)
        title_row.grid(row=0, column=0, sticky='w')
        ttk.Label(title_row, text=self.tr('insights.evp.title', default='Evidence Pack Checklist (Annex F)'), style='Title.TLabel').grid(row=0, column=0, sticky='w')
        self._add_help_icon(
            title_row, row=0, column=1,
            title_key='reports.help.evp.overview.title',
            body_key='reports.help.evp.overview.body',
            default_title='About the Evidence Pack',
            default_body=(
                "This is your audit-readiness checklist for ISO 30401 (KM management) "
                "compliance.\n\n"
                "Each requirement represents a piece of evidence auditors look for. "
                "Check off each item as you complete it, and link to the supporting "
                "documents.\n\n"
                "When all 11 requirements are met, your KM system is audit-ready.\n\n"
                "Save your progress regularly — items are checked individually, not "
                "all at once."
            ),
        )
        ttk.Label(
            header,
            text=self.tr('insights.evp.subtitle', default='Mark each item as satisfied, add an evidence reference and notes, then click Save.'),
            style='Muted.TLabel',
        ).grid(row=1, column=0, sticky='w')

        # Progress summary row with status text + progress bar
        prog_row = ttk.Frame(frm)
        prog_row.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(SPACING['md'], SPACING['sm']))
        prog_row.grid_columnconfigure(1, weight=1)
        self.evp_status_var = tk.StringVar(
            value=self.tr('reports.v2.evp.status_fmt', default='Evidence Pack Status: {satisfied} / {total} complete', satisfied=0, total=11)
        )
        ttk.Label(prog_row, textvariable=self.evp_status_var, font=('Segoe UI', 11, 'bold')).grid(
            row=0, column=0, sticky='w', padx=(0, 12))
        self.evp_fraction_var = tk.StringVar(value=self.tr('insights.evp.fraction', default='{satisfied} / {total} satisfied', satisfied=0, total=11))
        self.evp_progress_var = tk.DoubleVar(value=0)
        ttk.Progressbar(
            prog_row, variable=self.evp_progress_var, maximum=11,
            bootstyle='success', length=300,
        ).grid(row=0, column=1, sticky='ew', ipady=4)
        ttk.Label(prog_row, textvariable=self.evp_fraction_var, style='Muted.TLabel').grid(
            row=0, column=2, sticky='e', padx=(12, 0))

        # Scrollable grouped checklist
        scroll = ScrollableFrame(frm)
        scroll.grid(row=4, column=0, sticky='nsew', padx=PADX, pady=(0, 0))
        checklist = scroll.content
        checklist.grid_columnconfigure(0, weight=1)

        self._evp_check_vars = {}    # item_text -> BooleanVar
        self._evp_ref_vars = {}      # item_text -> StringVar
        self._evp_notes_vars = {}    # item_text -> StringVar
        self._evp_status_indicators = {}  # item_text -> Label
        self._evp_mark_complete_buttons = {}  # item_text -> Button
        self._evp_checklist_frame = checklist
        self._evp_rows_built = False

        # Sticky save bar at the bottom of the panel
        save_row = ttk.Frame(frm, padding=(SPACING['md'], SPACING['sm']))
        save_row.grid(row=5, column=0, sticky='ew', padx=PADX, pady=(SPACING['sm'], PADY))
        save_row.grid_columnconfigure(0, weight=1)
        ttk.Label(
            save_row,
            text=self.tr('reports.v2.evp.save_hint', default='Changes are not stored until you save.'),
            style='Muted.TLabel',
        ).grid(row=0, column=0, sticky='w')
        ttk.Button(
            save_row, text=self.tr('insights.evp.action.save', default='Save Evidence Pack'), style='Action.TButton',
            command=self._save_evidence_pack,
        ).grid(row=0, column=1, sticky='e')

    def _evp_render_status_indicator(self, item):
        widget = self._evp_status_indicators.get(item)
        if widget is None:
            return
        var = self._evp_check_vars.get(item)
        if var is not None and var.get():
            widget.configure(text=self.tr('reports.v2.evp.status.complete', default='✓ Complete'), foreground='#15803d')
        else:
            widget.configure(text=self.tr('reports.v2.evp.status.pending', default='○ Pending'), foreground='#b45309')

    def _evp_toggle_item(self, item):
        var = self._evp_check_vars.get(item)
        if var is not None:
            var.set(not var.get())
        self._evp_render_status_indicator(item)
        self._update_evp_progress()

    def _evp_show_item_help(self, item):
        detailed = self.EVIDENCE_PACK_HELP_DETAILED.get(item)
        if detailed:
            title_key, body_key, default_title, default_body = detailed
            self._show_reports_help_popup(
                title_key=title_key,
                body_key=body_key,
                default_title=default_title,
                default_body=default_body,
            )
            return
        key, default_text = self.EVIDENCE_PACK_HELP.get(item, (None, ''))
        if not key:
            return
        text = self.tr(key, default=default_text)
        messagebox.showinfo(
            self.tr('reports.v2.evp.help.title', default='Evidence required'),
            text,
        )

    def refresh_evidence_pack(self):
        if not hasattr(self, '_evp_checklist_frame'):
            return
        checklist = self._evp_checklist_frame
        rows = _db.list_evidence_pack_checks()
        rows_by_item = {r['check_item']: r for r in rows}

        if not self._evp_rows_built:
            for child in checklist.winfo_children():
                child.destroy()
            row_cursor = 0
            for group_key, tr_key, default_label, items in self.EVIDENCE_PACK_GROUPS:
                section = ttk.LabelFrame(
                    checklist,
                    text=self.tr(tr_key, default=default_label),
                )
                section.grid(row=row_cursor, column=0, sticky='ew', pady=(0, SPACING['md']))
                row_cursor += 1
                section.grid_columnconfigure(2, weight=1)
                section.grid_columnconfigure(3, weight=1)
                # Section column headers
                hdr_row = ttk.Frame(section)
                hdr_row.grid(row=0, column=0, columnspan=6, sticky='ew', padx=4, pady=(0, 4))
                hdr_row.grid_columnconfigure(2, weight=1)
                hdr_row.grid_columnconfigure(3, weight=1)
                ttk.Label(hdr_row, text=self.tr('insights.evp.col.check_item', default='Check Item'), font=('Segoe UI', 9, 'bold')).grid(row=0, column=1, sticky='w', padx=(20, 6))
                ttk.Label(hdr_row, text=self.tr('insights.evp.col.evidence_reference', default='Evidence Reference'), font=('Segoe UI', 9, 'bold')).grid(row=0, column=2, sticky='w')
                ttk.Label(hdr_row, text=self.tr('insights.evp.col.notes', default='Notes'), font=('Segoe UI', 9, 'bold')).grid(row=0, column=3, sticky='w')
                ttk.Label(hdr_row, text=self.tr('reports.v2.evp.col.status', default='Status'), font=('Segoe UI', 9, 'bold')).grid(row=0, column=4, sticky='w')
                inner_row = 1
                for item in items:
                    if item not in rows_by_item:
                        continue
                    r = rows_by_item[item]
                    display_item = self._tr_evidence_item(item)
                    check_var = tk.BooleanVar(value=bool(r.get('is_satisfied', 0)))
                    ref_var = tk.StringVar(value=r.get('evidence_reference') or '')
                    notes_var = tk.StringVar(value=r.get('notes') or '')

                    chk = ttk.Checkbutton(
                        section, variable=check_var,
                        command=lambda it=item: (self._evp_render_status_indicator(it), self._update_evp_progress()),
                    )
                    chk.grid(row=inner_row, column=0, sticky='w', padx=(8, 0), pady=4)

                    text_frame = ttk.Frame(section)
                    text_frame.grid(row=inner_row, column=1, sticky='w', padx=(0, 8), pady=4)
                    ttk.Label(text_frame, text=display_item, wraplength=240, justify='left').grid(row=0, column=0, sticky='w')
                    evp_muted_fg = get_muted_foreground()
                    evp_accent_fg = get_theme_color('primary', '#2563eb')
                    help_lbl = ttk.Label(text_frame, text='?', cursor='hand2', font=('Segoe UI', 10, 'bold'), foreground=evp_muted_fg)
                    help_lbl.grid(row=0, column=1, sticky='w', padx=(4, 0))
                    help_lbl.bind('<Button-1>', lambda _e, it=item: self._evp_show_item_help(it))
                    help_lbl.bind('<Enter>', lambda _e, w=help_lbl, c=evp_accent_fg: w.configure(foreground=c))
                    help_lbl.bind('<Leave>', lambda _e, w=help_lbl, c=evp_muted_fg: w.configure(foreground=c))
                    Tooltip(help_lbl, self.tr('reports.v2.evp.help.tooltip', default='What evidence is required?'))

                    ttk.Entry(section, textvariable=ref_var, width=22).grid(row=inner_row, column=2, sticky='ew', padx=(0, 6), pady=4)
                    ttk.Entry(section, textvariable=notes_var, width=22).grid(row=inner_row, column=3, sticky='ew', padx=(0, 6), pady=4)

                    status_lbl = ttk.Label(section, text='', font=('Segoe UI', 9, 'bold'))
                    status_lbl.grid(row=inner_row, column=4, sticky='w', padx=(0, 6))

                    mark_btn = ttk.Button(
                        section,
                        text=self.tr('reports.v2.evp.action.mark_complete', default='Mark complete'),
                        style='Link.TButton',
                        command=lambda it=item: self._evp_toggle_item(it),
                    )
                    mark_btn.grid(row=inner_row, column=5, sticky='e', padx=(0, 8))

                    self._evp_check_vars[item] = check_var
                    self._evp_ref_vars[item] = ref_var
                    self._evp_notes_vars[item] = notes_var
                    self._evp_status_indicators[item] = status_lbl
                    self._evp_mark_complete_buttons[item] = mark_btn
                    self._evp_render_status_indicator(item)
                    inner_row += 1
            self._build_evp_disposal_traceability_section(checklist, row=row_cursor)
            self._evp_rows_built = True
        else:
            for r in rows:
                item = r['check_item']
                if item in self._evp_check_vars:
                    self._evp_check_vars[item].set(bool(r.get('is_satisfied', 0)))
                    self._evp_ref_vars[item].set(r.get('evidence_reference') or '')
                    self._evp_notes_vars[item].set(r.get('notes') or '')
                    self._evp_render_status_indicator(item)
            self._evp_render_disposal_status()

        self._update_evp_progress()

    def _update_evp_progress(self):
        if not hasattr(self, '_evp_check_vars'):
            return
        satisfied = sum(1 for v in self._evp_check_vars.values() if v.get())
        total = len(self._evp_check_vars)
        if hasattr(self, 'evp_fraction_var'):
            self.evp_fraction_var.set(self.tr('insights.evp.fraction', default='{satisfied} / {total} satisfied', satisfied=satisfied, total=total))
        if hasattr(self, 'evp_status_var'):
            self.evp_status_var.set(self.tr(
                'reports.v2.evp.status_fmt',
                default='Evidence Pack Status: {satisfied} / {total} complete',
                satisfied=satisfied,
                total=total,
            ))
        if hasattr(self, 'evp_progress_var'):
            self.evp_progress_var.set(satisfied)

    def _save_evidence_pack(self):
        if not hasattr(self, '_evp_check_vars'):
            return
        for item, check_var in self._evp_check_vars.items():
            _db.upsert_evidence_pack_check(
                check_item=item,
                is_satisfied=check_var.get(),
                reference=self._evp_ref_vars.get(item, tk.StringVar()).get(),
                notes=self._evp_notes_vars.get(item, tk.StringVar()).get(),
                actor_id=self.current_user_actor_id,
            )
        self._update_evp_progress()
        messagebox.showinfo(
            self.tr('insights.evp.dialog.title', default='Evidence Pack'),
            self.tr('insights.evp.message.saved', default='Evidence pack saved successfully.'),
        )
