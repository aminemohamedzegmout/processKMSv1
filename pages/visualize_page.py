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

from services.asset_service import get_knowledge_asset, get_knowledge_assets_catalog
from services.activity_service import add_bookmark, bookmark_feature_enabled, has_bookmark, remove_bookmark
from services.process_service import get_interactions_by_process, get_process_by_id

from database import _fetch_actor_name
from rendering.graph import generate_graph, generate_bpmn, generate_institution_bpmn
from analytics.kpi import get_monthly_review_snapshot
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
from governance import can_view_asset, can_view_process, get_current_user, log_access_denied
from services.workflows.process_wizard import process_wizard_quality_report, process_wizard_auto_number
from ui_shared.forms.process_fields import get_process_field_options, bind_institution_department, build_process_governance_fields
from policy.navigation_policy import can_role_access_page, can_view_page, can_view_tab, get_allowed_pages, get_allowed_tabs
from ui_components.task_editor_dialog import open_task_editor
from ui_components.design_system import (
    create_empty_state,
    create_help_button,
    create_page_header,
)
from ui_infra.ui_safe import safe_get, safe_get_current_tab_name, widget_exists
from ui_components.scrollable_frame import ScrollableFrame
from ui_shared.tokens import SPACING, SECTION_GAP, CARD_GAP, MIN_WINDOW_SIZE, make_section, make_card


PADX, PADY = 12, 8
LOGGER = logging.getLogger(__name__)


# Classification filter options shown above each diagram. Maps the dropdown
# label to the actual classification value to filter by ('' = no filter).
_CLASSIFICATION_FILTER_OPTIONS = (
    ('viz.v2.filter.all', 'All', ''),
    ('viz.v2.filter.public', 'Public only', 'Public'),
    ('viz.v2.filter.internal', 'Internal only', 'Internal'),
    ('viz.v2.filter.confidential', 'Confidential only', 'Confidential'),
)


# Sample process names suggested in the empty states. Pure UX hints — they
# don't have to exist in the database; they show users what real choices look
# like before they pick one from the dropdown.
_SAMPLE_PROCESS_NAMES = ("Annual Performance Review", "Document Approval Workflow")


# Keys that map a tab name to (legend, help_title, help_body) translation
# defaults. Centralized so the labels stay consistent across builders.
_TAB_HELP = {
    'Process Flow': {
        'help_title': 'Process Flow Diagram',
        'help_body': (
            'Visualizes one process as a step-by-step diagram.\n\n'
            'Reading the diagram:\n'
            '- Boxes = tasks/activities\n'
            '- Arrows = sequence (which task follows which)\n'
            '- Decision diamonds = conditional branches\n'
            '- Labels show task names and assigned actors\n\n'
            'Use this to:\n'
            '- Train new team members on a process\n'
            '- Identify redundant or unclear steps\n'
            '- Communicate the process visually\n'
            '- Spot circular dependencies'
        ),
        'legend': (
            'Legend:\n'
            '⬜ Box = Task / activity\n'
            '➡ Arrow = Sequence\n'
            '◆ Diamond = Decision branch\n'
            '◯ Circle = Start / end event'
        ),
    },
    'Interactions': {
        'help_title': 'Process Interactions Diagram',
        'help_body': (
            'Shows the people involved in a process and how work flows between them.\n\n'
            'Reading the diagram:\n'
            '- Nodes = actors (people or roles)\n'
            '- Arrows = handoffs from one actor to another\n'
            '- Numbers = frequency of handoffs\n'
            '- Self-loops = consecutive tasks by the same person\n\n'
            'Use this to:\n'
            '- Identify communication bottlenecks\n'
            '- Spot single points of failure\n'
            '- See if processes use too many handoffs\n'
            '- Plan backup coverage'
        ),
        'legend': (
            'Legend:\n'
            '⬤ Node = Actor (person or role)\n'
            '➡ Arrow = Handoff direction\n'
            '🔢 Number on arrow = Number of handoffs\n'
            '↻ Self-loop = Consecutive tasks by same actor'
        ),
    },
    'Institution': {
        'help_title': 'Institution Map',
        'help_body': (
            "Shows how one institution's processes connect actors.\n\n"
            'Reading the diagram:\n'
            '- Nodes = actors within the selected institution\n'
            '- Arrows = work handoffs\n'
            '- Numbers = handoff frequency\n\n'
            'Below the map, you see the tasks for the focal actor.\n\n'
            'Use this to:\n'
            '- Understand cross-process coordination within an institution\n'
            '- Identify key actors\n'
            '- Plan institution-wide improvements'
        ),
        'legend': (
            'Legend:\n'
            '⬤ Node = Actor in this institution\n'
            '➡ Arrow = Work handoff\n'
            '🔢 Number = Handoff frequency'
        ),
    },
    'Departments': {
        'help_title': 'Department Map',
        'help_body': (
            'Shows how departments interact through processes.\n\n'
            'Reading the diagram:\n'
            '- Nodes = departments\n'
            '- Arrows = handoffs between departments\n'
            '- Numbers = frequency of cross-department work\n'
            '- Self-loops = work within the department\n\n'
            'Use this to:\n'
            '- Identify cross-department dependencies\n'
            '- Spot coordination problems\n'
            '- Plan inter-department training\n'
            '- Justify new staffing or tools'
        ),
        'legend': (
            'Legend:\n'
            '🟦 Node = Department\n'
            '➡ Arrow = Work handoff direction\n'
            '🔢 Number on arrow = Number of handoffs\n'
            '↻ Self-loop = Internal department work'
        ),
    },
    'System Map': {
        'help_title': 'System Overview',
        'help_body': (
            'High-level view of all actors and their interactions across all processes.\n\n'
            'Reading the diagram:\n'
            '- Nodes = actors (people or roles)\n'
            '- Arrows = handoffs across all processes\n'
            '- Numbers = total frequency\n'
            '- Cluster patterns reveal team structure\n\n'
            'Use this to:\n'
            '- See the big picture\n'
            '- Identify isolated actors\n'
            '- Spot key network hubs\n'
            '- Plan organization-wide changes'
        ),
        'legend': (
            'Legend:\n'
            '⬤ Node = Actor (person or role)\n'
            '➡ Arrow = Handoff (any process)\n'
            '🔢 Number on arrow = Total frequency\n'
            'Clusters = Team structure'
        ),
    },
    'Process Read': {
        'help_title': 'Process Consultation View',
        'help_body': (
            'Read-only consultation view of a process for review and reference.\n\n'
            'Includes:\n'
            '- Full process description\n'
            '- Embedded process flow diagram\n'
            '- Owner, validator, classification, and review schedule\n'
            '- Linked knowledge assets\n\n'
            'Use this to:\n'
            '- Review a process before applying it\n'
            '- Share with auditors or external reviewers\n'
            '- Print or export for offline reference\n\n'
            'Click Bookmark to save this view to your bookmarks.'
        ),
        'legend': None,
    },
    'Knowledge Asset Read': {
        'help_title': 'Asset Consultation View',
        'help_body': (
            'Read-only consultation view of a knowledge asset.\n\n'
            'Includes:\n'
            '- Full content (if documented)\n'
            '- Linked process context\n'
            '- Document info (owner, validator, classification, dates)\n\n'
            'Use this to:\n'
            '- Review the asset before using it\n'
            '- Verify it\'s current and approved\n'
            '- Share with auditors\n\n'
            'Click Bookmark to save this view to your bookmarks.'
        ),
        'legend': None,
    },
}


_TAB_KEY_SLUG = {
    'Process Flow': 'process_flow',
    'Interactions': 'interactions',
    'Institution': 'institution',
    'Departments': 'departments',
    'System Map': 'system_map',
    'Process Read': 'process_read',
    'Knowledge Asset Read': 'knowledge_asset_read',
}


