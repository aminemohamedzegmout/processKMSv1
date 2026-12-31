from data.clock import utc_now
import importlib
import importlib.util
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import date, datetime

import ttkbootstrap as tb

from database import get_all_employees, get_all_processes
from governance import get_current_user
from policy.strategy_policy import (
    can_activate,
    can_archive,
    can_edit_strategy,
    can_manage_children,
    can_request_changes,
    can_submit_for_review,
)
from services.evidence_service import export_strategy_evidence_file
from services.strategy_service import (
    add_strategy_domain,
    add_strategy_kpi_target,
    add_strategy_objective,
    add_strategy_review_log,
    add_strategy_roadmap_item,
    build_strategy_progress_snapshot,
    create_strategy,
    delete_strategy_domain,
    delete_strategy_kpi_target,
    delete_strategy_objective,
    delete_strategy_roadmap_item,
    get_active_strategy,
    get_strategy,
    list_strategies,
    list_strategy_candidates,
    list_strategy_domains,
    list_strategy_kpi_targets,
    list_strategy_objectives,
    list_strategy_review_log,
    list_strategy_roadmap_items,
    transition_strategy_status,
    update_strategy,
    update_strategy_domain,
    update_strategy_kpi_target,
    update_strategy_objective,
    update_strategy_roadmap_item,
    set_strategy_candidate_disposition,
)
from ui_components.scrollable_frame import ScrollableFrame
from ui_components.design_system import (
    BUTTON_PAD_X,
    CARD_PAD,
    PAGE_PAD_X,
    PAGE_PAD_Y,
    SECTION_GAP,
    SMALL_FONT,
    TITLE_FONT,
    create_action_bar,
    create_card,
    create_empty_state,
    create_help_button,
    create_metric_card,
    create_page_header,
)
from ui_shared.tokens import SPACING