class VisualizePageMixin:

    def _visualize_bookmark_button_text(self, item_type, item_id):
        if not bookmark_feature_enabled() or not self.current_user_actor_id or not item_id:
            return self.tr('visualize.bookmark.off', default='☆ Bookmark')
        return self.tr('visualize.bookmark.on', default='⭐ Bookmarked') if has_bookmark(self.current_user_actor_id, item_type, item_id) else self.tr('visualize.bookmark.off', default='☆ Bookmark')

    def _refresh_process_read_bookmark_ui(self):
        if not hasattr(self, 'btn_process_read_bookmark'):
            return
        pid = getattr(self, 'current_process_read_id', None)
        enabled = bookmark_feature_enabled() and bool(pid)
        self.process_read_bookmark_var.set(self._visualize_bookmark_button_text('process', pid))
        self._set_button_state(
            self.btn_process_read_bookmark,
            enabled,
            self.tr('visualize.bookmark.tip.save_process', default='Save this process to My Work bookmarks.') if enabled else self.tr('visualize.bookmark.tip.open_process_first', default='Open a process first.'),
        )

    def _refresh_asset_read_bookmark_ui(self):
        if not hasattr(self, 'btn_asset_read_bookmark'):
            return
        aid = getattr(self, 'current_asset_read_id', None)
        enabled = bookmark_feature_enabled() and bool(aid)
        self.asset_read_bookmark_var.set(self._visualize_bookmark_button_text('asset', aid))
        self._set_button_state(
            self.btn_asset_read_bookmark,
            enabled,
            self.tr('visualize.bookmark.tip.save_asset', default='Save this asset to My Work bookmarks.') if enabled else self.tr('visualize.bookmark.tip.open_asset_first', default='Open a knowledge asset first.'),
        )

    def _toggle_process_read_bookmark(self):
        pid = getattr(self, 'current_process_read_id', None)
        if not bookmark_feature_enabled() or not pid:
            return
        if has_bookmark(self.current_user_actor_id, 'process', pid):
            remove_bookmark(self.current_user_actor_id, 'process', pid)
        else:
            add_bookmark(self.current_user_actor_id, 'process', pid)
        self._refresh_process_read_bookmark_ui()
        self.refresh_my_work()

    def _toggle_asset_read_bookmark(self):
        aid = getattr(self, 'current_asset_read_id', None)
        if not bookmark_feature_enabled() or not aid:
            return
        if has_bookmark(self.current_user_actor_id, 'asset', aid):
            remove_bookmark(self.current_user_actor_id, 'asset', aid)
        else:
            add_bookmark(self.current_user_actor_id, 'asset', aid)
        self._refresh_asset_read_bookmark_ui()
        self.refresh_my_work()

    def show_visualize(self, tab='Process Flow'):
        t = self.tr
        tab_aliases = {
            'BPMN': 'Process Flow',
            'Process Flow': 'Process Flow',
            'Interactions': 'Interactions',
            'Institution': 'Institution',
            'Departments': 'Departments',
            'System Map': 'System Map',
            'Process Read': 'Process Read',
            'Knowledge Asset Read': 'Knowledge Asset Read',
            t('visualize.tab.process_flow', default='Process Flow'): 'Process Flow',
            t('visualize.tab.system_map', default='System Map'): 'System Map',
            t('visualize.tab.process_read', default='Process Read'): 'Process Read',
            t('visualize.tab.knowledge_asset_read', default='Knowledge Asset Read'): 'Knowledge Asset Read',
        }
        target = tab_aliases.get(tab, 'Process Flow')
        self.show_page('Visualizations')
        if not hasattr(self, 'visualize_tab_ids'):
            return
        if not can_view_tab(self._current_user_role(), 'Visualize', target):
            allowed_tabs = get_allowed_tabs(self._current_user_role(), 'Visualize')
            target = allowed_tabs[0] if allowed_tabs else None
            if not target:
                self.show_page(self._first_allowed_page())
                return
        tab_id = self.visualize_tab_ids.get(target)
        if tab_id:
            self.visualize_notebook.select(tab_id)
            self._ensure_visualize_tab_built(target)
            self._refresh_visualize_tab(target)

    def _build_visualize_tab(self, frm):
        frm.grid_rowconfigure(2, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        page_header = create_page_header(
            header_row,
            'visualize.intro.title',
            'visualize.intro.subtitle',
            tr_func=self.tr,
        )
        page_header.grid(row=0, column=0, sticky='ew')

        page_help_btn = create_help_button(
            header_row,
            on_click=self._show_visualize_help_popup,
        )
        page_help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 12), pady=8)
        Tooltip(page_help_btn, self.tr('viz.v2.help.page.tooltip', default='About Visualizations'))

        # Acting-as change banner (hidden until the parent app flags an actor switch).
        self.visualize_acting_as_banner = tk.Frame(frm, bg='#fcf8e3', padx=10, pady=6)
        self.visualize_acting_as_banner.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(2, 4))
        self.visualize_acting_as_banner.grid_columnconfigure(0, weight=1)
        self.visualize_acting_as_banner_label = tk.Label(
            self.visualize_acting_as_banner,
            text='',
            fg='#8a6d3b',
            bg='#fcf8e3',
            anchor='w',
            padx=8,
            pady=4,
        )
        self.visualize_acting_as_banner_label.grid(row=0, column=0, sticky='ew')
        self.visualize_acting_as_refresh_btn = ttk.Button(
            self.visualize_acting_as_banner,
            text=self.tr('viz.v2.banner.refresh_now', default='Refresh now'),
            command=self._visualize_refresh_after_acting_as_change,
        )
        self.visualize_acting_as_refresh_btn.grid(row=0, column=1, padx=(8, 4))
        self.visualize_acting_as_dismiss_btn = ttk.Button(
            self.visualize_acting_as_banner,
            text=self.tr('viz.v2.banner.dismiss', default='Dismiss'),
            command=self._dismiss_visualize_acting_as_banner,
        )
        self.visualize_acting_as_dismiss_btn.grid(row=0, column=2, padx=(0, 4))
        self.visualize_acting_as_banner.grid_remove()

        self.visualize_notebook = ttk.Notebook(frm)
        self.visualize_notebook.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))

        tab_names = get_allowed_tabs(self._current_user_role(), 'Visualize')
        self.visualize_tab_ids = {}
        self.visualize_tab_frames = {}
        self.visualize_tab_built = {}

        for tab_name in tab_names:
            tab_frame = ttk.Frame(self.visualize_notebook)
            tab_frame.grid_rowconfigure(0, weight=1)
            tab_frame.grid_columnconfigure(0, weight=1)
            self.visualize_notebook.add(
                tab_frame,
                text=self.tr(f"visualize.tab.{tab_name.lower().replace(' ', '_')}", default=tab_name),
            )
            tab_id = self.visualize_notebook.tabs()[-1]
            self.visualize_tab_ids[tab_name] = tab_id
            self.visualize_tab_frames[tab_name] = tab_frame
            self.visualize_tab_built[tab_name] = False

        default_tab = 'Process Flow' if 'Process Flow' in self.visualize_tab_ids else (tab_names[0] if tab_names else None)
        if default_tab:
            self._ensure_visualize_tab_built(default_tab)
        self.visualize_notebook.bind('<<NotebookTabChanged>>', self._on_visualize_tab_changed)

    def _current_visualize_tab_name(self):
        tab_name = safe_get_current_tab_name(getattr(self, 'visualize_notebook', None), getattr(self, 'visualize_tab_ids', {}))
        if not tab_name:
            LOGGER.debug('[ui-safe] current Visualize tab unavailable')
            return None
        return tab_name

    def _on_visualize_tab_changed(self, _event=None):
        tab_name = self._select_allowed_tab(self.visualize_notebook, self.visualize_tab_ids, 'Visualize', 'Process Flow')
        if not tab_name:
            LOGGER.debug('[ui-safe] skip Visualize tab change: tab unavailable')
            return
        self._ensure_visualize_tab_built(tab_name)
        self._refresh_visualize_tab(tab_name)

    def _ensure_visualize_tab_built(self, tab_name):
        if not hasattr(self, 'visualize_tab_built'):
            return
        if self.visualize_tab_built.get(tab_name):
            return
        frame = self.visualize_tab_frames[tab_name]
        builders = {
            'Process Flow': self.build_bpmn_tab,
            'Interactions': self.build_interactions_tab,
            'Institution': self.build_institution_tab,
            'Departments': self.build_departments_tab,
            'System Map': self.build_system_map_tab,
            'Process Read': self.build_process_read_tab,
            'Knowledge Asset Read': self.build_knowledge_asset_read_tab,
        }
        builder = builders.get(tab_name)
        if builder is None:
            return
        builder(frame)
        self.visualize_tab_built[tab_name] = True

    def _refresh_visualize_tab(self, tab_name):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_page_active('Visualize'):
            return
        if tab_name is None:
            LOGGER.debug('[ui-safe] skip Visualize refresh: tab unavailable')
            return
        notebook = getattr(self, 'visualize_notebook', None)
        if not widget_exists(notebook):
            LOGGER.debug('[ui-safe] skip Visualize refresh: notebook unavailable')
            return
        if not can_view_tab(self._current_user_role(), 'Visualize', tab_name):
            tab_name = self._select_allowed_tab(notebook, self.visualize_tab_ids, 'Visualize', 'Process Flow')
            if not tab_name or not can_view_tab(self._current_user_role(), 'Visualize', tab_name):
                self.show_page(self._first_allowed_page())
                return
        self._ensure_visualize_tab_built(tab_name)
        self._sync_visualize_acting_as_banner()
        if tab_name == 'Process Flow':
            self.refresh_bpmn_list()
        elif tab_name == 'Interactions':
            self.refresh_interactions_list()
        elif tab_name == 'Institution':
            self.refresh_institutions()
            self.load_institution()
        elif tab_name == 'Departments':
            self.refresh_departments()
            self.load_department_map(force_reload=True)
        elif tab_name == 'System Map':
            self.load_system_map(force_reload=False)
        elif tab_name == 'Process Read':
            self.refresh_process_read_list()
        elif tab_name == 'Knowledge Asset Read':
            self.refresh_asset_read_list()

    # ------------------------------------------------------------------
    # Help / popup / banner / export / filter helpers (PARTS 1, 2, 4, 5, 8, 9)
    # ------------------------------------------------------------------

    def _show_visualize_help_popup(self):
        title = self.tr(
            'viz.v2.help.page.title',
            default='About Visualizations',
        )
        body = self.tr(
            'viz.v2.help.page.body',
            default=(
                'Visualizations help you understand your knowledge ecosystem visually.\n\n'
                'The 6 view types each show a different angle:\n\n'
                '📊 Process Flow — Step-by-step diagram of one process\n'
                '🔄 Interactions — Who hands work to whom in a process\n'
                '🏛️ Institution — Connections within one institution\n'
                '🏢 Departments — Cross-department workflow patterns\n'
                '🗺️ System Map — Top-level view of all actors and their interactions\n'
                '📄 Process Consultation — Read-only view of process details\n'
                '📑 Asset Consultation — Read-only view of a knowledge asset\n\n'
                'Use these to spot bottlenecks, isolated teams, and opportunities for improvement.\n\n'
                'For audit and reports, use the Export button on each tab to save the diagram as an image.'
            ),
        )
        self._show_visualize_popup(title, body)

    def _show_tab_help_popup(self, tab_key):
        descriptor = _TAB_HELP.get(tab_key)
        if not descriptor:
            return
        slug = _TAB_KEY_SLUG.get(tab_key, tab_key.lower().replace(' ', '_'))
        title = self.tr(
            f'viz.v2.help.tab.{slug}.title',
            default=descriptor['help_title'],
        )
        body = self.tr(
            f'viz.v2.help.tab.{slug}.body',
            default=descriptor['help_body'],
        )
        self._show_visualize_popup(title, body)

    def _show_visualize_popup(self, title, body):
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        try:
            popup = tk.Toplevel(parent)
        except Exception:
            return
        popup.title(title or '')
        try:
            popup.transient(parent)
        except tk.TclError:
            pass
        popup.resizable(False, False)

        outer = ttk.Frame(popup, padding=(16, 14))
        outer.pack(fill='both', expand=True)

        ttk.Label(outer, text=title, font=('Segoe UI', 13, 'bold')).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))

        try:
            bg_color = ttk.Style(popup).lookup('TFrame', 'background') or ''
        except tk.TclError:
            bg_color = ''
        if not bg_color:
            try:
                bg_color = popup.cget('background')
            except tk.TclError:
                bg_color = '#ffffff'

        text = tk.Text(
            outer,
            wrap='word',
            height=20,
            width=66,
            relief='flat',
            borderwidth=0,
            font=('Segoe UI', 10),
            background=bg_color,
        )
        text.insert('1.0', body or '')
        text.configure(state='disabled')
        text.pack(fill='both', expand=True)

        ttk.Button(
            outer,
            text=self.tr('viz.v2.help.close', default='Close'),
            command=popup.destroy,
        ).pack(anchor='e', pady=(10, 0))

        popup.update_idletasks()
        try:
            x = parent.winfo_rootx() + 80
            y = parent.winfo_rooty() + 60
            popup.geometry(f'+{x}+{y}')
        except Exception:
            pass
        try:
            popup.deiconify()
            popup.lift()
            popup.focus_force()
        except tk.TclError:
            pass

    def _resolve_actor_label(self, actor_id):
        if actor_id is None or actor_id == '':
            return self.tr('viz.v2.actor.not_assigned', default='Not assigned')
        try:
            name = _fetch_actor_name(int(actor_id))
        except (TypeError, ValueError):
            name = None
        if name:
            return name
        return self.tr(
            'viz.v2.actor.unknown_fmt',
            default='Unknown (id {actor_id})',
            actor_id=actor_id,
        )

    def _resolve_access_group_label(self, group_id):
        unknown = self.tr('viz.v2.access_group_unknown', default='(unknown)')
        if group_id in (None, '', 0):
            return unknown
        try:
            gid = int(group_id)
        except (TypeError, ValueError):
            return unknown
        try:
            from database import get_connection
            row = get_connection().cursor().execute(
                'SELECT name FROM access_groups WHERE id=?', (gid,)
            ).fetchone()
        except Exception:
            LOGGER.exception('[viz] resolve access group failed for id=%s', gid)
            return unknown
        if row and row[0]:
            return row[0]
        return unknown

    def _classification_filter_options(self):
        return [
            (self.tr(key, default=label), value)
            for key, label, value in _CLASSIFICATION_FILTER_OPTIONS
        ]

    def _build_classification_filter(self, parent, attr_name, on_change):
        ttk.Label(
            parent,
            text=self.tr('viz.v2.filter.label', default='Show:'),
        ).pack(side=tk.LEFT, padx=(0, 4))
        options = self._classification_filter_options()
        labels = [label for label, _value in options]
        var = tk.StringVar(value=labels[0])
        cb = ttk.Combobox(
            parent,
            state='readonly',
            values=labels,
            textvariable=var,
            width=18,
        )
        cb.pack(side=tk.LEFT)

        def _on_select(_event=None):
            on_change()

        cb.bind('<<ComboboxSelected>>', _on_select)
        setattr(self, attr_name, var)
        setattr(self, f'{attr_name}_cb', cb)

    def _classification_filter_value(self, attr_name):
        var = getattr(self, attr_name, None)
        if var is None:
            return ''
        label = var.get()
        for entry_label, value in self._classification_filter_options():
            if entry_label == label:
                return value
        return ''

    def _matches_classification_filter(self, classification, filter_value):
        if not filter_value:
            return True
        return (classification or 'Internal') == filter_value

    def _filtered_processes(self, filter_value):
        rows = self._visible_process_rows()
        if not filter_value:
            return rows
        return [p for p in rows if self._matches_classification_filter(p.get('classification'), filter_value)]

    def _filtered_accessible_processes(self, filter_value):
        procs = self._accessible_processes()
        if not filter_value:
            return procs
        return [p for p in procs if self._matches_classification_filter(p.get('classification'), filter_value)]

    def _filtered_visible_assets(self, filter_value):
        actor_id, role = get_current_user(self)
        results = []
        for item in get_knowledge_assets_catalog():
            allowed, _reason = can_view_asset(item, actor_id, role)
            if not allowed:
                continue
            if not self._matches_classification_filter(item.get('classification'), filter_value):
                continue
            results.append(item)
        return results

    def _export_diagram_png(self, viewer, suggested_prefix):
        image = getattr(viewer, '_orig_image', None) if widget_exists(viewer) else None
        if image is None:
            messagebox.showinfo(
                self.tr('viz.v2.export.no_image_title', default='Export'),
                self.tr(
                    'viz.v2.export.no_image_body',
                    default='No diagram is currently rendered. Click Load first, then try again.',
                ),
            )
            return
        today = datetime.now().strftime('%Y-%m-%d')
        safe_prefix = ''.join(c if c.isalnum() or c in ('_', '-') else '_' for c in (suggested_prefix or 'diagram'))
        default_name = f'{safe_prefix}_{today}.png'
        path = filedialog.asksaveasfilename(
            title=self.tr('viz.v2.export.dialog_title', default='Export diagram as PNG'),
            defaultextension='.png',
            filetypes=[('PNG image', '*.png')],
            initialfile=default_name,
        )
        if not path:
            return
        try:
            image.save(path, format='PNG')
        except Exception as exc:
            LOGGER.exception('[viz] export png failed: %s', exc)
            messagebox.showerror(
                self.tr('viz.v2.export.error_title', default='Export failed'),
                str(exc),
            )
            return
        messagebox.showinfo(
            self.tr('viz.v2.export.success_title', default='Export complete'),
            self.tr(
                'viz.v2.export.success_body',
                default='Diagram saved to:\n{path}',
                path=path,
            ),
        )

    def _legend_text_for(self, tab_key):
        descriptor = _TAB_HELP.get(tab_key, {})
        legend = descriptor.get('legend')
        if not legend:
            return None
        slug = _TAB_KEY_SLUG.get(tab_key, tab_key.lower().replace(' ', '_'))
        return self.tr(f'viz.v2.legend.{slug}', default=legend)

    def _empty_state_message(self, tab_key):
        slug = _TAB_KEY_SLUG.get(tab_key, tab_key.lower().replace(' ', '_'))
        title = self.tr(
            f'viz.v2.empty.{slug}.title',
            default='Select a process to begin',
        )
        subtitle = self.tr(
            f'viz.v2.empty.{slug}.subtitle',
            default='Choose from the dropdown above',
        )
        suggestion = self.tr(
            'viz.v2.empty.suggested',
            default="Try: '{first}' or '{second}'",
            first=_SAMPLE_PROCESS_NAMES[0],
            second=_SAMPLE_PROCESS_NAMES[1],
        )
        icon_map = {
            'Process Flow': '📊',
            'Interactions': '🔄',
            'Institution': '🏛️',
            'Departments': '🏢',
            'System Map': '🗺️',
            'Process Read': '📄',
            'Knowledge Asset Read': '📑',
        }
        icon = icon_map.get(tab_key, '📈')
        return f"{icon}  {title}\n\n{subtitle}\n\n{suggestion}"

    def _sync_visualize_acting_as_banner(self):
        banner = getattr(self, 'visualize_acting_as_banner', None)
        if not widget_exists(banner):
            return
        pending = getattr(self, '_visualize_actor_changed_pending', False)
        if not pending:
            try:
                banner.grid_remove()
            except tk.TclError:
                pass
            return
        actor_label = getattr(self, '_visualize_acting_as_label', '') or ''
        message = self.tr(
            'viz.v2.banner.acting_as_changed',
            default='Acting as changed{actor}. Refresh to update view.',
            actor=f' to {actor_label}' if actor_label else '',
        )
        if widget_exists(getattr(self, 'visualize_acting_as_banner_label', None)):
            self.visualize_acting_as_banner_label.configure(text=message)
        try:
            banner.grid()
        except tk.TclError:
            pass

    def _dismiss_visualize_acting_as_banner(self):
        self._visualize_actor_changed_pending = False
        self._sync_visualize_acting_as_banner()

    def _visualize_refresh_after_acting_as_change(self):
        # Re-run whatever is currently selected for the active tab so the user
        # sees fresh data without having to navigate back to the dropdown.
        tab_name = self._current_visualize_tab_name() or 'Process Flow'
        refreshers = {
            'Process Flow': lambda: (self.refresh_bpmn_list(), self.load_bpmn_selected()),
            'Interactions': lambda: (self.refresh_interactions_list(), self.load_inter_selected()),
            'Institution': lambda: (self.refresh_institutions(), self.load_institution()),
            'Departments': lambda: (self.refresh_departments(), self.load_department_map(force_reload=True)),
            'System Map': lambda: self.load_system_map(force_reload=True),
            'Process Read': lambda: self.refresh_process_read_list(),
            'Knowledge Asset Read': lambda: self.refresh_asset_read_list(),
        }
        action = refreshers.get(tab_name)
        if action is not None:
            try:
                action()
            except Exception:
                LOGGER.exception('[viz] refresh after acting-as change failed for tab %s', tab_name)
        self._dismiss_visualize_acting_as_banner()

    # ------------------------------------------------------------------
    # Tab builders
    # ------------------------------------------------------------------

    def build_bpmn_tab(self, frm):
        def controls_builder(controls):
            ttk.Label(controls, text=self.tr('visualize.field.process', default='Process:')).grid(row=0, column=0, sticky='w', padx=(0, 8), pady=4)
            self.bpmn_cb = ttk.Combobox(controls, state='readonly')
            self.bpmn_cb.grid(row=0, column=1, sticky='ew', pady=4)
            self.bpmn_cb.bind('<<ComboboxSelected>>', lambda _e: self.load_bpmn_selected())
            controls.columnconfigure(1, weight=1)

        def buttons_builder(actions):
            ttk.Button(actions, text=self.tr('visualize.btn.load', default='Load'), width=12, command=self.load_bpmn_selected).pack(side=tk.LEFT, padx=6, pady=4)
            ttk.Button(actions, text=self.tr('visualize.btn.refresh', default='Refresh'), width=12, command=self.load_bpmn_selected).pack(side=tk.LEFT, padx=6, pady=4)
            ttk.Button(
                actions,
                text=self.tr('viz.v2.btn.export_png', default='Export as PNG'),
                width=14,
                command=lambda: self._export_diagram_png(self.bpmn_viewer, 'process_flow'),
            ).pack(side=tk.LEFT, padx=6, pady=4)

        def filter_builder(parent):
            self._build_classification_filter(parent, 'bpmn_classification_filter', self.refresh_bpmn_list)

        _page, self.bpmn_viewer, self.bpmn_canvas = self.build_graph_page(
            frm,
            self.tr('visualize.tab.process_flow', default='Process Flow'),
            controls_builder,
            self.load_bpmn_selected,
            buttons_builder,
            help_callback=lambda: self._show_tab_help_popup('Process Flow'),
            legend_text=self._legend_text_for('Process Flow'),
            filter_builder=filter_builder,
        )
        self._graph_placeholder(self.bpmn_viewer, self._empty_state_message('Process Flow'))

    def refresh_bpmn_list(self):
        if not self._widget_is_alive(getattr(self, 'bpmn_cb', None)):
            return
        current = self.bpmn_cb.get().strip()
        filter_value = self._classification_filter_value('bpmn_classification_filter')
        rows = self._filtered_processes(filter_value)
        procs = [(p['id'], f"{p['id']}: {self._format_process_list_label(p)}", p) for p in rows]
        self.all_bpmn = procs
        self._bpmn_option_meta = {label: proc for _, label, proc in procs}
        values = [v for _, v, _ in procs]
        self.bpmn_cb['values'] = values
        if procs:
            if current in values:
                self.bpmn_cb.set(current)
            else:
                self.bpmn_cb.current(0)
        else:
            self.bpmn_cb.set('')
            self._graph_placeholder(self.bpmn_viewer, self._empty_state_message('Process Flow'))

    def load_bpmn_selected(self):
        started = time.perf_counter()
        sel = self.bpmn_cb.get().strip()
        if not sel:
            self._graph_placeholder(self.bpmn_viewer)
            return
        pid = int(sel.split(':', 1)[0])
        if self._should_skip_render_request('BPMN', pid, mode='bpmn'):
            self._perf('bpmn_render_request_skipped', started)
            return
        proc = self._bpmn_option_meta.get(sel) if hasattr(self, '_bpmn_option_meta') else get_process_by_id(pid)
        actor_id, role = get_current_user(self)
        can_view, view_reason = can_view_process(proc or {'id': pid}, actor_id, role)
        if not can_view:
            log_access_denied(actor_id, 'process', pid, view_reason, context='BPMN Open')
            self._graph_placeholder(self.bpmn_viewer, self.tr('visualize.placeholder.no_accessible', default='No accessible data to render (access restrictions may apply).'))
            messagebox.showwarning(
                self.tr('visualize.dialog.access_title', default='Access'),
                self.tr('visualize.dialog.restricted_request_access', default='Restricted. Request access from Admin. {reason}', reason=view_reason),
            )
            return
        tasks = self._accessible_tasks_for_process(pid)
        LOGGER.debug('[ui] bpmn load pid=%s tasks=%s', pid, len(tasks))
        if not tasks:
            self._graph_placeholder(self.bpmn_viewer, self.tr('visualize.placeholder.no_accessible', default='No accessible data to render (access restrictions may apply).'))
            return

        def render():
            return generate_bpmn(pid, tasks)

        async_render(self, self.bpmn_canvas, render, loading_text=self.tr('visualize.loading.bpmn', default='Rendering process flow…'), on_error=lambda exc: self._graph_error(self.tr('visualize.error.bpmn', default='Process Flow Render Error'), exc, self.bpmn_viewer))
        self._perf('bpmn_render_request', started)

    def build_interactions_tab(self, frm):
        def controls_builder(controls):
            ttk.Label(controls, text=self.tr('visualize.field.process', default='Process:')).grid(row=0, column=0, sticky='w', padx=(0, 8), pady=4)
            self.inter_cb = ttk.Combobox(controls, state='readonly')
            self.inter_cb.grid(row=0, column=1, sticky='ew', pady=4)
            self.inter_cb.bind('<<ComboboxSelected>>', lambda _e: self.load_inter_selected())
            controls.columnconfigure(1, weight=1)

        def buttons_builder(actions):
            ttk.Button(actions, text=self.tr('visualize.btn.load', default='Load'), width=12, command=self.load_inter_selected).pack(side=tk.LEFT, padx=6, pady=4)
            ttk.Button(actions, text=self.tr('visualize.btn.refresh', default='Refresh'), width=12, command=self.load_inter_selected).pack(side=tk.LEFT, padx=6, pady=4)
            ttk.Button(
                actions,
                text=self.tr('viz.v2.btn.export_png', default='Export as PNG'),
                width=14,
                command=lambda: self._export_diagram_png(self.int_viewer, 'interactions'),
            ).pack(side=tk.LEFT, padx=6, pady=4)

        def filter_builder(parent):
            self._build_classification_filter(parent, 'interactions_classification_filter', self.refresh_interactions_list)

        _page, self.int_viewer, self.int_canvas = self.build_graph_page(
            frm,
            self.tr('visualize.tab.interactions', default='Interactions'),
            controls_builder,
            self.load_inter_selected,
            buttons_builder,
            help_callback=lambda: self._show_tab_help_popup('Interactions'),
            legend_text=self._legend_text_for('Interactions'),
            filter_builder=filter_builder,
        )
        self._graph_placeholder(self.int_viewer, self._empty_state_message('Interactions'))

    def refresh_interactions_list(self):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_visualize_tab_active('Interactions'):
            LOGGER.debug('[ui-safe] skip interactions refresh: tab not active')
            return
        if not widget_exists(getattr(self, 'inter_cb', None)):
            LOGGER.debug('[ui-safe] skip interactions refresh: widgets missing')
            return
        current = safe_get(self.inter_cb, default='').strip()
        filter_value = self._classification_filter_value('interactions_classification_filter')
        rows = self._filtered_processes(filter_value)
        procs = [(p['id'], f"{p['id']}: {self._format_process_list_label(p)}", p) for p in rows]
        self.all_inter = procs
        self._inter_option_meta = {label: proc for _, label, proc in procs}
        values = [v for _, v, _ in procs]
        self.inter_cb['values'] = values
        if procs:
            if current in values:
                self.inter_cb.set(current)
            else:
                self.inter_cb.current(0)
        else:
            self.inter_cb.set('')
            self._graph_placeholder(self.int_viewer, self._empty_state_message('Interactions'))

    def load_inter_selected(self):
        if getattr(self, '_ui_rebuilding', False):
            return
        started = time.perf_counter()
        sel = self.inter_cb.get().strip()
        if not sel:
            self._graph_placeholder(self.int_viewer)
            return
        pid = int(sel.split(':', 1)[0])
        if self._should_skip_render_request('Interactions', pid, mode='interactions'):
            self._perf('interactions_render_request_skipped', started)
            return
        proc = self._inter_option_meta.get(sel) if hasattr(self, '_inter_option_meta') else get_process_by_id(pid)
        actor_id, role = get_current_user(self)
        can_view, view_reason = can_view_process(proc or {'id': pid}, actor_id, role)
        if not can_view:
            log_access_denied(actor_id, 'process', pid, view_reason, context='Interactions Open')
            self._graph_placeholder(self.int_viewer, self.tr('visualize.placeholder.no_accessible', default='No accessible data to render (access restrictions may apply).'))
            messagebox.showwarning(
                self.tr('visualize.dialog.access_title', default='Access'),
                self.tr('visualize.dialog.restricted_request_access', default='Restricted. Request access from Admin. {reason}', reason=view_reason),
            )
            return
        ikey = self.cache.interactions_key('process', pid)
        tasks = self._accessible_tasks_for_process(pid)
        interactions = self.cache.interactions_cache.get(ikey)
        if interactions is None:
            interactions = get_interactions_by_process(pid)
            self.cache.interactions_cache[ikey] = interactions
        LOGGER.debug('[ui] interactions load pid=%s tasks=%s edges=%s', pid, len(tasks), len(interactions))
        if len(tasks) < 2 or not interactions:
            self._graph_placeholder(self.int_viewer, self.tr('visualize.placeholder.not_enough_tasks', default='Not enough tasks to infer interactions.'))
            return

        def render():
            return generate_graph(f'inter_proc_{pid}', interactions)

        async_render(self, self.int_canvas, render, loading_text=self.tr('visualize.loading.interactions', default='Rendering interactions…'), on_error=lambda exc: self._graph_error(self.tr('visualize.error.interactions', default='Interactions Render Error'), exc, self.int_viewer))
        self._perf('interactions_render_request', started)

    def build_institution_tab(self, frm):
        frm.columnconfigure(0, weight=1)
        frm.rowconfigure(1, weight=1)

        def controls_builder(controls):
            ttk.Label(controls, text=self.tr('visualize.field.institution', default='Institution:')).grid(row=0, column=0, sticky='w', padx=(0, 8), pady=4)
            self.inst_cb = ttk.Combobox(controls, state='readonly')
            self.inst_cb.grid(row=0, column=1, sticky='ew', pady=4)
            self.inst_cb.bind('<<ComboboxSelected>>', lambda _e: self.load_institution())
            controls.columnconfigure(1, weight=1)

        def buttons_builder(actions):
            ttk.Button(actions, text=self.tr('visualize.btn.load', default='Load'), width=12, command=self.load_institution).pack(side=tk.LEFT, padx=6, pady=4)
            ttk.Button(actions, text=self.tr('visualize.btn.refresh', default='Refresh'), width=12, command=self.load_institution).pack(side=tk.LEFT, padx=6, pady=4)
            ttk.Button(actions, text=self.tr('visualize.btn.view_bpmn', default='View Process Flow'), width=18, command=self.view_institution_bpmn).pack(side=tk.LEFT, padx=6, pady=4)
            ttk.Button(
                actions,
                text=self.tr('viz.v2.btn.export_png', default='Export as PNG'),
                width=14,
                command=lambda: self._export_diagram_png(self.inst_viewer, 'institution_map'),
            ).pack(side=tk.LEFT, padx=6, pady=4)

        def filter_builder(parent):
            self._build_classification_filter(parent, 'institution_classification_filter', self.load_institution)

        top = ttk.Frame(frm)
        top.grid(row=0, column=0, sticky='nsew')
        top.rowconfigure(0, weight=1)
        top.columnconfigure(0, weight=1)
        top.rowconfigure(0, weight=1)
        top.columnconfigure(0, weight=1)
        _page, self.inst_viewer, self.inst_canvas = self.build_graph_page(
            top,
            self.tr('visualize.tab.institution', default='Institution Map'),
            controls_builder,
            self.load_institution,
            buttons_builder,
            help_callback=lambda: self._show_tab_help_popup('Institution'),
            legend_text=self._legend_text_for('Institution'),
            filter_builder=filter_builder,
        )

        self.inst_tasks = ttk.Treeview(frm, columns=('Task',), show='headings', selectmode='browse', height=7)
        self.inst_tasks.heading('Task', text=self.tr('visualize.heading.tasks', default='Tasks'))
        self.inst_tasks.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        sb = ttk.Scrollbar(frm, orient='vertical', command=self.inst_tasks.yview)
        sb.grid(row=1, column=1, sticky='ns', pady=(0, PADY))
        self.inst_tasks.configure(yscrollcommand=sb.set)

        self._graph_placeholder(self.inst_viewer, self._empty_state_message('Institution'))

    def load_institution(self):
        inst = self.inst_cb.get().strip()
        if not inst:
            self._graph_placeholder(self.inst_viewer, self._empty_state_message('Institution'))
            return
        for row in self.inst_tasks.get_children():
            self.inst_tasks.delete(row)
        filter_value = self._classification_filter_value('institution_classification_filter')
        visible = []
        for proc in self._filtered_accessible_processes(filter_value):
            for task in self._accessible_tasks_for_process(proc['id']):
                if task.get('institution') == inst:
                    visible.append(task)
        tasks = visible
        LOGGER.debug('[ui] institution load institution=%s tasks=%s', inst, len(tasks))
        for t in tasks:
            self.inst_tasks.insert('', 'end', values=(f"{t['actor']}: {t['category']}/{t['subtype']} – {t['label']}",))

        interactions = self._build_interactions_from_tasks(tasks)
        LOGGER.debug('[ui] institution load institution=%s edges=%s', inst, len(interactions))
        if not interactions:
            self._graph_placeholder(self.inst_viewer, self.tr('visualize.placeholder.no_accessible', default='No accessible data to render (access restrictions may apply).'))
            return

        def render():
            return generate_graph(f"inter_inst_{inst.replace(' ', '_')}", interactions)

        async_render(self, self.inst_canvas, render, loading_text=self.tr('visualize.loading.institution', default='Rendering institution map…'), on_error=lambda exc: self._graph_error(self.tr('visualize.error.institution_map', default='Institution Map Error'), exc, self.inst_viewer))

    def view_institution_bpmn(self):
        inst = self.inst_cb.get().strip()
        if not inst:
            self._graph_placeholder(self.inst_viewer, self._empty_state_message('Institution'))
            return
        filter_value = self._classification_filter_value('institution_classification_filter')
        byp = {}
        for proc in self._filtered_accessible_processes(filter_value):
            rows = [t for t in self._accessible_tasks_for_process(proc['id']) if t.get('institution') == inst]
            if rows:
                byp[proc['id']] = [
                    {'actor': t['actor'], 'category': t['category'], 'subtype': t['subtype'], 'label': t['label']}
                    for t in rows
                ]
        if not byp:
            self._graph_placeholder(self.inst_viewer, self.tr('visualize.placeholder.no_accessible', default='No accessible data to render (access restrictions may apply).'))
            return

        def render():
            return generate_institution_bpmn(inst, byp)

        async_render(self, self.inst_canvas, render, loading_text=self.tr('visualize.loading.institution_bpmn', default='Rendering institution process flow…'), on_error=lambda exc: self._graph_error(self.tr('visualize.error.institution_bpmn', default='Institution Process Flow Error'), exc, self.inst_viewer))

    def build_departments_tab(self, frm):
        def controls_builder(controls):
            ttk.Label(controls, text=self.tr('visualize.field.department', default='Department:')).grid(row=0, column=0, sticky='w', padx=(0, 8), pady=4)
            self.dept_cb = ttk.Combobox(controls, state='readonly')
            self.dept_cb.grid(row=0, column=1, sticky='ew', pady=4)
            self.dept_cb.bind('<<ComboboxSelected>>', lambda _e: None)
            controls.columnconfigure(1, weight=1)

        def buttons_builder(actions):
            ttk.Button(actions, text=self.tr('visualize.btn.load', default='Load'), width=12, command=lambda: self.load_department_map(force_reload=True)).pack(side=tk.LEFT, padx=6, pady=4)
            btn = ttk.Button(actions, text=self.tr('visualize.btn.refresh', default='Refresh'), width=12, command=lambda: self.load_department_map(force_reload=True))
            btn.pack(side=tk.LEFT, padx=6, pady=4)
            Tooltip(btn, self.tr('visualize.tooltip.refresh_department_map', default='Refresh Department Map'))
            ttk.Button(
                actions,
                text=self.tr('viz.v2.btn.export_png', default='Export as PNG'),
                width=14,
                command=lambda: self._export_diagram_png(self.dept_viewer, 'department_map'),
            ).pack(side=tk.LEFT, padx=6, pady=4)

        def filter_builder(parent):
            self._build_classification_filter(parent, 'departments_classification_filter', lambda: self.load_department_map(force_reload=True))

        _page, self.dept_viewer, self.dept_canvas = self.build_graph_page(
            frm,
            self.tr('visualize.tab.departments', default='Department Map'),
            controls_builder,
            self.load_department_map,
            buttons_builder,
            help_callback=lambda: self._show_tab_help_popup('Departments'),
            legend_text=self._legend_text_for('Departments'),
            filter_builder=filter_builder,
        )
        self._graph_placeholder(self.dept_viewer, self._empty_state_message('Departments'))

    def load_department_map(self, force_reload=False):
        department = self.dept_cb.get().strip() if hasattr(self, 'dept_cb') else 'All Departments'
        if not department:
            department = 'All Departments'
        filter_value = self._classification_filter_value('departments_classification_filter')
        interactions = []
        counts = {}
        for proc in self._filtered_accessible_processes(filter_value):
            tasks = self._accessible_tasks_for_process(proc['id'])
            for a, b in zip(tasks, tasks[1:]):
                da = a.get('department') or ''
                db = b.get('department') or ''
                if not da or not db:
                    continue
                if department not in ('', 'All Departments') and da != department and db != department:
                    continue
                key = (da, db)
                counts[key] = counts.get(key, 0) + 1
        interactions = [{'from': x, 'to': y, 'weight': w} for (x, y), w in counts.items()]
        LOGGER.debug('[ui] department load department=%s edges=%s', department, len(interactions))
        if not interactions:
            self._graph_placeholder(self.dept_viewer, self.tr('visualize.placeholder.no_accessible', default='No accessible data to render (access restrictions may apply).'))
            return

        async_render(
            self,
            self.dept_canvas,
            lambda: generate_graph(f'inter_department_{department}', interactions),
            loading_text=self.tr('visualize.loading.department', default='Rendering department map…'),
            on_error=lambda exc: self._graph_error(self.tr('visualize.error.department_map', default='Department Map Error'), exc, self.dept_viewer),
        )

    def build_system_map_tab(self, frm):
        def controls_builder(_controls):
            return

        def buttons_builder(actions):
            ttk.Button(
                actions,
                text=self.tr('visualize.btn.load', default='Load'),
                width=12,
                command=lambda: self.load_system_map(force_reload=True),
            ).pack(side=tk.LEFT, padx=6, pady=4)
            btn = ttk.Button(actions, text=self.tr('visualize.btn.refresh', default='Refresh'), width=12, command=lambda: self.load_system_map(force_reload=True))
            btn.pack(side=tk.LEFT, padx=6, pady=4)
            Tooltip(btn, self.tr('visualize.tooltip.refresh_system_map', default='Refresh System Map'))
            ttk.Button(
                actions,
                text=self.tr('viz.v2.btn.export_png', default='Export as PNG'),
                width=14,
                command=lambda: self._export_diagram_png(self.sys_viewer, 'system_overview'),
            ).pack(side=tk.LEFT, padx=6, pady=4)

        def filter_builder(parent):
            self._build_classification_filter(parent, 'system_map_classification_filter', lambda: self.load_system_map(force_reload=True))

        _page, self.sys_viewer, self.sys_canvas = self.build_graph_page(
            frm,
            self.tr('visualize.tab.system_map', default='System Overview'),
            controls_builder,
            self.load_system_map,
            buttons_builder,
            help_callback=lambda: self._show_tab_help_popup('System Map'),
            legend_text=self._legend_text_for('System Map'),
            filter_builder=filter_builder,
        )
        self._graph_placeholder(self.sys_viewer, self._empty_state_message('System Map'))

    def load_system_map(self, force_reload=False):
        filter_value = self._classification_filter_value('system_map_classification_filter')
        counts = {}
        for proc in self._filtered_accessible_processes(filter_value):
            tasks = self._accessible_tasks_for_process(proc['id'])
            for a, b in zip(tasks, tasks[1:]):
                key = (a.get('actor'), b.get('actor'))
                counts[key] = counts.get(key, 0) + 1
        interactions = [{'from': x, 'to': y, 'weight': w} for (x, y), w in counts.items()]
        LOGGER.debug('[ui] system load edges=%s', len(interactions))
        if not interactions:
            self._graph_placeholder(self.sys_viewer, self.tr('visualize.placeholder.no_accessible', default='No accessible data to render (access restrictions may apply).'))
            return

        async_render(
            self,
            self.sys_canvas,
            lambda: generate_graph('inter_system', interactions),
            loading_text=self.tr('visualize.loading.system_map', default='Rendering system map…'),
            on_error=lambda exc: self._graph_error(self.tr('visualize.error.system_map', default='System Map Error'), exc, self.sys_viewer),
        )

    def build_process_read_tab(self, frm):
        frm.columnconfigure(0, weight=1)
        frm.rowconfigure(2, weight=1)

        title_row = ttk.Frame(frm)
        title_row.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 2))
        title_row.columnconfigure(2, weight=1)
        ttk.Label(
            title_row,
            text=self.tr('visualize.tab.process_read', default='Process Consultation'),
            style='Title.TLabel',
        ).grid(row=0, column=0, sticky='w', padx=(0, 6))
        create_help_button(
            title_row,
            on_click=lambda: self._show_tab_help_popup('Process Read'),
        ).grid(row=0, column=1, sticky='w')

        controls = ttk.Frame(frm)
        controls.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(2, PADY))
        controls.columnconfigure(1, weight=1)
        ttk.Label(controls, text=self.tr('visualize.field.process', default='Process:')).grid(row=0, column=0, sticky='w', padx=(0, 8))
        self.process_read_cb = ttk.Combobox(controls, state='readonly')
        self.process_read_cb.grid(row=0, column=1, sticky='ew')
        ttk.Button(controls, text=self.tr('visualize.btn.open', default='Open'), width=12, command=self.load_process_read_selected).grid(row=0, column=2, padx=(8, 0))
        self.current_process_read_id = None
        self.process_read_bookmark_var = tk.StringVar(value=self.tr('visualize.bookmark.off', default='☆ Bookmark'))
        self.btn_process_read_bookmark = ttk.Button(controls, textvariable=self.process_read_bookmark_var, width=14, command=self._toggle_process_read_bookmark)
        self.btn_process_read_bookmark.grid(row=0, column=3, padx=(8, 0))
        ttk.Button(
            controls,
            text=self.tr('viz.v2.btn.export_png', default='Export as PNG'),
            width=14,
            command=self._export_process_read_png,
        ).grid(row=0, column=4, padx=(8, 0))

        self.process_read_scroll = ScrollableFrame(frm)
        self.process_read_scroll.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        self.process_read_body, self.process_read_article = self._build_read_surface(self.process_read_scroll)
        self._render_read_empty_state(
            self.process_read_article,
            self._empty_state_message('Process Read'),
        )
        self.process_read_cb.bind('<<ComboboxSelected>>', lambda _e: self.load_process_read_selected())
        self._refresh_process_read_bookmark_ui()
        bind_mousewheel(self.process_read_scroll, self.process_read_scroll)

    def build_knowledge_asset_read_tab(self, frm):
        frm.columnconfigure(0, weight=1)
        frm.rowconfigure(2, weight=1)

        title_row = ttk.Frame(frm)
        title_row.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 2))
        title_row.columnconfigure(2, weight=1)
        ttk.Label(
            title_row,
            text=self.tr('visualize.tab.knowledge_asset_read', default='Asset Consultation'),
            style='Title.TLabel',
        ).grid(row=0, column=0, sticky='w', padx=(0, 6))
        create_help_button(
            title_row,
            on_click=lambda: self._show_tab_help_popup('Knowledge Asset Read'),
        ).grid(row=0, column=1, sticky='w')

        controls = ttk.Frame(frm)
        controls.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(2, PADY))
        controls.columnconfigure(1, weight=1)
        ttk.Label(controls, text=self.tr('visualize.field.knowledge_asset', default='Knowledge Asset:')).grid(row=0, column=0, sticky='w', padx=(0, 8))
        self.asset_read_cb = ttk.Combobox(controls, state='readonly')
        self.asset_read_cb.grid(row=0, column=1, sticky='ew')
        ttk.Button(controls, text=self.tr('visualize.btn.open', default='Open'), width=12, command=self.load_asset_read_selected).grid(row=0, column=2, padx=(8, 0))
        self.current_asset_read_id = None
        self.asset_read_bookmark_var = tk.StringVar(value=self.tr('visualize.bookmark.off', default='☆ Bookmark'))
        self.btn_asset_read_bookmark = ttk.Button(controls, textvariable=self.asset_read_bookmark_var, width=14, command=self._toggle_asset_read_bookmark)
        self.btn_asset_read_bookmark.grid(row=0, column=3, padx=(8, 0))
        ttk.Button(
            controls,
            text=self.tr('viz.v2.btn.export_png', default='Export as PNG'),
            width=14,
            command=self._export_asset_read_png,
        ).grid(row=0, column=4, padx=(8, 0))

        self.asset_read_scroll = ScrollableFrame(frm)
        self.asset_read_scroll.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))
        self.asset_read_body, self.asset_read_article = self._build_read_surface(self.asset_read_scroll)
        self._render_read_empty_state(
            self.asset_read_article,
            self._empty_state_message('Knowledge Asset Read'),
        )
        self.asset_read_cb.bind('<<ComboboxSelected>>', lambda _e: self.load_asset_read_selected())
        self._refresh_asset_read_bookmark_ui()
        bind_mousewheel(self.asset_read_scroll, self.asset_read_scroll)

    def _build_read_surface(self, scroll):
        body = ttk.Frame(scroll.content)
        body.grid(row=0, column=0, sticky='nsew', padx=8, pady=8)
        body.columnconfigure(0, weight=1)
        article = ttk.Frame(body)
        article.grid(row=0, column=0, sticky='n')
        article.columnconfigure(0, weight=1)

        def _sync_width(_event=None):
            if not self._widget_is_alive(scroll) or not self._widget_is_alive(article):
                return
            available = max(760, scroll.canvas.winfo_width() - 36)
            width = min(980, available)
            article.configure(width=width)
            article._read_wrap_width = width

        scroll.canvas.bind('<Configure>', _sync_width, add='+')
        self.after_idle(_sync_width)
        return body, article

    def _ensure_read_article_frame(self, view_name):
        if view_name == 'process':
            scroll = getattr(self, 'process_read_scroll', None)
            body_attr = 'process_read_body'
            article_attr = 'process_read_article'
        else:
            scroll = getattr(self, 'asset_read_scroll', None)
            body_attr = 'asset_read_body'
            article_attr = 'asset_read_article'
        if not self._widget_is_alive(scroll):
            return None
        body = getattr(self, body_attr, None)
        article = getattr(self, article_attr, None)
        if self._widget_is_alive(body) and self._widget_is_alive(article):
            return article
        body, article = self._build_read_surface(scroll)
        setattr(self, body_attr, body)
        setattr(self, article_attr, article)
        return article

    def refresh_process_read_list(self):
        if not self._widget_is_alive(getattr(self, 'process_read_cb', None)):
            return
        current = self.process_read_cb.get().strip()
        filter_value = (
            self._classification_filter_value('process_read_classification_filter')
            if hasattr(self, 'process_read_classification_filter')
            else ''
        )
        rows = self._filtered_processes(filter_value)
        options = [(p['id'], f"{p['id']}: {self._format_process_list_label(p)}") for p in rows]
        self._process_read_option_meta = {label: pid for pid, label in options}
        values = [label for _pid, label in options]
        self.process_read_cb['values'] = values
        if not values:
            self.process_read_cb.set('')
            self.current_process_read_id = None
            article = self._ensure_read_article_frame('process')
            if article is not None:
                self._render_read_empty_state(article, self._empty_state_message('Process Read'))
            self._refresh_process_read_bookmark_ui()
            return
        if current in values:
            self.process_read_cb.set(current)
        else:
            self.process_read_cb.current(0)
        self.load_process_read_selected()

    def refresh_asset_read_list(self):
        if not self._widget_is_alive(getattr(self, 'asset_read_cb', None)):
            return
        current = self.asset_read_cb.get().strip()
        filter_value = (
            self._classification_filter_value('asset_read_classification_filter')
            if hasattr(self, 'asset_read_classification_filter')
            else ''
        )
        options = []
        self._asset_read_option_meta = {}
        for item in self._filtered_visible_assets(filter_value):
            label = f"{item['id']}: {self.format_asset_list_label(item)}"
            options.append((item['id'], label))
            self._asset_read_option_meta[label] = item['id']
        values = [label for _aid, label in options]
        self.asset_read_cb['values'] = values
        if not values:
            self.asset_read_cb.set('')
            self.current_asset_read_id = None
            article = self._ensure_read_article_frame('asset')
            if article is not None:
                self._render_read_empty_state(article, self._empty_state_message('Knowledge Asset Read'))
            self._refresh_asset_read_bookmark_ui()
            return
        if current in values:
            self.asset_read_cb.set(current)
        else:
            self.asset_read_cb.current(0)
        self.load_asset_read_selected()

    def open_process_read_view(self, process_id):
        self.show_visualize('Process Read')
        if not self._widget_is_alive(getattr(self, 'process_read_cb', None)):
            return False
        for idx, value in enumerate(self.process_read_cb['values']):
            if value.startswith(f'{process_id}:'):
                self.process_read_cb.current(idx)
                self.load_process_read_selected()
                return True
        messagebox.showwarning(
            self.tr('visualize.dialog.open_title', default='Open'),
            self.tr('visualize.dialog.process_unavailable', default='Process #{id} is unavailable or outside your access scope.', id=process_id),
        )
        return False

    def open_asset_read_view(self, asset_id):
        self.show_visualize('Knowledge Asset Read')
        if not self._widget_is_alive(getattr(self, 'asset_read_cb', None)):
            return False
        for idx, value in enumerate(self.asset_read_cb['values']):
            if value.startswith(f'{asset_id}:'):
                self.asset_read_cb.current(idx)
                self.load_asset_read_selected()
                return True
        messagebox.showwarning(
            self.tr('visualize.dialog.open_title', default='Open'),
            self.tr('visualize.dialog.asset_unavailable', default='Asset #{id} is unavailable or outside your access scope.', id=asset_id),
        )
        return False

    def load_process_read_selected(self):
        sel = self.process_read_cb.get().strip() if hasattr(self, 'process_read_cb') else ''
        if not sel:
            self.current_process_read_id = None
            article = self._ensure_read_article_frame('process')
            if article is not None:
                self._render_read_empty_state(article, self._empty_state_message('Process Read'))
            self._refresh_process_read_bookmark_ui()
            return
        pid = self._process_read_option_meta.get(sel) if hasattr(self, '_process_read_option_meta') else None
        if not pid:
            try:
                pid = int(sel.split(':', 1)[0].strip())
            except (TypeError, ValueError, IndexError):
                pid = None
        if not pid:
            self.current_process_read_id = None
            article = self._ensure_read_article_frame('process')
            if article is not None:
                self._render_read_empty_state(article, self.tr('visualize.placeholder.unable_open_process', default='Unable to open this process. Refresh and try again.'))
            self._refresh_process_read_bookmark_ui()
            return
        process = get_process_by_id(pid)
        if not process:
            self.current_process_read_id = None
            article = self._ensure_read_article_frame('process')
            if article is not None:
                self._render_read_empty_state(article, self.tr('visualize.placeholder.process_unavailable_fmt', default='Process P{id} is no longer available.', id=pid))
            self._refresh_process_read_bookmark_ui()
            return
        actor_id, role = get_current_user(self)
        allowed, reason = can_view_process(process, actor_id, role)
        if not allowed:
            log_access_denied(actor_id, 'process', pid, reason, context='Visualize Process Read')
            self.current_process_read_id = None
            article = self._ensure_read_article_frame('process')
            if article is not None:
                self._render_read_empty_state(article, self.tr('visualize.placeholder.restricted_fmt', default='Restricted: {reason}', reason=reason))
            self._refresh_process_read_bookmark_ui()
            return
        self.current_process_read_id = pid
        self._refresh_process_read_bookmark_ui()
        self._render_process_read(process)

    def load_asset_read_selected(self):
        sel = self.asset_read_cb.get().strip() if hasattr(self, 'asset_read_cb') else ''
        if not sel:
            self.current_asset_read_id = None
            article = self._ensure_read_article_frame('asset')
            if article is not None:
                self._render_read_empty_state(article, self._empty_state_message('Knowledge Asset Read'))
            self._refresh_asset_read_bookmark_ui()
            return
        aid = self._asset_read_option_meta.get(sel) if hasattr(self, '_asset_read_option_meta') else None
        if not aid:
            try:
                aid = int(sel.split(':', 1)[0].strip())
            except (TypeError, ValueError, IndexError):
                aid = None
        if not aid:
            self.current_asset_read_id = None
            article = self._ensure_read_article_frame('asset')
            if article is not None:
                self._render_read_empty_state(article, self.tr('visualize.placeholder.unable_open_asset', default='Unable to open this knowledge asset. Refresh and try again.'))
            self._refresh_asset_read_bookmark_ui()
            return
        asset = get_knowledge_asset(aid)
        if not asset:
            self.current_asset_read_id = None
            article = self._ensure_read_article_frame('asset')
            if article is not None:
                self._render_read_empty_state(article, self.tr('visualize.placeholder.asset_unavailable_fmt', default='Knowledge asset A{id} is no longer available.', id=aid))
            self._refresh_asset_read_bookmark_ui()
            return
        actor_id, role = get_current_user(self)
        allowed, reason = can_view_asset(asset, actor_id, role)
        if not allowed:
            log_access_denied(actor_id, 'knowledge_asset', aid, reason, context='Visualize Asset Read')
            self.current_asset_read_id = None
            article = self._ensure_read_article_frame('asset')
            if article is not None:
                self._render_read_empty_state(article, self.tr('visualize.placeholder.restricted_fmt', default='Restricted: {reason}', reason=reason))
            self._refresh_asset_read_bookmark_ui()
            return
        self.current_asset_read_id = aid
        self._refresh_asset_read_bookmark_ui()
        self._render_asset_read(asset)

    def _render_process_read(self, process):
        article = self._ensure_read_article_frame('process')
        if article is None:
            return
        self._clear_read_body(article)
        process_name = (process.get('name') or '').strip() or f"Process #{process.get('id')}"
        self._render_read_title(article, f"{process_name} (P{process.get('id')})")
        description = (process.get('description') or '').strip()
        self._render_read_paragraph(article, self._join_sentences([
            self.tr('visualize.read.process_intro', default='This page provides a consultation view of {name}.', name=process_name),
            description if description else self.tr('visualize.read.process_summary_fallback', default='The process record currently contains a short summary rather than a long-form description.'),
            self._process_context_sentence(process),
        ]))

        self._render_process_visual_section(article, process.get('id'), self.tr('visualize.read.visual.intro_process', default='The existing process flow/rendered output is embedded below as a figure for reading support.'), viewer_attr='process_read_visual_viewer')

        self._render_read_section_header(article, self.tr('visualize.read.section.how_flows', default='How the process flows'))
        task_rows = self._accessible_tasks_for_process(process.get('id'))
        if task_rows:
            self._render_read_paragraph(article, self.tr('visualize.read.process_flow_intro', default='The sequence below summarizes the process in practical operating order.'))
            for idx, task in enumerate(task_rows, 1):
                actor = task.get('actor') or 'an assigned actor'
                category = task.get('category') or 'step'
                subtype = task.get('subtype') or 'activity'
                label = (task.get('label') or '').strip() or 'No additional step detail is recorded.'
                self._render_read_bullet(article, f"{idx}. {actor} performs a {category}/{subtype} activity: {label}")
        else:
            self._render_read_paragraph(article, self.tr('visualize.read.process_flow_empty', default='No detailed task sequence is available yet for this process.'))

        actor_id, role = get_current_user(self)
        linked_assets = []
        for item in get_knowledge_assets_catalog():
            if item.get('process_id') != process.get('id'):
                continue
            allowed, _reason = can_view_asset(item, actor_id, role)
            if allowed:
                linked_assets.append(item)
        self._render_read_section_header(article, self.tr('visualize.read.section.related_assets', default='Related knowledge assets'))
        if linked_assets:
            for item in linked_assets:
                self._render_read_bullet(article, f"A{item['id']} ({(item.get('asset_type') or 'ADR').upper()}): {(item.get('title') or 'Untitled').strip()} — status {item.get('status') or 'Draft'}.")
        else:
            self._render_read_paragraph(article, self.tr('visualize.read.related_assets_empty', default='No related knowledge assets are currently visible for your access scope.'))

        self._render_read_section_header(article, self.tr('visualize.read.section.governance_summary', default='Governance summary'))
        self._render_read_metadata_block(article, self._process_governance_summary(process))

    def _render_asset_read(self, asset):
        article = self._ensure_read_article_frame('asset')
        if article is None:
            return
        self._clear_read_body(article)
        asset_title = (asset.get('title') or '').strip() or f"Asset #{asset.get('id')}"
        self._render_read_title(article, f"{asset_title} (A{asset.get('id')})")
        asset_type = (asset.get('asset_type') or 'ADR').upper()
        self._render_read_paragraph(article, self._join_sentences([
            self.tr('visualize.read.asset_intro', default='This {asset_type} knowledge page captures governed knowledge for consultation and reuse.', asset_type=asset_type),
            self._asset_value_or_fallback(asset, ['decision', 'problem', 'context', 'root_cause'], fallback=self.tr('visualize.read.asset_intro_fallback', default='It is intended to support informed operational or architectural decisions.')),
            self.tr('visualize.read.asset_status_fmt', default='It is currently in {status} status and is read-only in this view.', status=asset.get('status') or 'Draft'),
        ]))

        self._render_read_section_header(article, self.tr('visualize.read.section.knowledge_content', default='Knowledge content'))
        sections = [
            (self.tr('visualize.read.asset_section.problem', default='Problem'), asset.get('problem') or ''),
            (self.tr('visualize.read.asset_section.symptoms', default='Symptoms'), asset.get('symptoms') or ''),
            (self.tr('visualize.read.asset_section.environment', default='Environment'), asset.get('environment') or ''),
            (self.tr('visualize.read.asset_section.root_cause', default='Root Cause'), asset.get('root_cause') or ''),
            (self.tr('visualize.read.asset_section.resolution_steps', default='Resolution Steps'), asset.get('resolution_steps') or ''),
            (self.tr('visualize.read.asset_section.workarounds', default='Workarounds'), asset.get('workarounds') or ''),
            (self.tr('visualize.read.asset_section.verification', default='Verification'), asset.get('verification') or ''),
            (self.tr('visualize.read.asset_section.context', default='Context'), asset.get('context') or ''),
            (self.tr('visualize.read.asset_section.decision', default='Decision'), asset.get('decision') or ''),
            (self.tr('visualize.read.asset_section.rationale', default='Rationale'), asset.get('rationale') or ''),
            (self.tr('visualize.read.asset_section.options_considered', default='Options Considered'), asset.get('options_considered') or ''),
            (self.tr('visualize.read.asset_section.consequences', default='Consequences'), asset.get('consequences') or ''),
            (self.tr('visualize.read.asset_section.references', default='References'), asset.get('references') or ''),
        ]
        populated = 0
        for title, content in sections:
            if content.strip():
                populated += 1
                self._render_read_subsection(article, title)
                self._render_read_paragraph(article, content.strip())
        if populated == 0:
            self._render_read_paragraph(article, self.tr('visualize.read.asset_no_sections', default='Detailed content sections have not been fully documented yet for this asset.'))

        pid = asset.get('process_id')
        self._render_read_section_header(article, self.tr('visualize.read.section.linked_process', default='Linked process context'))
        if pid:
            proc = get_process_by_id(pid)
            if proc:
                process_name = (proc.get('name') or '').strip() or f'Process {pid}'
                description = (proc.get('description') or '').strip() or self.tr('visualize.read.asset_linked_no_desc', default='The linked process has no extended description in the current record.')
                self._render_read_paragraph(article, self.tr('visualize.read.asset_linked_fmt', default='This asset is linked to {name}. {description}', name=process_name, description=description))
            else:
                self._render_read_paragraph(article, self.tr('visualize.read.asset_linked_ref_fmt', default='This asset references process P{id}.', id=pid))
            self._render_process_visual_section(article, pid, self.tr('visualize.read.visual.intro_asset', default='For operational context, the related process visual is embedded below from existing process flow/render output.'), viewer_attr='asset_read_visual_viewer')
        else:
            self._render_read_paragraph(article, self.tr('visualize.read.asset_no_link', default='No process link is currently set for this asset.'))

        self._render_read_section_header(article, self.tr('visualize.read.section.document_info', default='Document info'))
        self._render_read_kv_list(article, self._asset_governance_kv_items(asset))

    def _render_process_visual_section(self, parent, process_id, intro, viewer_attr=None):
        self._render_read_section_header(parent, self.tr('visualize.read.section.visual_support', default='Visual support'))
        self._render_read_paragraph(parent, intro)

        card = ttk.Frame(parent)
        card.grid(sticky='ew', padx=8, pady=(4, 10))
        card.columnconfigure(0, weight=1)
        card.rowconfigure(0, weight=1)

        viewer = ImageCanvasViewer(card, bg=self._canvas_bg(), show_toolbar=False, enable_mousewheel=False, show_scrollbars=False, fit_scale_cap=1.0)
        viewer.grid(row=0, column=0, sticky='ew', padx=8, pady=8)
        viewer.canvas.configure(width=860, height=420)
        if viewer_attr:
            setattr(self, viewer_attr, viewer)

        actions = ttk.Frame(card)
        actions.grid(row=1, column=0, sticky='w', padx=8, pady=(0, 8))
        ttk.Button(
            actions,
            text=self.tr('viz.v2.open_in_process_flow_btn', default='Open in Process Flow tab'),
            command=lambda pid=process_id: self._open_process_in_bpmn_tab(pid),
        ).grid(row=0, column=0, padx=(0, 6))
        ttk.Label(card, text=self.tr('visualize.read.visual.figure_caption', default='Figure: Existing process flow/render output used as visual support for consultation.'), justify='left').grid(row=2, column=0, sticky='w', padx=8, pady=(0, 8))

        tasks = self._accessible_tasks_for_process(process_id)
        if not tasks:
            viewer.show_message(self.tr('visualize.read.visual.no_visual', default='No visual is currently available for this process.'))
            return

        async_render(
            self,
            viewer.canvas,
            lambda: generate_bpmn(process_id, tasks),
            loading_text=self.tr('visualize.loading.bpmn_visual', default='Loading process flow visual…'),
            on_error=lambda _exc: viewer.show_message(self.tr('visualize.read.visual.unable_load', default='Unable to load visual. Continue with article text below.')),
            on_success=lambda img: self._finalize_read_visual(viewer, img),
        )

    def _export_process_read_png(self):
        viewer = getattr(self, 'process_read_visual_viewer', None)
        pid = getattr(self, 'current_process_read_id', None)
        if viewer is None or not widget_exists(viewer):
            messagebox.showinfo(
                self.tr('viz.v2.export.no_image_title', default='Export'),
                self.tr(
                    'viz.v2.export.no_consultation_visual',
                    default='Open a process first to export its visual diagram.',
                ),
            )
            return
        prefix = f'process_consultation_{pid}' if pid else 'process_consultation'
        self._export_diagram_png(viewer, prefix)

    def _export_asset_read_png(self):
        viewer = getattr(self, 'asset_read_visual_viewer', None)
        aid = getattr(self, 'current_asset_read_id', None)
        if viewer is None or not widget_exists(viewer):
            messagebox.showinfo(
                self.tr('viz.v2.export.no_image_title', default='Export'),
                self.tr(
                    'viz.v2.export.no_consultation_visual',
                    default='Open a process first to export its visual diagram.',
                ),
            )
            return
        prefix = f'asset_consultation_{aid}' if aid else 'asset_consultation'
        self._export_diagram_png(viewer, prefix)

    def _finalize_read_visual(self, viewer, image):
        if not self._widget_is_alive(viewer) or image is None:
            return
        viewer.set_image(image)
        viewer.fit_to_window()

    def _open_process_in_bpmn_tab(self, process_id):
        if not process_id:
            return
        if not hasattr(self, 'visualize_notebook'):
            return
        self.show_visualize('Process Flow')
        if not hasattr(self, 'bpmn_cb') or not self._widget_is_alive(self.bpmn_cb):
            return
        self.refresh_bpmn_list()
        values = list(getattr(self.bpmn_cb, 'cget', lambda _key: [])('values') or [])
        match = next((label for label in values if str(label).split(':', 1)[0] == str(process_id)), None)
        if match:
            self.bpmn_cb.set(match)
            self.load_bpmn_selected()

    def _render_read_title(self, parent, text):
        ttk.Label(parent, text=text, style='Title.TLabel').grid(sticky='w', padx=6, pady=(6, 10))

    def _render_read_section_header(self, parent, title):
        ttk.Label(parent, text=title, style='SubTitle.TLabel').grid(sticky='w', padx=6, pady=(10, 4))

    def _render_read_subsection(self, parent, title):
        ttk.Label(parent, text=title).grid(sticky='w', padx=10, pady=(6, 2))

    def _render_read_paragraph(self, parent, text):
        wrap = max(560, int(getattr(parent, '_read_wrap_width', 900)) - 48)
        ttk.Label(parent, text=text, wraplength=wrap, justify='left').grid(sticky='w', padx=10, pady=(0, 8))

    def _render_read_bullet(self, parent, text):
        wrap = max(520, int(getattr(parent, '_read_wrap_width', 900)) - 78)
        ttk.Label(parent, text=f'• {text}', wraplength=wrap, justify='left').grid(sticky='w', padx=20, pady=(0, 4))

    def _render_read_metadata_block(self, parent, text):
        block = ttk.Frame(parent)
        block.grid(sticky='ew', padx=8, pady=(2, 8))
        ttk.Label(block, text=text, wraplength=max(560, int(getattr(parent, '_read_wrap_width', 900)) - 48), justify='left').grid(sticky='w', padx=6, pady=6)

    def _render_read_kv_list(self, parent, items):
        """Render an iterable of (label, value) pairs as a vertical key-value
        list — one row per pair, label bolded and value next to it."""
        block = ttk.Frame(parent)
        block.grid(sticky='ew', padx=8, pady=(2, 8))
        wrap = max(420, int(getattr(parent, '_read_wrap_width', 900)) - 220)
        for idx, (key, value) in enumerate(items):
            ttk.Label(
                block,
                text=f'{key}:',
                font=('Segoe UI', 10, 'bold'),
                justify='left',
            ).grid(row=idx, column=0, sticky='nw', padx=(6, 12), pady=2)
            ttk.Label(
                block,
                text=str(value),
                wraplength=wrap,
                justify='left',
            ).grid(row=idx, column=1, sticky='w', pady=2)

    def _clear_read_body(self, frame):
        for child in frame.winfo_children():
            child.destroy()

    def _render_read_empty_state(self, frame, message):
        self._clear_read_body(frame)
        ttk.Label(frame, text=message, justify='left').grid(sticky='w', padx=8, pady=8)

    def _join_sentences(self, parts):
        cleaned = [str(part).strip() for part in parts if str(part or '').strip()]
        return ' '.join(cleaned)

    def _process_context_sentence(self, process):
        institution = (process.get('institution') or '').strip()
        department = (process.get('department') or '').strip()
        if institution and department:
            return self.tr('visualize.read.context.in_dept_inst', default='It is primarily situated in {department}, {institution}.', department=department, institution=institution)
        if institution:
            return self.tr('visualize.read.context.in_inst', default='It is associated with the institution {institution}.', institution=institution)
        if department:
            return self.tr('visualize.read.context.in_dept', default='It is associated with the department {department}.', department=department)
        return self.tr('visualize.read.context.none', default='Its institutional context is not explicitly filled in this record.')

    def _process_governance_summary(self, process):
        return self._join_sentences([
            f"Status: {process.get('status') or 'Draft'}.",
            f"Version: {process.get('version') or 'v1.0'}.",
            f"Owner: {self._resolve_actor_label(process.get('owner_actor_id'))}.",
            f"Validator: {self._resolve_actor_label(process.get('validator_actor_id'))}.",
            f"Effective date: {process.get('effective_date') or 'not set'}.",
            f"Next review date: {process.get('next_review_date') or 'not set'}.",
            f"Classification: {process.get('classification') or 'Internal'}.",
            f"Access group: {process.get('access_group_id') or 'None'}.",
        ])

    def _asset_value_or_fallback(self, asset, keys, fallback=''):
        for key in keys:
            value = (asset.get(key) or '').strip()
            if value:
                return value
        return fallback

    def _asset_governance_summary(self, asset):
        return self._join_sentences([
            f"Type: {(asset.get('asset_type') or 'ADR').upper()}.",
            f"Status: {asset.get('status') or 'Draft'}.",
            f"Version: {asset.get('version') or 'v1.0'}.",
            f"Owner: {self._resolve_actor_label(asset.get('owner_actor_id'))}.",
            f"Validator: {self._resolve_actor_label(asset.get('validator_actor_id'))}.",
            f"Effective date: {asset.get('effective_date') or 'not set'}.",
            f"Next review date: {asset.get('next_review_date') or 'not set'}.",
            f"Classification: {asset.get('classification') or 'Internal'}.",
            f"Access group: {self._resolve_access_group_label(asset.get('access_group_id'))}.",
        ])

    def _asset_governance_kv_items(self, asset):
        return [
            (self.tr('viz.v2.doc_info_type', default='Type'), (asset.get('asset_type') or 'ADR').upper()),
            (self.tr('viz.v2.doc_info_status', default='Status'), asset.get('status') or 'Draft'),
            (self.tr('viz.v2.doc_info_version', default='Version'), asset.get('version') or 'v1.0'),
            (self.tr('viz.v2.doc_info_owner', default='Owner'), self._resolve_actor_label(asset.get('owner_actor_id'))),
            (self.tr('viz.v2.doc_info_validator', default='Validator'), self._resolve_actor_label(asset.get('validator_actor_id'))),
            (self.tr('viz.v2.doc_info_effective_date', default='Effective date'), asset.get('effective_date') or 'not set'),
            (self.tr('viz.v2.doc_info_next_review', default='Next review date'), asset.get('next_review_date') or 'not set'),
            (self.tr('viz.v2.doc_info_classification', default='Classification'), asset.get('classification') or 'Internal'),
            (self.tr('viz.v2.doc_info_access_group', default='Access group'), self._resolve_access_group_label(asset.get('access_group_id'))),
        ]