class StrategyPageMixin:
    def _st(self, key, default=None, **kwargs):
        return self.tr(f'strategy.{key}', default=default, **kwargs)

    def _build_strategy_page(self, frm):
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        page_header = create_page_header(
            header_row,
            'strategy.intro.title',
            'strategy.intro.subtitle',
            tr_func=self.tr,
        )
        page_header.grid(row=0, column=0, sticky='ew')

        page_help_btn = create_help_button(
            header_row,
            on_click=self._show_strategy_help_popup,
        )
        page_help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 12), pady=8)

        self.strategy_notebook = ttk.Notebook(frm, padding=0)
        self.strategy_notebook.grid(row=1, column=0, sticky='nsew', padx=PAGE_PAD_X, pady=(0, 4))

        tabs = [
            ('Overview', self._st('tab.overview', default='Overview')),
            ('Strategy Editor', self._st('tab.editor', default='Strategy Editor')),
            ('Objectives', self._st('tab.objectives', default='Objectives')),
            ('Priority Domains', self._st('tab.domains', default='Priority Domains')),
            ('Roadmap', self._st('tab.roadmap', default='Roadmap')),
            ('KPI Targets', self._st('tab.kpi', default='KPI Targets')),
            ('Review / Decisions', self._st('tab.review', default='Review / Decisions')),
            ('Feedback Candidates', self._st('tab.candidates', default='Feedback Candidates')),
        ]
        self.strategy_tabs = {}
        for tab_key, tab_label in tabs:
            scroll = ScrollableFrame(self.strategy_notebook)
            self.strategy_notebook.add(scroll, text=tab_label)
            self.strategy_tabs[tab_key] = scroll

        self._build_strategy_overview_tab(self.strategy_tabs['Overview'].content)
        self._build_strategy_editor_tab(self.strategy_tabs['Strategy Editor'].content)
        self._build_strategy_child_tab(self.strategy_tabs['Objectives'].content, 'objective')
        self._build_strategy_child_tab(self.strategy_tabs['Priority Domains'].content, 'domain')
        self._build_strategy_child_tab(self.strategy_tabs['Roadmap'].content, 'roadmap')
        self._build_strategy_child_tab(self.strategy_tabs['KPI Targets'].content, 'kpi')
        self._build_strategy_review_tab(self.strategy_tabs['Review / Decisions'].content)
        self._build_strategy_candidates_tab(self.strategy_tabs['Feedback Candidates'].content)
        self.refresh_strategy_page()

    _STRATEGY_STATUS_SORT_ORDER = {
        'Active': 0,
        'Draft': 1,
        'Submitted': 2,
        'Under Review': 2,
        'Archived': 3,
    }

    def refresh_strategy_page(self):
        # Refresh actor cache so newly added employees show up in selectors.
        self._strategy_actor_pairs_cache = None
        raw_rows = list_strategies(limit=100)
        # Sort by status first (Active → Draft → Submitted → Archived), then by
        # effective_date descending within each status. Python sort is stable,
        # so a two-pass sort keeps the date order inside each status bucket.
        ordered = sorted(raw_rows, key=lambda r: r.get('effective_date') or '', reverse=True)
        ordered = sorted(
            ordered,
            key=lambda r: self._STRATEGY_STATUS_SORT_ORDER.get(r.get('status') or '', 99),
        )
        self.strategy_rows = ordered
        self.active_strategy = get_active_strategy()

        if getattr(self, 'strategy_listbox', None):
            values = [
                f"#{r['id']} {r['title']} [{self._translate_strategy_status(r['status'])}]"
                for r in self.strategy_rows
            ]
            self.strategy_listbox['values'] = values

        # Show "Editing: <title>" when only one strategy exists; otherwise show combobox.
        if hasattr(self, 'strategy_picker_label') and hasattr(self, 'strategy_editing_label'):
            if len(self.strategy_rows) <= 1:
                row = self.strategy_rows[0] if self.strategy_rows else None
                if row:
                    self.strategy_editing_label.configure(
                        text=f"{self.tr('strategy.v2.overview.editing_label', default='Editing:')} {row.get('title') or ''}"
                    )
                else:
                    self.strategy_editing_label.configure(text='')
                self.strategy_picker_label.grid_remove()
                self.strategy_listbox.grid_remove()
                self.strategy_editing_label.grid()
            else:
                self.strategy_editing_label.grid_remove()
                self.strategy_picker_label.grid()
                self.strategy_listbox.grid()

        if not self.strategy_rows:
            self.current_strategy_id = None
        else:
            ids = [r['id'] for r in self.strategy_rows]
            if not getattr(self, 'current_strategy_id', None) or self.current_strategy_id not in ids:
                self.current_strategy_id = (self.active_strategy or self.strategy_rows[0])['id']

        # Default-select the row matching current_strategy_id in the combobox.
        if hasattr(self, 'strategy_listbox') and self.strategy_rows:
            try:
                idx = next(i for i, r in enumerate(self.strategy_rows) if r['id'] == self.current_strategy_id)
                self.strategy_listbox.current(idx)
            except StopIteration:
                pass

        self._render_strategy_selection()

    _STRATEGY_STATUS_BOOTSTYLE = {
        'Draft': 'info',
        'Submitted': 'warning',
        'Under Review': 'warning',
        'Active': 'success',
        'Archived': 'secondary',
    }

    _STRATEGY_STATUS_KEYS = {
        'Draft': 'strategy.v2.status.draft',
        'Submitted': 'strategy.v2.status.submitted',
        'Under Review': 'strategy.v2.status.submitted',
        'Active': 'strategy.v2.status.active',
        'Archived': 'strategy.v2.status.archived',
    }

    def _translate_strategy_status(self, status_code):
        if not status_code:
            return ''
        key = self._STRATEGY_STATUS_KEYS.get(status_code)
        if key:
            return self.tr(key, default=status_code)
        return status_code

    _CHILD_STATUS_KEYS = {
        'Planned': 'strategy.v2.status.planned',
        'In Progress': 'strategy.v2.status.in_progress',
        'Completed': 'strategy.v2.status.completed',
        'Blocked': 'strategy.v2.status.blocked',
        'Cancelled': 'strategy.v2.status.cancelled',
        'Delayed': 'strategy.v2.status.delayed',
        'Deferred': 'strategy.v2.status.deferred',
        'Not Started': 'strategy.v2.status.planned',
        'Active': 'strategy.v2.status.active',
        'Draft': 'strategy.v2.status.draft',
    }

    _CHILD_PRIORITY_KEYS = {
        'High': 'strategy.v2.priority.high',
        'Medium': 'strategy.v2.priority.medium',
        'Low': 'strategy.v2.priority.low',
    }

    _CHILD_CADENCE_KEYS = {
        'Monthly': 'strategy.v2.cadence.monthly',
        'Quarterly': 'strategy.v2.cadence.quarterly',
        'Weekly': 'strategy.v2.cadence.weekly',
        'Annual': 'strategy.v2.cadence.annual',
    }

    def _translate_child_cell(self, kind, column_key, raw):
        if raw in (None, ''):
            return ''
        if column_key == 'status':
            key = self._CHILD_STATUS_KEYS.get(raw)
            if key:
                return self.tr(key, default=raw)
            return raw
        if column_key == 'priority':
            key = self._CHILD_PRIORITY_KEYS.get(raw)
            if key:
                return self.tr(key, default=raw)
            return raw
        if column_key == 'cadence':
            key = self._CHILD_CADENCE_KEYS.get(raw)
            if key:
                return self.tr(key, default=raw)
            return raw
        return raw

    def _create_strategy_status_badge(self, parent, status_code):
        bootstyle = self._STRATEGY_STATUS_BOOTSTYLE.get(status_code or '', 'secondary')
        text = self._translate_strategy_status(status_code) or '—'
        badge = tb.Label(
            parent,
            text=text,
            bootstyle=f'inverse-{bootstyle}',
            font=SMALL_FONT,
            anchor='center',
        )
        badge.configure(padding=(8, 2))
        return badge

    def _strategy_actor_pairs(self):
        if getattr(self, '_strategy_actor_pairs_cache', None) is None:
            try:
                rows = get_all_employees()
            except Exception:
                rows = []
            self._strategy_actor_pairs_cache = [(eid, name) for eid, name, *_ in rows]
        return self._strategy_actor_pairs_cache

    def _resolve_actor_name(self, actor_id, *, fallback_unknown=True):
        if actor_id in (None, ''):
            return ''
        try:
            target = int(actor_id)
        except (TypeError, ValueError):
            return self.tr('strategy.v2.actor.unknown', default='(unknown)') if fallback_unknown else str(actor_id)
        for eid, name in self._strategy_actor_pairs():
            if eid == target:
                return name
        return self.tr('strategy.v2.actor.unknown', default='(unknown)') if fallback_unknown else str(actor_id)

    def _format_review_datetime(self, value):
        if not value:
            return ''
        text = str(value)
        try:
            if 'T' in text:
                return datetime.fromisoformat(text).strftime('%Y-%m-%d %H:%M')
            if ' ' in text and len(text) >= 16:
                return text[:16]
        except Exception:
            pass
        return text

    def _create_strategy_date_input(self, parent, var, width=18):
        if getattr(self, '_strategy_dateentry_supported', None) is False:
            return ttk.Entry(parent, textvariable=var, width=width)
        if importlib.util.find_spec('tkcalendar') is None:
            self._strategy_dateentry_supported = False
            return ttk.Entry(parent, textvariable=var, width=width)
        try:
            tkcalendar_mod = importlib.import_module('tkcalendar')
        except Exception:
            self._strategy_dateentry_supported = False
            return ttk.Entry(parent, textvariable=var, width=width)
        date_entry_cls = getattr(tkcalendar_mod, 'DateEntry', None)
        if date_entry_cls is None:
            self._strategy_dateentry_supported = False
            return ttk.Entry(parent, textvariable=var, width=width)
        try:
            widget = date_entry_cls(parent, textvariable=var, date_pattern='yyyy-mm-dd', width=width)
            self._strategy_dateentry_supported = True
            return widget
        except Exception:
            self._strategy_dateentry_supported = False
            return ttk.Entry(parent, textvariable=var, width=width)

    def _build_strategy_overview_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)

        # Row 0: large strategy title + status badge + help button.
        # The redundant "KM Strategy Overview" sub-heading was removed; the ? button
        # is hosted here to align with the strategy title.
        title_row = ttk.Frame(parent)
        title_row.grid(row=0, column=0, sticky='ew', pady=(0, 0))
        title_row.grid_columnconfigure(2, weight=1)
        self.strategy_overview_title_var = tk.StringVar(value='')
        self.strategy_overview_title_label = ttk.Label(
            title_row,
            textvariable=self.strategy_overview_title_var,
            font=TITLE_FONT,
            anchor='w',
        )
        self.strategy_overview_title_label.grid(row=0, column=0, sticky='w')
        self.strategy_overview_status_holder = ttk.Frame(title_row)
        self.strategy_overview_status_holder.grid(row=0, column=1, sticky='w', padx=(16, 0))
        self.strategy_overview_help_btn = create_help_button(
            title_row,
            on_click=lambda: self._show_strategy_tab_help_popup('overview'),
        )
        self.strategy_overview_help_btn.grid(row=0, column=3, sticky='e', padx=(12, 0))

        # Row 1: 3 metric cards laid out via grid so each column gets equal width
        # with a generous minimum so primary values like "0 / 4 completed" or
        # "2026-07-15" are never clipped at the right edge.
        cards_row = ttk.Frame(parent)
        cards_row.grid(row=1, column=0, sticky='ew', pady=(SECTION_GAP, 0))
        for col in range(3):
            cards_row.grid_columnconfigure(col, weight=1, minsize=260)
        cards_row.grid_rowconfigure(0, minsize=140)
        self.strategy_overview_cards_row = cards_row

        # Row 2: key/value list
        kv_frame = ttk.Frame(parent)
        kv_frame.grid(row=2, column=0, sticky='ew', pady=(SECTION_GAP, 0))
        kv_frame.grid_columnconfigure(1, weight=1)
        self.strategy_overview_kv_frame = kv_frame
        self.strategy_overview_owner_var = tk.StringVar(value='—')
        self.strategy_overview_reviewer_var = tk.StringVar(value='—')
        self.strategy_overview_effective_var = tk.StringVar(value='—')
        self.strategy_overview_review_freq_var = tk.StringVar(value='—')
        kv_specs = (
            ('strategy.v2.field.owner', 'Owner', self.strategy_overview_owner_var),
            ('strategy.v2.field.reviewer', 'Reviewer', self.strategy_overview_reviewer_var),
            ('strategy.v2.field.effective_date', 'Effective Date', self.strategy_overview_effective_var),
            ('strategy.v2.field.review_frequency', 'Review Frequency', self.strategy_overview_review_freq_var),
        )
        self.strategy_overview_kv_label_widgets = []
        for idx, (key, default, var) in enumerate(kv_specs):
            label_widget = ttk.Label(kv_frame, text=f"{self.tr(key, default=default)}:", anchor='w')
            label_widget.grid(row=idx, column=0, sticky='w', pady=2, padx=(0, 12))
            self.strategy_overview_kv_label_widgets.append((key, default, label_widget))
            ttk.Label(kv_frame, textvariable=var, anchor='w').grid(row=idx, column=1, sticky='ew', pady=2)

        # Row 3: bottom action bar (Edit Strategy on the right).
        action_row = ttk.Frame(parent)
        action_row.grid(row=3, column=0, sticky='ew', pady=(SECTION_GAP, 0))
        action_row.grid_columnconfigure(0, weight=1)
        self.strategy_overview_edit_btn = ttk.Button(
            action_row,
            text=self.tr('strategy.v2.btn.edit_strategy', default='Edit Strategy'),
            command=self._strategy_open_editor_for_active,
        )
        self.strategy_overview_edit_btn.grid(row=0, column=1, sticky='e')
        self.strategy_overview_action_row = action_row

        # Hidden empty state shown when no active strategy
        self.strategy_overview_empty_state = create_empty_state(
            parent,
            icon='🎯',
            message_key='strategy.empty.overview',
            tr_func=self.tr,
        )
        self.strategy_overview_empty_state.grid(row=4, column=0, sticky='nsew', pady=(SECTION_GAP, 0))
        self.strategy_overview_empty_state.grid_remove()

        # Card widget references rebuilt every render
        self.strategy_overview_card_widgets = []
        self.strategy_overview_status_badge = None

    def _build_strategy_editor_tab(self, parent):
        parent.grid_columnconfigure(1, weight=1)
        self._build_strategy_tab_heading(
            parent,
            row=0,
            title_key='tab.editor',
            title_default='Strategy Editor',
            help_slug='editor',
            columnspan=2,
        )
        # Strategy picker / "Editing:" label row.
        self.strategy_picker_row = ttk.Frame(parent)
        self.strategy_picker_row.grid(row=1, column=0, columnspan=2, sticky='ew', pady=(2, 4))
        self.strategy_picker_row.grid_columnconfigure(1, weight=1)
        self.strategy_picker_label = ttk.Label(
            self.strategy_picker_row,
            text=self._st('editor.strategy', default='Strategy'),
        )
        self.strategy_picker_label.grid(row=0, column=0, sticky='w')
        self.strategy_listbox = ttk.Combobox(self.strategy_picker_row, state='readonly')
        self.strategy_listbox.grid(row=0, column=1, sticky='ew', padx=(6, 0))
        self.strategy_listbox.bind('<<ComboboxSelected>>', self._on_strategy_pick)
        self.strategy_editing_label = ttk.Label(
            self.strategy_picker_row,
            text='',
            anchor='w',
        )
        self.strategy_editing_label.grid(row=0, column=0, columnspan=2, sticky='w')
        self.strategy_editing_label.grid_remove()

        # Field definitions: (label_key, label_default, db_key, widget_kind)
        # widget_kind: 'entry' | 'actor' | 'date'
        fields = [
            (None, self._st('field.title', default='Title'), 'title', 'entry'),
            (None, self._st('field.summary', default='Summary'), 'summary', 'entry'),
            (None, self._st('field.context_problem', default='Context/Problem'), 'context_problem_statement', 'entry'),
            (None, self._st('field.scope', default='Scope'), 'scope_description', 'entry'),
            (None, self._st('field.version', default='Version'), 'version', 'entry'),
            ('strategy.v2.field.owner', 'Owner', 'owner_actor_id', 'actor'),
            ('strategy.v2.field.reviewer', 'Reviewer', 'reviewer_actor_id', 'actor'),
            ('strategy.v2.field.effective_date', 'Effective Date', 'effective_date', 'date'),
            (None, self._st('field.review_frequency', default='Review Frequency'), 'review_frequency', 'entry'),
            ('strategy.v2.field.next_review_date', 'Next Review Date', 'next_review_date', 'date'),
            (None, self._st('field.notes', default='Notes'), 'notes', 'entry'),
        ]
        self.strategy_vars = {}
        self.strategy_field_widgets = {}
        actor_choices = [''] + [name for _, name in self._strategy_actor_pairs()]
        for idx, (label_key, label_default, key, kind) in enumerate(fields, start=2):
            if label_key:
                label_text = self.tr(label_key, default=label_default)
            else:
                label_text = label_default
            ttk.Label(parent, text=label_text).grid(row=idx, column=0, sticky='nw', pady=3)
            var = tk.StringVar(value='')
            self.strategy_vars[key] = var
            if kind == 'actor':
                widget = ttk.Combobox(parent, textvariable=var, values=actor_choices, state='readonly')
            elif kind == 'date':
                widget = self._create_strategy_date_input(parent, var)
            else:
                widget = ttk.Entry(parent, textvariable=var)
            widget.grid(row=idx, column=1, sticky='ew', pady=3)
            self.strategy_field_widgets[key] = widget

        actions = ttk.Frame(parent)
        actions.grid(row=len(fields) + 3, column=0, columnspan=2, sticky='ew', pady=(12, 0))
        actions.grid_columnconfigure(0, weight=0)
        actions.grid_columnconfigure(1, weight=1)
        actions.grid_columnconfigure(2, weight=0)

        primary_group = ttk.Frame(actions)
        primary_group.grid(row=0, column=0, sticky='w')
        ttk.Button(primary_group, text=self._st('action.new_draft', default='New Draft'), command=self._strategy_new).pack(side='left', padx=(0, BUTTON_PAD_X))
        ttk.Button(primary_group, text=self._st('action.save', default='Save'), command=self._strategy_save).pack(side='left', padx=BUTTON_PAD_X)
        ttk.Button(primary_group, text=self._st('action.submit', default='Submit'), command=self._strategy_submit).pack(side='left', padx=BUTTON_PAD_X)

        state_group = ttk.Frame(actions)
        state_group.grid(row=0, column=1)
        ttk.Button(state_group, text=self._st('action.request_changes', default='Request Changes'), command=self._strategy_request_changes).pack(side='left', padx=BUTTON_PAD_X)
        ttk.Button(state_group, text=self._st('action.activate', default='Activate'), command=self._strategy_activate).pack(side='left', padx=BUTTON_PAD_X)
        ttk.Button(state_group, text=self._st('action.archive', default='Archive'), command=self._strategy_archive).pack(side='left', padx=BUTTON_PAD_X)

        export_group = ttk.Frame(actions)
        export_group.grid(row=0, column=2, sticky='e')
        ttk.Button(export_group, text=self._st('action.export_evidence', default='Export Evidence'), command=self._strategy_export).pack(side='right', padx=(BUTTON_PAD_X, 0))

    _CHILD_EMPTY_STATE_META = {
        'objective': ('🎯', 'strategy.v2.empty.objectives.title', 'strategy.v2.empty.objectives.body'),
        'domain': ('🗂️', 'strategy.v2.empty.domains.title', 'strategy.v2.empty.domains.body'),
        'roadmap': ('🗺️', 'strategy.v2.empty.roadmap.title', 'strategy.v2.empty.roadmap.body'),
        'kpi': ('📊', 'strategy.v2.empty.kpis.title', 'strategy.v2.empty.kpis.body'),
    }

    _CHILD_HEADING_META = {
        'objective': ('tab.objectives', 'Objectives', 'objectives'),
        'domain': ('tab.domains', 'Priority Domains', 'domains'),
        'roadmap': ('tab.roadmap', 'Roadmap', 'roadmap'),
        'kpi': ('tab.kpi', 'Performance Indicator Targets', 'kpis'),
    }

    def _build_strategy_child_tab(self, parent, kind):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        title_key, title_default, help_slug = self._CHILD_HEADING_META[kind]
        self._build_strategy_tab_heading(
            parent,
            row=0,
            title_key=title_key,
            title_default=title_default,
            help_slug=help_slug,
        )
        column_specs = {
            'objective': (
                ('objective_title', self._st('child.objective.col.title', default='Objective')),
                ('target_metric_name', self._st('child.objective.col.metric', default='Target metric')),
                ('target_value', self._st('child.objective.col.target_value', default='Target value')),
                ('status', self._st('child.objective.col.status', default='Status')),
            ),
            'domain': (
                ('domain_or_process_name', self._st('child.domain.col.name', default='Domain / process')),
                ('priority', self._st('child.domain.col.priority', default='Priority')),
                ('owner_actor_id', self._st('child.domain.col.owner', default='Owner')),
                ('status', self._st('child.domain.col.status', default='Status')),
            ),
            'roadmap': (
                ('phase', self._st('child.roadmap.col.phase', default='Phase')),
                ('title', self._st('child.roadmap.col.title', default='Milestone')),
                ('planned_end', self._st('child.roadmap.col.planned_end', default='Planned end')),
                ('status', self._st('child.roadmap.col.status', default='Status')),
            ),
            'kpi': (
                ('metric_name', self._st('child.kpi.col.metric', default='Metric')),
                ('target_value', self._st('child.kpi.col.target_value', default='Target value')),
                ('cadence', self._st('child.kpi.col.cadence', default='Cadence')),
                ('owner_actor_id', self._st('child.kpi.col.owner', default='Owner')),
            ),
        }[kind]

        tree_wrap = ttk.Frame(parent)
        tree_wrap.grid(row=1, column=0, sticky='nsew')
        tree_wrap.grid_columnconfigure(0, weight=1)
        tree_wrap.grid_rowconfigure(0, weight=1)

        column_ids = [cid for cid, _ in column_specs]
        tree = ttk.Treeview(tree_wrap, columns=column_ids, show='headings', height=12)
        for col_id, heading in column_specs:
            tree.heading(col_id, text=heading)
            tree.column(col_id, width=180)
        tree.grid(row=0, column=0, sticky='nsew')

        icon, title_key, body_key = self._CHILD_EMPTY_STATE_META[kind]
        empty_state = create_empty_state(
            tree_wrap,
            icon=icon,
            title_key=title_key,
            body_key=body_key,
            tr_func=self.tr,
            anchor='top',
        )
        empty_state.grid(row=0, column=0, sticky='nsew')
        empty_state.grid_remove()

        btns = ttk.Frame(parent)
        btns.grid(row=2, column=0, sticky='ew', pady=(8, 0))
        ttk.Button(btns, text=self._st('action.add', default='Add'), command=lambda k=kind: self._strategy_add_child(k)).pack(side='left', padx=4)
        edit_btn = ttk.Button(
            btns,
            text=self.tr('strategy.v2.btn.edit_selected', default='Edit Selected'),
            command=lambda k=kind: self._strategy_edit_child(k),
            state='disabled',
        )
        edit_btn.pack(side='left', padx=4)
        ttk.Button(btns, text=self._st('action.delete_selected', default='Delete selected'), command=lambda k=kind: self._strategy_delete_child(k)).pack(side='left', padx=4)
        hint_label = ttk.Label(
            btns,
            text=self.tr('strategy.v2.hint.select_to_edit', default='Select a row to edit.'),
            style='Muted.TLabel',
        )
        hint_label.pack(side='left', padx=(12, 4))
        setattr(self, f'strategy_tree_{kind}', tree)
        setattr(self, f'strategy_tree_{kind}_empty', empty_state)
        setattr(self, f'strategy_tree_{kind}_edit_btn', edit_btn)
        tree.bind('<<TreeviewSelect>>', lambda _e, k=kind: self._update_child_action_states(k), add='+')

    def _build_strategy_review_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        self._build_strategy_tab_heading(
            parent,
            row=0,
            title_key='tab.review',
            title_default='Review / Decisions',
            help_slug='review',
        )
        review_columns = (
            ('date', 160, self._st('review.col.date', default='Date')),
            ('actor', 80, self._st('review.col.actor', default='Actor')),
            ('action', 180, self._st('review.col.action', default='Action')),
            ('status', 120, self._st('review.col.status', default='Status')),
            ('comments', 420, self._st('review.col.comments', default='Comments')),
        )

        review_wrap = ttk.Frame(parent)
        review_wrap.grid(row=1, column=0, sticky='nsew')
        review_wrap.grid_columnconfigure(0, weight=1)
        review_wrap.grid_rowconfigure(0, weight=1)

        self.strategy_review_tree = ttk.Treeview(review_wrap, columns=[c[0] for c in review_columns], show='headings', height=14)
        for col_id, width, heading in review_columns:
            self.strategy_review_tree.heading(col_id, text=heading)
            self.strategy_review_tree.column(col_id, width=width)
        self.strategy_review_tree.grid(row=0, column=0, sticky='nsew')

        self.strategy_review_empty_state = create_empty_state(
            review_wrap,
            icon='📋',
            title_key='strategy.v2.empty.review.title',
            body_key='strategy.v2.empty.review.body',
            tr_func=self.tr,
            anchor='top',
        )
        self.strategy_review_empty_state.grid(row=0, column=0, sticky='nsew')
        self.strategy_review_empty_state.grid_remove()

    def _build_strategy_candidates_tab(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(1, weight=1)
        self._build_strategy_tab_heading(
            parent,
            row=0,
            title_key='tab.candidates',
            title_default='Feedback Candidates',
            help_slug='feedback',
        )
        candidate_columns = (
            ('title', 260, self._st('candidate.col.title', default='Title')),
            ('disposition', 180, self._st('candidate.col.disposition', default='Disposition')),
            ('linked_strategy', 130, self._st('candidate.col.linked_strategy', default='Linked strategy')),
            ('feedback_category', 120, self._st('candidate.col.feedback_category', default='Feedback category')),
            ('promotion_status', 120, self._st('candidate.col.promotion_status', default='Promotion status')),
            ('reviewed', 110, self._st('candidate.col.reviewed', default='Reviewed')),
            ('age_days', 80, self._st('candidate.col.age_days', default='Age (days)')),
            ('updated', 140, self._st('candidate.col.updated', default='Updated')),
        )

        candidate_wrap = ttk.Frame(parent)
        candidate_wrap.grid(row=1, column=0, sticky='nsew')
        candidate_wrap.grid_columnconfigure(0, weight=1)
        candidate_wrap.grid_rowconfigure(0, weight=1)

        self.strategy_candidate_tree = ttk.Treeview(candidate_wrap, columns=[c[0] for c in candidate_columns], show='headings', height=12)
        for col_id, width, heading in candidate_columns:
            self.strategy_candidate_tree.heading(col_id, text=heading)
            self.strategy_candidate_tree.column(col_id, width=width)
        self.strategy_candidate_tree.grid(row=0, column=0, sticky='nsew')

        self.strategy_candidate_empty_state = create_empty_state(
            candidate_wrap,
            icon='💡',
            message_key='strategy.empty.candidates',
            tr_func=self.tr,
            anchor='top',
        )
        self.strategy_candidate_empty_state.grid(row=0, column=0, sticky='nsew')
        self.strategy_candidate_empty_state.grid_remove()

        # Details card: hidden until a candidate is selected.
        self.strategy_candidate_details_card = create_card(parent)
        self.strategy_candidate_details_card.grid(row=2, column=0, sticky='ew', pady=(6, 0))
        self.strategy_candidate_details_card.grid_remove()
        self.strategy_candidate_details_card.columnconfigure(0, weight=1)
        self.strategy_candidate_details_title_var = tk.StringVar(value='')
        ttk.Label(
            self.strategy_candidate_details_card,
            textvariable=self.strategy_candidate_details_title_var,
            font=SMALL_FONT,
        ).grid(row=0, column=0, sticky='w')
        self.strategy_candidate_details_var = tk.StringVar(value='')
        ttk.Label(
            self.strategy_candidate_details_card,
            textvariable=self.strategy_candidate_details_var,
            style='Muted.TLabel',
            wraplength=900,
            justify='left',
        ).grid(row=1, column=0, sticky='ew', pady=(2, 0))

        self.strategy_candidate_tree.bind('<<TreeviewSelect>>', lambda _e: self._render_candidate_details(), add='+')
        actions = ttk.Frame(parent)
        actions.grid(row=3, column=0, sticky='ew', pady=(8, 0))
        self.strategy_candidate_action_btns = []
        for text_key, text_default, disposition in (
            ('candidate.action.mark_incorporated', 'Mark Incorporated', 'Incorporated'),
            ('candidate.action.keep_pending', 'Keep Pending', 'Pending Strategy Review'),
            ('candidate.action.reject', 'Reject Candidate', 'Rejected'),
            ('candidate.action.superseded', 'Mark Superseded/Obsolete', 'Superseded/Obsolete'),
        ):
            btn = ttk.Button(
                actions,
                text=self._st(text_key, default=text_default),
                command=lambda d=disposition: self._set_candidate_disposition(d),
                state='disabled',
            )
            btn.pack(side='left', padx=4)
            self.strategy_candidate_action_btns.append(btn)
        self.strategy_candidate_hint_label = ttk.Label(
            actions,
            text=self.tr('strategy.v2.hint.select_candidate', default='Select a candidate to act.'),
            style='Muted.TLabel',
        )
        self.strategy_candidate_hint_label.pack(side='left', padx=(12, 4))

    def _on_strategy_pick(self, _event=None):
        idx = self.strategy_listbox.current()
        if idx < 0 or idx >= len(self.strategy_rows):
            return
        self.current_strategy_id = self.strategy_rows[idx]['id']
        self._render_strategy_selection()

    def _get_current_strategy(self):
        if not getattr(self, 'current_strategy_id', None):
            return None
        return get_strategy(self.current_strategy_id)

    def _render_strategy_selection(self):
        strategy = self._get_current_strategy()
        if not strategy:
            self._toggle_overview_empty_state(True)
            self._show_all_child_empty_states()
            return
        # Populate the editor field StringVars. owner/reviewer get the actor name
        # so the Combobox displays the resolved label; saving translates back to id.
        for key, var in self.strategy_vars.items():
            value = strategy.get(key)
            if key in ('owner_actor_id', 'reviewer_actor_id'):
                var.set(self._resolve_actor_name(value, fallback_unknown=False))
            else:
                var.set('' if value is None else str(value))

        self._render_strategy_overview()
        self._refresh_child_trees(strategy['id'])

    def _render_strategy_overview(self):
        active = self.active_strategy
        if not active:
            self._toggle_overview_empty_state(True)
            return
        self._toggle_overview_empty_state(False)

        # Title + status badge
        if hasattr(self, 'strategy_overview_title_var'):
            self.strategy_overview_title_var.set(active.get('title') or '')
        if hasattr(self, 'strategy_overview_status_holder'):
            for child in self.strategy_overview_status_holder.winfo_children():
                child.destroy()
            badge = self._create_strategy_status_badge(self.strategy_overview_status_holder, active.get('status'))
            badge.pack(side='right')
            self.strategy_overview_status_badge = badge

        # Metric cards
        if hasattr(self, 'strategy_overview_cards_row'):
            for child in self.strategy_overview_cards_row.winfo_children():
                child.destroy()
            progress = build_strategy_progress_snapshot(active['id'])
            done = progress.get('objectives_completed') or 0
            total = progress.get('objectives_total') or 0
            in_progress = progress.get('objectives_in_progress') or 0
            overdue = progress.get('objectives_overdue') or 0
            kpi_count = progress.get('kpi_targets_defined') or 0
            next_review = progress.get('next_review_date') or '—'

            objectives_value = self.tr(
                'strategy.v2.overview.completed_format',
                default='{done} / {total} completed',
                done=done,
                total=total,
            )
            objectives_subtitle = self.tr(
                'strategy.v2.overview.in_progress_overdue',
                default='{in_progress} in progress, {overdue} overdue',
                in_progress=in_progress,
                overdue=overdue,
            )
            kpi_value = self.tr(
                'strategy.v2.overview.kpis_defined',
                default='{count} defined',
                count=kpi_count,
            )
            kpi_subtitle = f"{self.tr('strategy.v2.overview.next_review_card', default='Next Review')}: {next_review}"
            review_value = next_review or '—'
            review_subtitle = ''
            if next_review and next_review != '—':
                try:
                    target_date = datetime.strptime(next_review, '%Y-%m-%d').date()
                    delta_days = (target_date - date.today()).days
                    if delta_days >= 0:
                        review_subtitle = self.tr(
                            'strategy.v2.overview.in_n_days',
                            default='in {n} days',
                            n=delta_days,
                        )
                    else:
                        review_subtitle = self.tr(
                            'strategy.v2.overview.overdue_by_n_days',
                            default='overdue by {n} days',
                            n=abs(delta_days),
                        )
                except Exception:
                    review_subtitle = ''

            objectives_card = create_metric_card(
                self.strategy_overview_cards_row,
                label=self.tr('strategy.v2.overview.objectives_card', default='Objectives'),
                value=objectives_value,
                subtitle=objectives_subtitle,
                color='info',
                icon='🎯',
            )
            kpi_card = create_metric_card(
                self.strategy_overview_cards_row,
                label=self.tr('strategy.v2.overview.kpi_targets_card', default='KPI Targets'),
                value=kpi_value,
                subtitle=kpi_subtitle,
                color='success',
                icon='📊',
            )
            next_review_card = create_metric_card(
                self.strategy_overview_cards_row,
                label=self.tr('strategy.v2.overview.next_review_card', default='Next Review'),
                value=review_value,
                subtitle=review_subtitle,
                color='warning',
                icon='📅',
            )
            # Cards from create_metric_card have a fixed 240x110 size with
            # pack_propagate(False); enlarge them so the primary value
            # (e.g. "0 / 4 completed", "2026-07-15") and the secondary line
            # both render in full, then place via grid so each card gets an
            # equal share of the row width.
            for idx, card in enumerate((objectives_card, kpi_card, next_review_card)):
                card.configure(width=260, height=140)
                pad_right = (0, 12) if idx < 2 else (0, 0)
                card.grid(row=0, column=idx, sticky='nsew', padx=pad_right)
            self.strategy_overview_card_widgets = [objectives_card, kpi_card, next_review_card]

        # Key/value list
        if hasattr(self, 'strategy_overview_owner_var'):
            self.strategy_overview_owner_var.set(self._resolve_actor_name(active.get('owner_actor_id')) or '—')
        if hasattr(self, 'strategy_overview_reviewer_var'):
            self.strategy_overview_reviewer_var.set(self._resolve_actor_name(active.get('reviewer_actor_id')) or '—')
        if hasattr(self, 'strategy_overview_effective_var'):
            self.strategy_overview_effective_var.set(active.get('effective_date') or '—')
        if hasattr(self, 'strategy_overview_review_freq_var'):
            self.strategy_overview_review_freq_var.set(active.get('review_frequency') or '—')

    def _strategy_open_editor_for_active(self):
        if self.active_strategy:
            self.current_strategy_id = self.active_strategy['id']
            self._render_strategy_selection()
        notebook = getattr(self, 'strategy_notebook', None)
        tabs = getattr(self, 'strategy_tabs', None)
        if notebook is None or tabs is None:
            return
        editor_tab = tabs.get('Strategy Editor')
        if editor_tab is None:
            return
        try:
            notebook.select(editor_tab)
        except tk.TclError:
            pass

    def _toggle_overview_empty_state(self, show):
        empty = getattr(self, 'strategy_overview_empty_state', None)
        if empty is None:
            return
        section_attrs = (
            'strategy_overview_cards_row',
            'strategy_overview_kv_frame',
            'strategy_overview_action_row',
        )
        # The title row is the parent of title_label + status_holder; toggle that instead.
        title_row = None
        if hasattr(self, 'strategy_overview_title_label'):
            try:
                title_row = self.strategy_overview_title_label.master
            except tk.TclError:
                title_row = None
        if show:
            if title_row is not None:
                try:
                    title_row.grid_remove()
                except tk.TclError:
                    pass
            for attr in section_attrs:
                widget = getattr(self, attr, None)
                if widget is not None:
                    try:
                        widget.grid_remove()
                    except tk.TclError:
                        pass
            empty.grid()
        else:
            empty.grid_remove()
            if title_row is not None:
                try:
                    title_row.grid()
                except tk.TclError:
                    pass
            for attr in section_attrs:
                widget = getattr(self, attr, None)
                if widget is not None:
                    try:
                        widget.grid()
                    except tk.TclError:
                        pass

    def _refresh_child_trees(self, strategy_id):
        datasets = {
            'objective': list_strategy_objectives(strategy_id),
            'domain': list_strategy_domains(strategy_id),
            'roadmap': list_strategy_roadmap_items(strategy_id),
            'kpi': list_strategy_kpi_targets(strategy_id),
        }
        mappings = {
            'objective': ('objective_title', 'target_metric_name', 'target_value', 'status'),
            'domain': ('domain_or_process_name', 'priority', 'owner_actor_id', 'status'),
            'roadmap': ('phase', 'title', 'planned_end', 'status'),
            'kpi': ('metric_name', 'target_value', 'cadence', 'owner_actor_id'),
        }
        actor_resolved_columns = {'owner_actor_id'}
        for kind, rows in datasets.items():
            tree = getattr(self, f'strategy_tree_{kind}')
            tree.delete(*tree.get_children())
            keys = mappings[kind]
            for row in rows:
                values = []
                for k in keys:
                    raw = row.get(k, '')
                    if k in actor_resolved_columns and raw not in (None, ''):
                        values.append(self._resolve_actor_name(raw))
                    else:
                        values.append(self._translate_child_cell(kind, k, raw))
                tree.insert('', 'end', iid=str(row['id']), values=values)
            self._toggle_child_empty_state(kind, has_rows=bool(rows))
            self._update_child_action_states(kind)

        self.strategy_review_tree.delete(*self.strategy_review_tree.get_children())
        review_rows = list_strategy_review_log(strategy_id)
        logged_default = self.tr('strategy.v2.review.status_logged', default='Logged')
        for row in review_rows:
            review_date = self._format_review_datetime(row.get('review_date'))
            actor_display = self._resolve_actor_name(row.get('actor_id'))
            raw_status = row.get('resulting_status')
            if raw_status:
                translated = self._translate_strategy_status(raw_status)
                if not translated or translated == raw_status:
                    translated = self._translate_child_cell('roadmap', 'status', raw_status) or raw_status
                status_value = translated
            else:
                status_value = logged_default
            self.strategy_review_tree.insert(
                '',
                'end',
                values=(review_date, actor_display, row.get('action'), status_value, row.get('comments')),
            )
        self._toggle_simple_empty_state(
            self.strategy_review_tree,
            getattr(self, 'strategy_review_empty_state', None),
            has_rows=bool(review_rows),
        )

        if hasattr(self, 'strategy_candidate_tree'):
            self.strategy_candidate_tree.delete(*self.strategy_candidate_tree.get_children())
            candidate_rows = list_strategy_candidates(strategy_id=strategy_id)
            for row in candidate_rows:
                age_days = '—'
                if row.get('created_at'):
                    try:
                        age_days = (utc_now() - datetime.fromisoformat(row.get('created_at'))).days
                    except Exception:
                        age_days = '—'
                self.strategy_candidate_tree.insert('', 'end', iid=str(row['id']), values=(row.get('title'), row.get('disposition'), row.get('strategy_id') or '—', row.get('feedback_category') or '—', row.get('promotion_status') or '—', row.get('reviewed_at') or '—', age_days, row.get('updated_at')))
            self._toggle_simple_empty_state(
                self.strategy_candidate_tree,
                getattr(self, 'strategy_candidate_empty_state', None),
                has_rows=bool(candidate_rows),
            )
            self._render_candidate_details()

    def _toggle_child_empty_state(self, kind, *, has_rows):
        tree = getattr(self, f'strategy_tree_{kind}', None)
        empty = getattr(self, f'strategy_tree_{kind}_empty', None)
        self._toggle_simple_empty_state(tree, empty, has_rows=has_rows)

    def _show_all_child_empty_states(self):
        for kind in ('objective', 'domain', 'roadmap', 'kpi'):
            tree = getattr(self, f'strategy_tree_{kind}', None)
            if tree is not None:
                tree.delete(*tree.get_children())
            self._toggle_child_empty_state(kind, has_rows=False)
            self._update_child_action_states(kind)
        review_tree = getattr(self, 'strategy_review_tree', None)
        if review_tree is not None:
            review_tree.delete(*review_tree.get_children())
        self._toggle_simple_empty_state(
            review_tree,
            getattr(self, 'strategy_review_empty_state', None),
            has_rows=False,
        )
        candidate_tree = getattr(self, 'strategy_candidate_tree', None)
        if candidate_tree is not None:
            candidate_tree.delete(*candidate_tree.get_children())
        self._toggle_simple_empty_state(
            candidate_tree,
            getattr(self, 'strategy_candidate_empty_state', None),
            has_rows=False,
        )

    @staticmethod
    def _toggle_simple_empty_state(tree, empty_state, *, has_rows):
        if tree is None or empty_state is None:
            return
        if has_rows:
            empty_state.grid_remove()
            tree.grid()
        else:
            tree.grid_remove()
            empty_state.grid()

    def _current_user(self):
        return get_current_user(self)

    def _strategy_new(self):
        actor_id, role = self._current_user()
        if role not in ('Editor', 'Admin'):
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), self._st('dialog.only_editor_admin', default='Only Editor/Admin can create strategy drafts.'))
        sid = create_strategy({'title': self._st('new.default_title', default='New KM Strategy'), 'status': 'Draft'}, actor_id=actor_id, context='Strategy Page')
        self.current_strategy_id = sid
        self.refresh_strategy_page()

    def _strategy_save(self):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_edit_strategy(role, strategy)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        payload = {k: v.get().strip() for k, v in self.strategy_vars.items()}
        # Owner / reviewer fields are populated with actor names — map back to ids.
        name_to_id = {name: eid for eid, name in self._strategy_actor_pairs()}
        for actor_field in ('owner_actor_id', 'reviewer_actor_id'):
            raw = payload.get(actor_field) or ''
            if not raw:
                payload[actor_field] = None
                continue
            if raw in name_to_id:
                payload[actor_field] = name_to_id[raw]
            else:
                # Fall back: accept a raw integer if someone typed one in.
                try:
                    payload[actor_field] = int(raw)
                except (TypeError, ValueError):
                    payload[actor_field] = None
        update_strategy(strategy['id'], payload, actor_id=actor_id, context='Strategy Page')
        self.refresh_strategy_page()

    def _strategy_submit(self):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_submit_for_review(role, strategy)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        transition_strategy_status(strategy['id'], 'Under Review', actor_id=actor_id, comments=self._st('event.submitted_for_review', default='Submitted for strategy review'), context='Strategy Page')
        self.refresh_strategy_page()

    def _strategy_request_changes(self):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_request_changes(role, strategy, actor_id=actor_id)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        comments = self._open_text_dialog(
            title_key='strategy.dialog.request_changes_title',
            title_default='Request changes',
            label_key='strategy.dialog.comments_for_editor',
            label_default='Comments for the editor:',
        )
        if comments is None:
            return
        comments = comments or self._st('dialog.changes_requested', default='Changes requested')
        transition_strategy_status(strategy['id'], 'Draft', actor_id=actor_id, comments=comments, context='Strategy Page')
        self.refresh_strategy_page()

    def _strategy_activate(self):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_activate(role, strategy, actor_id=actor_id)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        transition_strategy_status(strategy['id'], 'Active', actor_id=actor_id, comments=self._st('event.approved_activated', default='Approved and activated'), context='Strategy Page')
        self.refresh_strategy_page()

    def _strategy_archive(self):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_archive(role, strategy)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        transition_strategy_status(strategy['id'], 'Archived', actor_id=actor_id, comments=self._st('event.archived_by_admin', default='Archived by admin'), context='Strategy Page')
        self.refresh_strategy_page()

    def _strategy_export(self):
        strategy = self._get_current_strategy()
        if not strategy:
            return
        path = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON', '*.json')], initialfile=f"strategy_{strategy['id']}_evidence.json")
        if not path:
            return
        out = export_strategy_evidence_file(strategy['id'], path)
        messagebox.showinfo(
            self._st('dialog.exported_title', default='Exported'),
            self._st('dialog.strategy_exported_to', default='Strategy evidence exported to:\n{path}', path=out),
        )

    def _strategy_add_child(self, kind):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_manage_children(role, strategy)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        if not strategy:
            return

        dispatch = {
            'objective': self._open_objective_dialog,
            'domain': self._open_domain_dialog,
            'roadmap': self._open_roadmap_dialog,
            'kpi': self._open_kpi_target_dialog,
        }
        opener = dispatch.get(kind)
        if opener is None:
            return
        opener()

    # ------------------------------------------------------------------
    # Form dialogs
    # ------------------------------------------------------------------

    _PRIORITY_CHOICES = ('High', 'Medium', 'Low')
    _CADENCE_CHOICES = ('Monthly', 'Quarterly')

    def _build_form_dialog(self, title_key, title_default):
        dlg = tk.Toplevel(self)
        dlg.title(self._st(title_key, default=title_default))
        dlg.transient(self)
        dlg.resizable(False, False)
        dlg.grab_set()

        body = ttk.Frame(dlg, padding=(CARD_PAD, CARD_PAD))
        body.pack(fill='both', expand=True)
        body.columnconfigure(1, weight=1)
        return dlg, body

    def _add_form_buttons(self, dlg, on_save):
        bar = ttk.Frame(dlg, padding=(CARD_PAD, 0, CARD_PAD, CARD_PAD))
        bar.pack(fill='x')
        ttk.Button(
            bar,
            text=self.tr('common.action.cancel', default='Cancel'),
            command=dlg.destroy,
        ).pack(side='right', padx=BUTTON_PAD_X)
        ttk.Button(
            bar,
            text=self.tr('common.action.save', default='Save'),
            command=on_save,
        ).pack(side='right', padx=BUTTON_PAD_X)

    def _show_validation(self, message_key, message_default):
        messagebox.showwarning(
            self.tr('common.dialog.validation_title', default='Validation'),
            self._st(message_key, default=message_default),
            parent=self,
        )

    def _parse_optional_float(self, raw):
        text = (raw or '').strip()
        if not text:
            return 0.0
        try:
            return float(text)
        except ValueError:
            return None

    def _open_objective_dialog(self, existing=None):
        strategy = self._get_current_strategy()
        actor_id, _role = self._current_user()
        if not strategy:
            return

        is_edit = existing is not None
        dlg_title_key = 'dialog.objective.edit_title' if is_edit else 'dialog.objective.title'
        dlg_title_default = 'Edit Objective' if is_edit else 'Add Objective'
        dlg, body = self._build_form_dialog(dlg_title_key, dlg_title_default)

        title_var = tk.StringVar(value=(existing or {}).get('objective_title') or '')
        metric_var = tk.StringVar(value=(existing or {}).get('target_metric_name') or '')
        target_raw = (existing or {}).get('target_value')
        target_var = tk.StringVar(value='' if target_raw in (None, '') else str(target_raw))
        due_var = tk.StringVar(value=(existing or {}).get('due_date') or '')
        priority_var = tk.StringVar(value=(existing or {}).get('priority') or 'Medium')

        rows = (
            (self._st('dialog.objective.field.title', default='Objective title') + ' *', ttk.Entry(body, textvariable=title_var)),
            (self._st('dialog.objective.field.metric', default='Target metric name'), ttk.Entry(body, textvariable=metric_var)),
            (self._st('dialog.objective.field.target_value', default='Target value (number)'), ttk.Entry(body, textvariable=target_var)),
            (self._st('dialog.objective.field.due_date', default='Due date (YYYY-MM-DD)'), ttk.Entry(body, textvariable=due_var)),
            (self._st('dialog.objective.field.priority', default='Priority'), ttk.Combobox(body, textvariable=priority_var, values=self._PRIORITY_CHOICES, state='readonly')),
        )
        for row_idx, (label, widget) in enumerate(rows):
            ttk.Label(body, text=label, anchor='w').grid(row=row_idx, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
            widget.grid(row=row_idx, column=1, sticky='ew', pady=4)

        def _save():
            title_value = title_var.get().strip()
            if not title_value:
                self._show_validation('dialog.objective.error.title_required', 'Objective title is required.')
                return
            target_value = self._parse_optional_float(target_var.get())
            if target_value is None:
                self._show_validation('dialog.objective.error.target_numeric', 'Target value must be numeric.')
                return
            payload = {
                'objective_title': title_value,
                'target_metric_name': metric_var.get().strip(),
                'target_value': target_value,
                'due_date': due_var.get().strip(),
                'priority': priority_var.get().strip() or 'Medium',
            }
            if is_edit:
                update_strategy_objective(
                    int(existing['id']),
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            else:
                payload['owner_actor_id'] = actor_id
                payload['status'] = 'Not Started'
                add_strategy_objective(
                    strategy['id'],
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            dlg.destroy()
            self.refresh_strategy_page()

        self._add_form_buttons(dlg, _save)

    def _open_domain_dialog(self, existing=None):
        strategy = self._get_current_strategy()
        actor_id, _role = self._current_user()
        if not strategy:
            return

        is_edit = existing is not None
        dlg_title_key = 'dialog.domain.edit_title' if is_edit else 'dialog.domain.title'
        dlg_title_default = 'Edit Priority Domain' if is_edit else 'Add Priority Domain'
        dlg, body = self._build_form_dialog(dlg_title_key, dlg_title_default)

        procs = get_all_processes()
        process_map = {p[1]: p[0] for p in procs}
        process_choices = [''] + sorted(process_map.keys())
        process_id_to_name = {pid: name for name, pid in process_map.items()}

        existing = existing or {}
        name_var = tk.StringVar(value=existing.get('domain_or_process_name') or '')
        process_var = tk.StringVar(value=process_id_to_name.get(existing.get('process_id'), ''))
        priority_var = tk.StringVar(value=existing.get('priority') or 'Medium')

        ttk.Label(body, text=self._st('dialog.domain.field.name', default='Domain or process name') + ' *', anchor='w').grid(row=0, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=name_var).grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.domain.field.process_link', default='Link to process'), anchor='w').grid(row=1, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Combobox(body, textvariable=process_var, values=process_choices, state='readonly').grid(row=1, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.domain.field.rationale', default='Rationale'), anchor='nw').grid(row=2, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        rationale_text = tk.Text(body, height=3, wrap='word')
        rationale_text.grid(row=2, column=1, sticky='ew', pady=4)
        if existing.get('rationale'):
            rationale_text.insert('1.0', existing.get('rationale') or '')

        ttk.Label(body, text=self._st('dialog.domain.field.priority', default='Priority'), anchor='w').grid(row=3, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Combobox(body, textvariable=priority_var, values=self._PRIORITY_CHOICES, state='readonly').grid(row=3, column=1, sticky='ew', pady=4)

        def _save():
            name_value = name_var.get().strip()
            if not name_value:
                self._show_validation('dialog.domain.error.name_required', 'Domain or process name is required.')
                return
            payload = {
                'domain_or_process_name': name_value,
                'rationale': rationale_text.get('1.0', 'end').strip(),
                'priority': priority_var.get().strip() or 'Medium',
                'process_id': process_map.get(process_var.get().strip()),
            }
            if is_edit:
                update_strategy_domain(
                    int(existing['id']),
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            else:
                payload['owner_actor_id'] = actor_id
                payload['status'] = 'Planned'
                add_strategy_domain(
                    strategy['id'],
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            dlg.destroy()
            self.refresh_strategy_page()

        self._add_form_buttons(dlg, _save)

    def _open_roadmap_dialog(self, existing=None):
        strategy = self._get_current_strategy()
        actor_id, _role = self._current_user()
        if not strategy:
            return

        is_edit = existing is not None
        dlg_title_key = 'dialog.roadmap.edit_title' if is_edit else 'dialog.roadmap.title'
        dlg_title_default = 'Edit Roadmap Item' if is_edit else 'Add Roadmap Item'
        dlg, body = self._build_form_dialog(dlg_title_key, dlg_title_default)

        existing = existing or {}
        title_var = tk.StringVar(value=existing.get('title') or '')
        phase_var = tk.StringVar(value=existing.get('phase') or 'Phase 1')
        start_var = tk.StringVar(value=existing.get('planned_start') or '')
        end_var = tk.StringVar(value=existing.get('planned_end') or '')
        deps_var = tk.StringVar(value=existing.get('dependency_notes') or '')

        ttk.Label(body, text=self._st('dialog.roadmap.field.title', default='Milestone title') + ' *', anchor='w').grid(row=0, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=title_var).grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.roadmap.field.phase', default='Phase (e.g., Phase 1)'), anchor='w').grid(row=1, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=phase_var).grid(row=1, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.roadmap.field.description', default='Description'), anchor='nw').grid(row=2, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        description_text = tk.Text(body, height=3, wrap='word')
        description_text.grid(row=2, column=1, sticky='ew', pady=4)
        if existing.get('description'):
            description_text.insert('1.0', existing.get('description') or '')

        ttk.Label(body, text=self._st('dialog.roadmap.field.planned_start', default='Planned start (YYYY-MM-DD)'), anchor='w').grid(row=3, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=start_var).grid(row=3, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.roadmap.field.planned_end', default='Planned end (YYYY-MM-DD)'), anchor='w').grid(row=4, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=end_var).grid(row=4, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.roadmap.field.dependencies', default='Dependency notes'), anchor='w').grid(row=5, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=deps_var).grid(row=5, column=1, sticky='ew', pady=4)

        def _save():
            title_value = title_var.get().strip()
            if not title_value:
                self._show_validation('dialog.roadmap.error.title_required', 'Milestone title is required.')
                return
            payload = {
                'phase': phase_var.get().strip() or 'Phase 1',
                'title': title_value,
                'description': description_text.get('1.0', 'end').strip(),
                'planned_start': start_var.get().strip(),
                'planned_end': end_var.get().strip(),
                'dependency_notes': deps_var.get().strip(),
            }
            if is_edit:
                update_strategy_roadmap_item(
                    int(existing['id']),
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            else:
                payload['owner_actor_id'] = actor_id
                payload['status'] = 'Planned'
                add_strategy_roadmap_item(
                    strategy['id'],
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            dlg.destroy()
            self.refresh_strategy_page()

        self._add_form_buttons(dlg, _save)

    def _open_kpi_target_dialog(self, existing=None):
        strategy = self._get_current_strategy()
        actor_id, _role = self._current_user()
        if not strategy:
            return

        is_edit = existing is not None
        dlg_title_key = 'dialog.kpi.edit_title' if is_edit else 'dialog.kpi.title'
        dlg_title_default = 'Edit KPI Target' if is_edit else 'Add KPI Target'
        dlg, body = self._build_form_dialog(dlg_title_key, dlg_title_default)

        existing = existing or {}
        metric_var = tk.StringVar(value=existing.get('metric_name') or '')
        target_raw = existing.get('target_value')
        target_var = tk.StringVar(value='' if target_raw in (None, '') else str(target_raw))
        cadence_var = tk.StringVar(value=existing.get('cadence') or 'Monthly')

        ttk.Label(body, text=self._st('dialog.kpi.field.metric', default='Metric name') + ' *', anchor='w').grid(row=0, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=metric_var).grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.kpi.field.target_value', default='Target value (number)'), anchor='w').grid(row=1, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Entry(body, textvariable=target_var).grid(row=1, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.kpi.field.cadence', default='Cadence'), anchor='w').grid(row=2, column=0, sticky='w', padx=(0, CARD_PAD), pady=4)
        ttk.Combobox(body, textvariable=cadence_var, values=self._CADENCE_CHOICES, state='readonly').grid(row=2, column=1, sticky='ew', pady=4)

        ttk.Label(body, text=self._st('dialog.kpi.field.rationale', default='Rationale'), anchor='nw').grid(row=3, column=0, sticky='nw', padx=(0, CARD_PAD), pady=4)
        rationale_text = tk.Text(body, height=3, wrap='word')
        rationale_text.grid(row=3, column=1, sticky='ew', pady=4)
        if existing.get('rationale'):
            rationale_text.insert('1.0', existing.get('rationale') or '')

        def _save():
            metric_value = metric_var.get().strip()
            if not metric_value:
                self._show_validation('dialog.kpi.error.metric_required', 'Metric name is required.')
                return
            target_value = self._parse_optional_float(target_var.get())
            if target_value is None:
                self._show_validation('dialog.kpi.error.target_numeric', 'Target value must be numeric.')
                return
            payload = {
                'metric_name': metric_value,
                'target_value': target_value,
                'cadence': cadence_var.get().strip() or 'Monthly',
                'rationale': rationale_text.get('1.0', 'end').strip(),
            }
            if is_edit:
                update_strategy_kpi_target(
                    int(existing['id']),
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            else:
                payload['owner_actor_id'] = actor_id
                add_strategy_kpi_target(
                    strategy['id'],
                    payload,
                    actor_id=actor_id,
                    context='Strategy Page',
                )
            dlg.destroy()
            self.refresh_strategy_page()

        self._add_form_buttons(dlg, _save)

    def _open_text_dialog(self, *, title_key, title_default, label_key, label_default):
        """Modal Toplevel that captures a short text response. Returns string or None on cancel."""
        dlg = tk.Toplevel(self)
        dlg.title(self.tr(title_key, default=title_default))
        dlg.transient(self)
        dlg.resizable(False, False)
        dlg.grab_set()

        body = ttk.Frame(dlg, padding=(CARD_PAD, CARD_PAD))
        body.pack(fill='both', expand=True)
        body.columnconfigure(0, weight=1)

        ttk.Label(body, text=self.tr(label_key, default=label_default), anchor='w').grid(row=0, column=0, sticky='w', pady=(0, 4))
        text_widget = tk.Text(body, height=5, width=56, wrap='word')
        text_widget.grid(row=1, column=0, sticky='ew')

        result = {'value': None}

        def _save():
            result['value'] = text_widget.get('1.0', 'end').strip()
            dlg.destroy()

        bar = ttk.Frame(dlg, padding=(CARD_PAD, 0, CARD_PAD, CARD_PAD))
        bar.pack(fill='x')
        ttk.Button(
            bar,
            text=self.tr('common.action.cancel', default='Cancel'),
            command=dlg.destroy,
        ).pack(side='right', padx=BUTTON_PAD_X)
        ttk.Button(
            bar,
            text=self.tr('common.action.save', default='Save'),
            command=_save,
        ).pack(side='right', padx=BUTTON_PAD_X)

        text_widget.focus_set()
        self.wait_window(dlg)
        return result['value']

    def _strategy_delete_child(self, kind):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_manage_children(role, strategy)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        tree = getattr(self, f'strategy_tree_{kind}')
        sel = tree.selection()
        if not sel:
            return
        row_id = int(sel[0])
        if kind == 'objective':
            delete_strategy_objective(row_id, actor_id=actor_id, context='Strategy Page')
        elif kind == 'domain':
            delete_strategy_domain(row_id, actor_id=actor_id, context='Strategy Page')
        elif kind == 'roadmap':
            delete_strategy_roadmap_item(row_id, actor_id=actor_id, context='Strategy Page')
        elif kind == 'kpi':
            delete_strategy_kpi_target(row_id, actor_id=actor_id, context='Strategy Page')
        self.refresh_strategy_page()

    _CHILD_KIND_TO_LISTER = {
        'objective': list_strategy_objectives,
        'domain': list_strategy_domains,
        'roadmap': list_strategy_roadmap_items,
        'kpi': list_strategy_kpi_targets,
    }

    def _strategy_edit_child(self, kind):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_manage_children(role, strategy)
        if not allowed:
            return messagebox.showwarning(self._st('dialog.denied_title', default='Denied'), reason)
        tree = getattr(self, f'strategy_tree_{kind}', None)
        if tree is None:
            return
        sel = tree.selection()
        if not sel:
            return
        row_id = int(sel[0])
        lister = self._CHILD_KIND_TO_LISTER.get(kind)
        if lister is None or not strategy:
            return
        rows = lister(strategy['id'])
        existing = next((r for r in rows if int(r.get('id')) == row_id), None)
        if not existing:
            return
        dispatch = {
            'objective': self._open_objective_dialog,
            'domain': self._open_domain_dialog,
            'roadmap': self._open_roadmap_dialog,
            'kpi': self._open_kpi_target_dialog,
        }
        opener = dispatch.get(kind)
        if opener is None:
            return
        opener(existing=existing)

    def _update_child_action_states(self, kind):
        tree = getattr(self, f'strategy_tree_{kind}', None)
        edit_btn = getattr(self, f'strategy_tree_{kind}_edit_btn', None)
        if tree is None or edit_btn is None:
            return
        try:
            has_selection = bool(tree.selection())
        except tk.TclError:
            has_selection = False
        try:
            edit_btn.configure(state='normal' if has_selection else 'disabled')
        except tk.TclError:
            pass

    def _set_candidate_disposition(self, disposition):
        strategy = self._get_current_strategy()
        actor_id, role = self._current_user()
        allowed, reason = can_request_changes(role, {'status': 'Under Review', 'reviewer_actor_id': strategy.get('reviewer_actor_id') if strategy else None}, actor_id=actor_id)
        if not allowed and role != 'Admin':
            return messagebox.showwarning(
                self._st('dialog.denied_title', default='Denied'),
                self._st('dialog.candidate_disposition_denied', default='Only assigned reviewer/admin can set candidate disposition.'),
            )
        sel = self.strategy_candidate_tree.selection() if hasattr(self, 'strategy_candidate_tree') else ()
        if not sel:
            return
        notes = self._open_text_dialog(
            title_key='strategy.prompt.disposition_notes.title',
            title_default='Disposition notes',
            label_key='strategy.prompt.disposition_notes.label',
            label_default='Optional notes:',
        )
        if notes is None:
            return
        set_strategy_candidate_disposition(
            int(sel[0]),
            disposition=disposition,
            actor_id=actor_id,
            notes=notes,
            strategy_id=(strategy or {}).get('id'),
        )
        self.refresh_strategy_page()

    def _render_candidate_details(self):
        sel = self.strategy_candidate_tree.selection() if hasattr(self, 'strategy_candidate_tree') else ()
        has_selection = bool(sel)
        if hasattr(self, 'strategy_candidate_action_btns'):
            for btn in self.strategy_candidate_action_btns:
                try:
                    btn.configure(state='normal' if has_selection else 'disabled')
                except tk.TclError:
                    pass
        if hasattr(self, 'strategy_candidate_hint_label'):
            try:
                if has_selection:
                    self.strategy_candidate_hint_label.pack_forget()
                else:
                    self.strategy_candidate_hint_label.pack(side='left', padx=(12, 4))
            except tk.TclError:
                pass
        if not has_selection:
            if hasattr(self, 'strategy_candidate_details_card'):
                try:
                    self.strategy_candidate_details_card.grid_remove()
                except tk.TclError:
                    pass
            return
        row_id = int(sel[0])
        row = next((r for r in list_strategy_candidates(limit=500) if int(r.get('id')) == row_id), None)
        if not row:
            return
        if hasattr(self, 'strategy_candidate_details_title_var'):
            self.strategy_candidate_details_title_var.set(
                self.tr(
                    'strategy.v2.candidate.details.heading_fmt',
                    default='Candidate #{id}',
                    id=row.get('id'),
                )
            )
        rationale = (row.get('disposition_rationale') or '—').strip() or '—'
        rationale_label = self.tr('strategy.v2.candidate.details.rationale_label', default='Disposition rationale')
        link_label = self.tr('strategy.v2.candidate.details.linked_label', default='Linked')
        reviewed_label = self.tr('strategy.v2.candidate.details.reviewed_label', default='Reviewed at')
        strategy_token = self.tr('strategy.v2.candidate.details.strategy_token', default='strategy')
        objective_token = self.tr('strategy.v2.candidate.details.objective_token', default='objective')
        domain_token = self.tr('strategy.v2.candidate.details.domain_token', default='domain')
        body_text = (
            f"{rationale_label}: {rationale}\n"
            f"{link_label}: {strategy_token}={row.get('strategy_id') or '—'}, "
            f"{objective_token}={row.get('objective_id') or '—'}, "
            f"{domain_token}={row.get('domain_id') or '—'}\n"
            f"{reviewed_label}: {row.get('reviewed_at') or '—'}"
        )
        self.strategy_candidate_details_var.set(body_text)
        if hasattr(self, 'strategy_candidate_details_card'):
            try:
                self.strategy_candidate_details_card.grid()
            except tk.TclError:
                pass

    # ------------------------------------------------------------------
    # Help popups (page-level + per-tab)
    # ------------------------------------------------------------------

    def _build_strategy_tab_heading(self, parent, *, row, title_key, title_default, help_slug, columnspan=1):
        heading_row = ttk.Frame(parent)
        heading_row.grid(row=row, column=0, columnspan=columnspan, sticky='ew', pady=(0, 4))
        ttk.Label(
            heading_row,
            text=self._st(title_key, default=title_default),
            style='Title.TLabel',
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda slug=help_slug: self._show_strategy_tab_help_popup(slug),
        ).pack(side='left')
        return heading_row

    _STRATEGY_TAB_HELP_DEFAULTS = {
        'overview': (
            'About the Overview',
            (
                'The Overview gives you a one-glance status of the currently Active strategy.\n\n'
                'What you see:\n'
                '- Active strategy ID and title\n'
                '- Status (Draft / Submitted / Active / Archived)\n'
                '- Owner (the actor accountable for the strategy) and Reviewer (the actor who validates it)\n'
                '- Effective Date (when this strategy version became active)\n'
                '- Next Review Date (when it is due for periodic review)\n'
                '- Objectives summary (completed / in progress / overdue)\n'
                '- KPI targets count\n\n'
                'If no strategy is active, the Overview will guide you to the Strategy Editor to create one. '
                'To make changes, switch to the Strategy Editor tab.'
            ),
        ),
        'editor': (
            'About the Strategy Editor',
            (
                'The Strategy Editor is where you author and govern strategy documents.\n\n'
                'Lifecycle:\n'
                '- Draft — Editable. Use New Draft to create a fresh version.\n'
                '- Submitted — Sent to the Reviewer for validation. The Reviewer may Approve or Request Changes.\n'
                '- Active — The currently published strategy. Only one strategy can be Active at a time.\n'
                '- Archived — Retired strategies, kept for audit purposes.\n\n'
                'Action buttons:\n'
                '- New Draft — Create a new strategy version\n'
                '- Save — Persist current edits without changing status\n'
                '- Submit — Send the draft to the Reviewer\n'
                '- Request Changes — Reviewer action: send back to owner with comments\n'
                '- Activate — Reviewer action: publish the strategy and supersede the previous Active one\n'
                '- Archive — Move an inactive strategy to Archived\n'
                '- Export Evidence — Generate a formatted evidence document of the strategy for the Reports & Evidence pack\n\n'
                'Required fields:\n'
                'Title, Summary, Owner, Reviewer, Effective Date, Review Frequency, Next Review Date.\n\n'
                'Optional:\n'
                'Context/Problem (what the strategy responds to), Scope (what it covers), Notes.'
            ),
        ),
        'objectives': (
            'About Objectives',
            (
                'Strategic objectives are the measurable outcomes the KM Strategy commits to achieving. '
                'Each objective should follow SMART principles (Specific, Measurable, Achievable, Relevant, Time-bound).\n\n'
                'Each objective has:\n'
                "- Objective — The outcome statement (e.g., 'Capture top 20 critical processes')\n"
                "- Target metric — How progress is measured (e.g., 'Processes documented')\n"
                '- Target value — The numeric target (e.g., 20)\n'
                '- Status — Planned / In Progress / Completed / Blocked / Cancelled\n\n'
                'Objectives are linked to the Active strategy. They appear in the Overview summary (X of Y completed) '
                'and feed the Reports & Evidence pack.\n\n'
                'Tip: Keep the number of objectives small (3–7) for focus. Sub-objectives or task lists can live in your project tracker, not here.'
            ),
        ),
        'domains': (
            'About Priority Domains',
            (
                "Priority domains rank the organization's knowledge domains by strategic importance. "
                'They drive where capture and curation effort goes first.\n\n'
                'Each entry has:\n'
                "- Domain / process — The knowledge area (e.g., 'IT Operations', 'HR Processes', 'Compliance Documentation')\n"
                '- Priority — High / Medium / Low\n'
                '- Owner — The actor accountable for the domain\n'
                '- Status — Planned / Active / Completed / Deferred\n\n'
                'Why this matters:\n'
                'Public-sector organizations have more knowledge to capture than capacity to capture it. '
                "Priority domains force a strategic choice: 'We will document IT Operations and HR before Compliance this year.' "
                'This list directly informs the Capture Wizard backlog and the Knowledge Audit scope.'
            ),
        ),
        'roadmap': (
            'About the Roadmap',
            (
                'The roadmap turns the strategy into a sequenced execution plan with phased milestones and planned end dates.\n\n'
                'Each milestone has:\n'
                '- Phase — Phase 1 (foundation), Phase 2 (expansion), Phase 3 (maturity)\n'
                "- Milestone — The deliverable (e.g., 'Establish governance committee', 'Capture HR critical processes')\n"
                '- Planned end — Target completion date\n'
                '- Status — Planned / In Progress / Completed / Delayed\n\n'
                'The phases align with the deployment maturity levels in Annex G of the framework. '
                'Phase 1 typically corresponds to Initial → Defined maturity, Phase 2 to Defined → Managed, '
                'Phase 3 to Managed → Optimizing.\n\n'
                "Tip: Keep milestones outcome-oriented ('repository taxonomy defined') rather than activity-oriented ('hold a workshop')."
            ),
        ),
        'kpis': (
            'About Performance Indicator Targets',
            (
                'This is where you define the KPI targets that measure whether the strategy is succeeding.\n\n'
                'Each KPI has:\n'
                "- Metric — The indicator name (e.g., 'Active contribution rate', 'Asset freshness', 'Search success rate', 'Average retrieval time')\n"
                '- Target value — The numeric target\n'
                '- Cadence — How often the KPI is measured (Monthly / Quarterly)\n'
                '- Owner — The actor accountable for the KPI\n\n'
                'These KPI definitions are the source of truth for:\n'
                '- The KPI dashboard (Reports & Evidence → KPIs tab)\n'
                '- The Framework Health page metrics\n'
                '- Monthly / Quarterly governance review meetings\n\n'
                'Tip: Use the four canonical KM KPIs from Annex F as a starting point: '
                'contribution rate, freshness, search success, retrieval time.'
            ),
        ),
        'review': (
            'About Review and Decisions',
            (
                'This tab logs all formal review actions taken on the strategy, providing the audit trail required by '
                'ISO 30401 leadership clauses.\n\n'
                'Each entry captures:\n'
                '- Date — When the review or decision occurred\n'
                '- Actor — Who logged the entry\n'
                "- Action — What was done (e.g., 'Initial review', 'Quarterly check', 'Activate', 'Archive')\n"
                '- Status — The resulting state\n'
                '- Comments — Free-text rationale or notes\n\n'
                'When entries are created automatically:\n'
                'The system creates an entry whenever a strategy is Activated, Archived, or has its status changed via the Strategy Editor.\n\n'
                'When to add a manual entry:\n'
                'After a quarterly review meeting, after a sponsor decision, after an exception is granted — anything that should be traceable.\n\n'
                'This log is included in the Strategy section of the evidence pack.'
            ),
        ),
        'feedback': (
            'About Feedback Candidates',
            (
                'Feedback candidates are user-submitted improvement suggestions for the strategy. '
                'They flow in from comment fields and feedback forms across the app.\n\n'
                'Disposition workflow:\n'
                '- Mark Incorporated — The suggestion was adopted into the next strategy draft\n'
                '- Keep Pending — Under consideration; revisit at the next review cycle\n'
                '- Reject Candidate — Out of scope or not viable; record the rationale\n'
                '- Mark Superseded/Obsolete — A newer suggestion or strategy version replaces this one\n\n'
                'Why this matters:\n'
                'Closing the loop between operational use and strategic governance is a hallmark of a mature KM system. '
                'Auditors look for evidence that user feedback is reviewed and dispositioned — not just collected. '
                'Candidates flow through the disposition workflow on their own track; their disposition state does not block strategy activation.'
            ),
        ),
    }

    _STRATEGY_PAGE_HELP_DEFAULT_TITLE = 'About KM Strategy'
    _STRATEGY_PAGE_HELP_DEFAULT_BODY = (
        'This page is where you define and manage the Knowledge Management strategy for the organization. '
        "The strategy is the top-level driver that aligns objectives, knowledge domains, KPIs, and roadmap milestones with the organization's mission "
        'and ISO 30401 leadership requirements.\n\n'
        'Seven tabs work together:\n\n'
        '- Overview — A read-only summary of the active strategy (status, owner, reviewer, dates, objective progress, KPI count, next review).\n\n'
        '- Strategy Editor — Create, edit, and manage the lifecycle of strategies. Use New Draft to start a new version, Save / Submit to push it through review, '
        'Activate to make it the live strategy, and Archive to retire old versions.\n\n'
        '- Objectives — Specific, measurable strategic objectives with target metrics and target values. Each objective rolls up to the Active strategy.\n\n'
        '- Priority Domains — Knowledge domains (e.g., IT Operations, HR Processes, Compliance) ranked by strategic priority. '
        'This drives where the team focuses capture and curation effort first.\n\n'
        '- Roadmap — Phased milestones (Phase 1, Phase 2, Phase 3) with planned end dates. The roadmap turns the strategy into a sequenced execution plan.\n\n'
        '- Performance Indicator Targets — KPI definitions with target values and measurement cadences (Monthly / Quarterly). '
        'These KPIs feed the dashboards and the Reports & Evidence pack.\n\n'
        '- Review/Decisions — A log of all formal review actions taken on the strategy (initial review, quarterly checks, decisions made). '
        'Provides the audit trail required by ISO 30401.\n\n'
        '- Feedback Candidates — User-submitted improvement suggestions for the strategy, with disposition workflow '
        '(Incorporated / Pending / Rejected / Superseded). Closes the loop between operational use and strategic governance.\n\n'
        'The Strategy is alive: it has a lifecycle (Draft → Submitted → Active → Archived), is reviewed on a defined cadence, '
        'and is continuously improved through feedback candidates.'
    )

    def _show_strategy_help_popup(self):
        title = self.tr(
            'strategy.v2.help.page.title',
            default=self._STRATEGY_PAGE_HELP_DEFAULT_TITLE,
        )
        body = self.tr(
            'strategy.v2.help.page.body',
            default=self._STRATEGY_PAGE_HELP_DEFAULT_BODY,
        )
        self._show_strategy_popup(title, body)

    def _show_strategy_tab_help_popup(self, slug):
        descriptor = self._STRATEGY_TAB_HELP_DEFAULTS.get(slug)
        if not descriptor:
            return
        default_title, default_body = descriptor
        title = self.tr(f'strategy.v2.help.{slug}.title', default=default_title)
        body = self.tr(f'strategy.v2.help.{slug}.body', default=default_body)
        self._show_strategy_popup(title, body)

    def _show_strategy_popup(self, title, body):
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
            height=22,
            width=72,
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
            text=self.tr('strategy.v2.help.close', default='Close'),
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
        try:
            popup.grab_set()
        except tk.TclError:
            pass
        popup.bind('<Escape>', lambda _e: popup.destroy())
