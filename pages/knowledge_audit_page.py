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

from services.database_compat import (
    ROLES,
    get_connection,
    get_global_interactions,
    get_knowledge_assets_catalog,
    get_process_by_id,
    get_process_catalog,
    normalize_status,
    search_knowledge_assets,
)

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
from services.workflows.process_wizard import process_wizard_quality_report, process_wizard_auto_number
from services.sharing_service import list_feedback_promotions, list_audit_inputs
from database import (
    insert_km_knowledge_map_entry,
    list_km_knowledge_map_entries,
    update_km_knowledge_map_entry,
    insert_km_risk_register_entry,
    list_km_risk_register_entries,
    update_km_risk_register_entry,
    insert_km_questionnaire_response,
    list_km_questionnaire_responses,
    insert_km_audit_assessment,
    list_km_audit_assessments,
    get_km_audit_assessment,
    delete_km_audit_assessment,
)
from ui_shared.forms.process_fields import get_process_field_options, bind_institution_department, build_process_governance_fields
from policy.navigation_policy import can_role_access_page, can_view_page, can_view_tab, get_allowed_pages, get_allowed_tabs
from ui_components.task_editor_dialog import open_task_editor
from ui_components.scrollable_frame import ScrollableFrame
from ui_components.design_system import (
    create_page_header,
    create_metric_card,
    create_info_banner,
    create_empty_state,
    create_card,
    create_help_button,
)
from ui_shared.tokens import SPACING, SECTION_GAP, CARD_GAP, MIN_WINDOW_SIZE, make_section, make_card


PADX, PADY = 12, 8

_KM_MATURITY_QUESTIONS = [
    ('km_q01', 'Does your organization have documented processes for knowledge capture?'),
    ('km_q02', 'Are lessons learned systematically recorded after projects or activities?'),
    ('km_q03', 'Is critical knowledge mapped to key personnel and roles?'),
    ('km_q04', 'Are knowledge holders cross-trained to reduce single-point-of-failure risk?'),
    ('km_q05', 'Does your organization have a formal knowledge retention policy?'),
    ('km_q06', 'Are knowledge assets regularly reviewed and kept up to date?'),
    ('km_q07', 'Is there a searchable, accessible repository of organizational knowledge?'),
    ('km_q08', 'Are new employees provided structured access to organizational knowledge?'),
    ('km_q09', 'Does leadership actively promote and incentivize knowledge sharing?'),
    ('km_q10', 'Is there a systematic process to identify and address knowledge gaps?'),
]


_TAB_KEY_BY_NAME = {
    'Audit Inputs': 'tab.audit_inputs',
    'Knowledge Map': 'tab.knowledge_map',
    'Risk Register': 'tab.risk_register',
    'Audit Questionnaire': 'tab.audit_questionnaire',
}

_KM_CRITICALITY_KEYS = {
    'Critical': 'v2.km.criticality.critical',
    'Important': 'v2.km.criticality.important',
    'Low': 'v2.km.criticality.low',
}

_KM_STATE_KEYS = {
    'Documented': 'v2.km.state.documented',
    'Partially Documented': 'v2.km.state.partially_documented',
    'Tacit Only': 'v2.km.state.tacit_only',
}

_KM_PRIORITY_KEYS = {
    'High': 'v2.km.priority.high',
    'Medium': 'v2.km.priority.medium',
    'Low': 'v2.km.priority.low',
}

_RISK_TYPE_KEYS = {
    'Knowledge Loss': 'v2.risk.type.knowledge_loss',
    'Duplication': 'v2.risk.type.duplication',
    'Inconsistency': 'v2.risk.type.inconsistency',
    'Compliance Gap': 'v2.risk.type.compliance_gap',
    'Access Failure': 'v2.risk.type.access_failure',
}

_RISK_LEVEL_KEYS = {
    'High': 'v2.severity.high',
    'Medium': 'v2.severity.medium',
    'Low': 'v2.severity.low',
}

_RISK_STATUS_KEYS = {
    'Open': 'v2.risk.status.open',
    'Mitigated': 'v2.risk.status.mitigated',
    'Accepted': 'v2.risk.status.accepted',
    'Closed': 'v2.risk.status.closed',
}

_AUDIT_PRIORITY_KEYS = {
    'High': 'v2.recommendation.severity.high',
    'Medium': 'v2.recommendation.severity.medium',
    'Low': 'v2.recommendation.severity.low',
}

_AUDIT_SCOPE_KEYS = {
    'Global': 'v2.scope.global',
    'Institution': 'v2.scope.institution',
    'Department': 'v2.scope.department',
    'All': 'v2.scope.all',
}

_AUDIT_SEARCH_SIGNAL_KEYS = {
    'Critical': 'v2.search.signal.critical',
    'Monitor': 'v2.search.signal.monitor',
    'OK': 'v2.search.signal.ok',
}

_AUDIT_DEPENDENCY_NOTE_KEYS = {
    'Single-point candidate': 'v2.dependency.note.single_point',
    'Monitor load': 'v2.dependency.note.monitor',
}


# Maturity level mapping from average score (lower bound inclusive,
# upper bound exclusive except for the top bucket which is inclusive at 5.0).
_MATURITY_LEVELS = (
    (0.0, 1.0, 'Initial', 'knowledge_audit.v2.maturity.initial'),
    (1.0, 2.0, 'Repeatable', 'knowledge_audit.v2.maturity.repeatable'),
    (2.0, 3.0, 'Defined', 'knowledge_audit.v2.maturity.defined'),
    (3.0, 4.0, 'Managed', 'knowledge_audit.v2.maturity.managed'),
    (4.0, 5.0001, 'Optimizing', 'knowledge_audit.v2.maturity.optimizing'),
)


def _maturity_level_for_score(score):
    try:
        s = float(score)
    except (TypeError, ValueError):
        return ('Initial', 'knowledge_audit.v2.maturity.initial')
    for low, high, code, key in _MATURITY_LEVELS:
        if low <= s < high:
            return (code, key)
    return _MATURITY_LEVELS[-1][2:]


# Per-score color used by the scale legend and inline labels.
_SCORE_COLORS = {
    0: '#7a7a7a',
    1: '#c62828',
    2: '#ef6c00',
    3: '#f9a825',
    4: '#7cb342',
    5: '#2e7d32',
}


class KnowledgeAuditPageMixin:
    def _audit_t(self, key, default=None, **kwargs):
        return self.tr(f'knowledge_audit.{key}', default=default, **kwargs)

    def _tr_tab_name(self, tab_name):
        key = _TAB_KEY_BY_NAME.get(tab_name)
        return self._audit_t(key, default=tab_name) if key else tab_name

    def _tr_km_criticality(self, code):
        if not code:
            return '—'
        key = _KM_CRITICALITY_KEYS.get(code)
        return self._audit_t(key, default=code) if key else code

    def _tr_km_state(self, code):
        if not code:
            return '—'
        key = _KM_STATE_KEYS.get(code)
        return self._audit_t(key, default=code) if key else code

    def _tr_km_priority(self, code):
        if not code:
            return '—'
        key = _KM_PRIORITY_KEYS.get(code)
        return self._audit_t(key, default=code) if key else code

    def _tr_risk_type(self, code):
        if not code:
            return '—'
        key = _RISK_TYPE_KEYS.get(code)
        return self._audit_t(key, default=code) if key else code

    def _tr_risk_level(self, code):
        if not code:
            return '—'
        key = _RISK_LEVEL_KEYS.get(code)
        return self._audit_t(key, default=code) if key else code

    def _tr_risk_status(self, code):
        if not code:
            return '—'
        key = _RISK_STATUS_KEYS.get(code)
        return self._audit_t(key, default=code) if key else code

    def _tr_audit_priority(self, code):
        if not code:
            return code
        key = _AUDIT_PRIORITY_KEYS.get(code)
        return self._audit_t(key, default=code) if key else code

    def _build_knowledge_audit_page(self, frm):
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        page_header = create_page_header(
            header_row,
            'knowledge_audit.intro.title',
            'knowledge_audit.intro.subtitle',
            tr_func=self.tr,
        )
        page_header.grid(row=0, column=0, sticky='ew')

        page_help_btn = create_help_button(
            header_row,
            on_click=self._show_knowledge_audit_help_popup,
        )
        page_help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 12), pady=8)

        self.ka_notebook = ttk.Notebook(frm)
        self.ka_notebook.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))

        tab_names = get_allowed_tabs(self._current_user_role(), 'Knowledge Audit')
        if not tab_names:
            tab_names = ['Audit Inputs']

        self.ka_tab_ids = {}
        self.ka_tab_frames = {}
        self.ka_tab_built = {}
        for tab_name in tab_names:
            tab_frame = ttk.Frame(self.ka_notebook)
            tab_frame.grid_rowconfigure(0, weight=1)
            tab_frame.grid_columnconfigure(0, weight=1)
            self.ka_notebook.add(tab_frame, text=self._tr_tab_name(tab_name))
            tab_id = self.ka_notebook.tabs()[-1]
            self.ka_tab_ids[tab_name] = tab_id
            self.ka_tab_frames[tab_name] = tab_frame
            self.ka_tab_built[tab_name] = False

        default_tab = 'Audit Inputs' if 'Audit Inputs' in self.ka_tab_ids else (tab_names[0] if tab_names else None)
        if default_tab:
            self._ensure_ka_tab_built(default_tab)
            self.ka_notebook.select(self.ka_tab_ids[default_tab])

        self.ka_notebook.bind('<<NotebookTabChanged>>', self._on_ka_tab_changed)

    def _on_ka_tab_changed(self, _event=None):
        tab_name = self._select_allowed_tab(self.ka_notebook, self.ka_tab_ids, 'Knowledge Audit', 'Audit Inputs')
        if not tab_name:
            return
        self._ensure_ka_tab_built(tab_name)
        self._refresh_ka_tab(tab_name)

    def _ensure_ka_tab_built(self, tab_name):
        if self.ka_tab_built.get(tab_name):
            return
        frame = self.ka_tab_frames.get(tab_name)
        if frame is None:
            return
        if tab_name == 'Audit Inputs':
            self._build_audit_inputs_tab(frame)
        elif tab_name == 'Knowledge Map':
            self._build_knowledge_map_tab(frame)
        elif tab_name == 'Risk Register':
            self._build_risk_register_tab(frame)
        elif tab_name == 'Audit Questionnaire':
            self._build_audit_questionnaire_tab(frame)
        self.ka_tab_built[tab_name] = True

    def _refresh_ka_tab(self, tab_name):
        if tab_name == 'Audit Inputs':
            self.refresh_knowledge_audit()
        elif tab_name == 'Knowledge Map':
            self._refresh_knowledge_map()
        elif tab_name == 'Risk Register':
            self._refresh_risk_register()
        elif tab_name == 'Audit Questionnaire':
            self._refresh_audit_questionnaire_summary()

    def _build_audit_inputs_tab(self, frm):
        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        scroll = ScrollableFrame(frm)
        scroll.grid(row=0, column=0, sticky='nsew')
        scroll.content.grid_columnconfigure(0, weight=1)
        bind_mousewheel(scroll, scroll.canvas)
        bind_mousewheel(scroll.content, scroll.canvas)

        self.audit_scroll = scroll
        body = ttk.Frame(scroll.content, padding=(SPACING['lg'], SPACING['lg'], SPACING['lg'], SPACING['xl']))
        body.grid(row=0, column=0, sticky='nsew')
        body.grid_columnconfigure(0, weight=1)
        self.audit_body = body

        tab_heading = ttk.Frame(body)
        tab_heading.grid(row=0, column=0, sticky='ew', pady=(0, SECTION_GAP))
        ttk.Label(
            tab_heading,
            text=self._audit_t('audit_inputs.heading', default='Audit Inputs'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            tab_heading,
            on_click=lambda: self._show_knowledge_audit_tab_help_popup('audit_inputs'),
        ).pack(side='left')

        health_heading = ttk.Frame(body)
        health_heading.grid(row=1, column=0, sticky='ew', pady=(0, 4))
        ttk.Label(
            health_heading,
            text=self._audit_t('audit.health.label', default='Knowledge Health Score'),
            font=('Segoe UI', 11, 'bold'),
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            health_heading,
            on_click=lambda: self._show_knowledge_audit_section_help_popup('health_score'),
            size='tiny',
        ).pack(side='left')

        self.audit_health_container = ttk.Frame(body)
        self.audit_health_container.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))
        self.audit_health_container.grid_columnconfigure(0, weight=0)

        filters, _ = make_section(body, self._audit_t('filters.title', default='Audit Filters'))
        filters.grid(row=3, column=0, sticky='ew', pady=(0, SECTION_GAP))
        create_help_button(
            filters,
            on_click=lambda: self._show_knowledge_audit_section_help_popup('filters'),
            size='tiny',
        ).grid(row=0, column=1, sticky='e', padx=(6, 0))
        f = filters.content
        for c in range(8):
            f.grid_columnconfigure(c, weight=1 if c in (1,3,5,7) else 0)
        self.audit_scope_var = tk.StringVar(value='Global')
        self.audit_institution_var = tk.StringVar(value='All')
        self.audit_department_var = tk.StringVar(value='All')
        self.audit_type_var = tk.StringVar(value='All')
        ttk.Label(f, text=self._audit_t('filters.scope', default='Scope')).grid(row=0, column=0, sticky='w')
        ttk.Combobox(f, textvariable=self.audit_scope_var, values=['Global', 'Institution', 'Department'], state='readonly', width=16).grid(row=0, column=1, sticky='ew', padx=(6, 12))
        ttk.Label(f, text=self._audit_t('filters.institution', default='Institution')).grid(row=0, column=2, sticky='w')
        self.audit_institution_cb = ttk.Combobox(f, textvariable=self.audit_institution_var, values=['All'], state='readonly', width=18)
        self.audit_institution_cb.grid(row=0, column=3, sticky='ew', padx=(6, 12))
        ttk.Label(f, text=self._audit_t('filters.department', default='Department')).grid(row=0, column=4, sticky='w')
        self.audit_department_cb = ttk.Combobox(f, textvariable=self.audit_department_var, values=['All'], state='readonly', width=18)
        self.audit_department_cb.grid(row=0, column=5, sticky='ew', padx=(6, 12))
        ttk.Label(f, text=self._audit_t('filters.type', default='Type')).grid(row=0, column=6, sticky='w')
        ttk.Combobox(f, textvariable=self.audit_type_var, values=['All', 'Process', 'Decision Record', 'Knowledge Article'], state='readonly', width=16).grid(row=0, column=7, sticky='ew', padx=(6, 0))
        self.audit_refresh_btn = ttk.Button(f, text=self._audit_t('filters.refresh', default='Refresh'), command=self.refresh_knowledge_audit)
        self.audit_refresh_btn.grid(row=1, column=7, sticky='e', pady=(8, 0))

        self.audit_summary_vars = {
            'coverage': tk.StringVar(value='0'),
            'review': tk.StringVar(value='0'),
            'dependency': tk.StringVar(value='0'),
            'search': tk.StringVar(value='0'),
            'governance': tk.StringVar(value='0'),
        }
        summary, _ = make_section(body, self._audit_t('summary.title', default='Knowledge Audit Summary'))
        summary.grid(row=4, column=0, sticky='ew', pady=(0, SECTION_GAP))
        create_help_button(
            summary,
            on_click=lambda: self._show_knowledge_audit_section_help_popup('summary_cards'),
            size='tiny',
        ).grid(row=0, column=1, sticky='e', padx=(6, 0))
        cards = ttk.Frame(summary.content)
        cards.grid(row=0, column=0, sticky='ew')
        for i in range(5):
            cards.grid_columnconfigure(i, weight=1)
        self.audit_summary_cards = []
        specs = [
            (self._audit_t('card.coverage.title', default='Coverage Gaps'), 'coverage', self._audit_t('card.coverage.subtitle', default='Missing Knowledge Article/Decision Record links')),
            (self._audit_t('card.review.title', default='Overdue Reviews'), 'review', self._audit_t('card.review.subtitle', default='Freshness and review ownership risk')),
            (self._audit_t('card.dependency.title', default='Dependency Risks'), 'dependency', self._audit_t('card.dependency.subtitle', default='Actor concentration and bottlenecks')),
            (self._audit_t('card.search.title', default='Search-Supply Gaps'), 'search', self._audit_t('card.search.subtitle', default='Unserved or unresolved search demand')),
            (self._audit_t('card.governance.title', default='Governance Integrity'), 'governance', self._audit_t('card.governance.subtitle', default='Metadata/workflow consistency issues')),
        ]
        for i, (title, key, sub) in enumerate(specs):
            card = make_card(cards, title=title, value=self.audit_summary_vars[key], style='warning')
            card.grid(row=0, column=i, sticky='nsew', padx=(0 if i == 0 else CARD_GAP, 0))
            ttk.Label(card, text=sub, style='Muted.TLabel', wraplength=190).grid(row=2, column=0, sticky='w', padx=SPACING['md'], pady=(0, SPACING['md']))
            self.audit_summary_cards.append(card)

        self.audit_empty_state_lbl = ttk.Label(
            body,
            text=self._audit_t(
                'empty.audit_inputs',
                default='No audit signals detected yet. As you capture knowledge assets and run searches, audit signals will appear here automatically.',
            ),
            font=("Segoe UI", 10),
            anchor="w",
            wraplength=900,
            foreground="gray",
            padding=(0, 0, 0, 12),
        )
        self.audit_empty_state_lbl.grid(row=5, column=0, sticky='ew', pady=(0, SECTION_GAP))
        self.audit_empty_state_lbl.grid_remove()

        # Full-bleed empty state shown when there is literally no source data
        # (no processes, no knowledge assets, no actors). Renders centered in
        # place of the summary cards / sections.
        self.audit_full_empty_state = create_empty_state(
            body,
            icon='🔍',
            title_key='knowledge_audit.v2.empty.audit_inputs.title',
            body_key='knowledge_audit.v2.empty.audit_inputs.body',
            tr_func=self.tr,
        )

        self.audit_sections = {}
        self.audit_groups = {}

        group_specs = [
            (
                'group.coverage_gaps', 'Coverage & Gaps', 'coverage_gaps',
                [
                    ('section.coverage', 'Coverage Gaps', None),
                    ('section.dependency', 'Dependency Risk', 'dependency_risk'),
                ],
            ),
            (
                'group.search_retrieval', 'Search & Retrieval', 'search_retrieval',
                [
                    ('section.search', 'Search Demand vs Knowledge Supply', None),
                ],
            ),
            (
                'group.governance_quality', 'Governance & Quality', 'governance_quality',
                [
                    ('section.review', 'Review Gaps', None),
                    ('section.governance', 'Governance Gaps', None),
                    ('section.promoted_feedback', 'Promoted Feedback Inputs', 'promoted_feedback'),
                ],
            ),
        ]
        for g_idx, (group_key, group_default, group_help_slug, child_sections) in enumerate(group_specs):
            group_card = create_card(
                body,
                style='default',
            )
            group_card.grid(row=6 + g_idx, column=0, sticky='ew', pady=(0, SECTION_GAP))
            group_card.grid_columnconfigure(0, weight=1)
            self.audit_groups[group_key] = group_card

            group_header = ttk.Frame(group_card)
            group_header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['sm']))
            ttk.Label(
                group_header,
                text=self._audit_t(group_key, default=group_default),
                font=('Segoe UI', 11, 'bold'),
            ).pack(side='left', padx=(0, 6))
            create_help_button(
                group_header,
                on_click=lambda slug=group_help_slug: self._show_knowledge_audit_section_help_popup(slug),
                size='tiny',
            ).pack(side='left')

            for s_idx, (s_key, s_default, sub_help_slug) in enumerate(child_sections):
                section_name = self._audit_t(s_key, default=s_default)
                sec, _ = make_section(group_card, section_name)
                sec.grid(row=s_idx + 1, column=0, sticky='ew', pady=(0, SECTION_GAP if s_idx < len(child_sections) - 1 else 0))
                sec.content.grid_columnconfigure(0, weight=1)
                self.audit_sections[section_name] = sec
                if sub_help_slug:
                    create_help_button(
                        sec,
                        on_click=lambda slug=sub_help_slug: self._show_knowledge_audit_section_help_popup(slug),
                        size='tiny',
                    ).grid(row=0, column=1, sticky='e', padx=(6, 0))

        self.audit_recommendations_section, _ = make_section(
            body, self._audit_t('section.recommendations', default='Recommendations'),
        )
        self.audit_recommendations_section.grid(row=6 + len(group_specs), column=0, sticky='ew', pady=(0, SECTION_GAP))
        create_help_button(
            self.audit_recommendations_section,
            on_click=lambda: self._show_knowledge_audit_section_help_popup('recommendations'),
            size='tiny',
        ).grid(row=0, column=1, sticky='e', padx=(6, 0))
        self.audit_recommendations_section.content.grid_columnconfigure(0, weight=1)
        self.audit_recommendations_container = ttk.Frame(self.audit_recommendations_section.content)
        self.audit_recommendations_container.grid(row=0, column=0, sticky='ew')
        self.audit_recommendations_container.grid_columnconfigure(0, weight=1)
        self.audit_recommendations_empty_lbl = ttk.Label(
            self.audit_recommendations_section.content,
            text=self._audit_t('audit.recommendations.empty', default='No recommendations — your knowledge audit is in good shape.'),
            font=('Segoe UI', 10),
            foreground='gray',
        )
        self.audit_recommendations_empty_lbl.grid(row=1, column=0, sticky='w')
        self.audit_recommendations_empty_lbl.grid_remove()

        self.audit_coverage_tree = self._build_audit_table(self.audit_sections[self._audit_t('section.coverage', default='Coverage Gaps')].content,
            ('pid', 'process', 'department', 'has_ka', 'has_adr', 'status'),
            {'pid':'PID','process':'Process','department':'Department','has_ka':'Has Knowledge Article','has_adr':'Has Decision Record','status':'Coverage Status'})
        self.audit_review_tree = self._build_audit_table(self.audit_sections[self._audit_t('section.review', default='Review Gaps')].content,
            ('type','id','title','owner','validator','next_review','gap'),
            {'type':'Type','id':'ID','title':'Title','owner':'Owner','validator':'Validator','next_review':'Next Review Date','gap':'Gap Type'})
        self.audit_dependency_tree = self._build_audit_table(self.audit_sections[self._audit_t('section.dependency', default='Dependency Risk')].content,
            ('actor','process_count','task_count','in','out','risk'),
            {'actor':'Actor','process_count':'Process Count','task_count':'Task Count','in':'Handoffs In','out':'Handoffs Out','risk':'Risk Note'})
        self.audit_search_tree = self._build_audit_table(self.audit_sections[self._audit_t('section.search', default='Search Demand vs Knowledge Supply')].content,
            ('query','count','success','matches','signal'),
            {'query':'Query','count':'Search Count','success':'Success Rate','matches':'Matching Assets','signal':'Gap Signal'})
        self.audit_governance_tree = self._build_audit_table(self.audit_sections[self._audit_t('section.governance', default='Governance Gaps')].content,
            ('type','id','title','status','gap','age','assigned'),
            {'type':'Type','id':'ID','title':'Title','status':'Status','gap':'Gap Type','age':'Age','assigned':'Assigned To'},
            col_widths={'type': 110, 'id': 60, 'title': 240, 'status': 120, 'gap': 280, 'age': 100, 'assigned': 180},
            col_minwidths={'type': 110, 'id': 60, 'title': 200, 'status': 120, 'gap': 280, 'age': 100, 'assigned': 180})
        self.audit_promoted_feedback_tree = self._build_audit_table(self.audit_sections[self._audit_t('section.promoted_feedback', default='Promoted Feedback Inputs')].content,
            ('feedback_id', 'category', 'title', 'promotion_status', 'disposition', 'assigned_to', 'rationale', 'created', 'updated'),
            {'feedback_id': 'Feedback ID', 'category': 'Category', 'title': 'Title', 'promotion_status': 'Promotion Status', 'disposition': 'Audit Disposition', 'assigned_to': 'Owner', 'rationale': 'Rationale', 'created': 'Created', 'updated': 'Updated'},
            col_widths={'feedback_id': 100, 'category': 120, 'title': 220, 'promotion_status': 160, 'disposition': 160, 'assigned_to': 150, 'rationale': 240, 'created': 140, 'updated': 140},
            col_minwidths={'feedback_id': 100, 'category': 120, 'title': 200, 'promotion_status': 160, 'disposition': 160, 'assigned_to': 150, 'rationale': 200, 'created': 140, 'updated': 140})

        self._build_knowledge_audit_actions()

        self.audit_summary_section_map = {
            'coverage': self._audit_t('section.coverage', default='Coverage Gaps'),
            'review': self._audit_t('section.review', default='Review Gaps'),
            'dependency': self._audit_t('section.dependency', default='Dependency Risk'),
            'search': self._audit_t('section.search', default='Search Demand vs Knowledge Supply'),
            'governance': self._audit_t('section.governance', default='Governance Gaps'),
            'promoted': self._audit_t('section.promoted_feedback', default='Promoted Feedback Inputs'),
        }
        for idx, card in enumerate(self.audit_summary_cards):
            key = specs[idx][1]
            card.bind('<Button-1>', lambda _e, k=key: self._scroll_audit_section_from_summary(k), add='+')
            for child in card.winfo_children():
                child.bind('<Button-1>', lambda _e, k=key: self._scroll_audit_section_from_summary(k), add='+')

        self.audit_status_var = tk.StringVar(value='All')
        ttk.Label(f, text=self._audit_t('filters.status', default='Status')).grid(row=1, column=0, sticky='w', pady=(8, 0))
        ttk.Combobox(
            f,
            textvariable=self.audit_status_var,
            values=['All', 'Draft', 'Under Review', 'Published', 'Retired'],
            state='readonly',
            width=16,
        ).grid(row=1, column=1, sticky='ew', padx=(6, 12), pady=(8, 0))

        for var in (self.audit_scope_var, self.audit_institution_var, self.audit_department_var, self.audit_type_var, self.audit_status_var):
            var.trace_add('write', lambda *_: self.refresh_knowledge_audit())

        # Framework alignment footer (Audit Inputs)
        self.audit_framework_footer_lbl = ttk.Label(
            body,
            text=self.tr(
                'knowledge_audit.v2.framework_note.audit_inputs',
                default=(
                    'Framework alignment: ISO 30401 §9.1 (monitoring, measurement, analysis, evaluation); '
                    'EFQM Results criterion; Annex B (Knowledge Audit Toolkit).'
                ),
            ),
            font=('Segoe UI', 9),
            foreground='gray',
            wraplength=900,
            justify='left',
        )
        self.audit_framework_footer_lbl.grid(
            row=7 + len(group_specs), column=0, sticky='w', pady=(SECTION_GAP, 0),
        )

    def _build_knowledge_audit_actions(self):
        self.audit_coverage_tree.bind('<Double-1>', lambda _e: self._audit_open_selected_process(), add='+')
        self.audit_review_tree.bind('<Double-1>', lambda _e: self._audit_open_review_item(), add='+')
        self.audit_governance_tree.bind('<Double-1>', lambda _e: self._audit_open_governance_item(), add='+')

        coverage_actions = ttk.Frame(self.audit_sections[self._audit_t('section.coverage', default='Coverage Gaps')].content)
        coverage_actions.grid(row=1, column=0, sticky='e', pady=(8, 0))
        ttk.Button(coverage_actions, text=self._audit_t('action.open_process', default='Open Process'), command=self._audit_open_selected_process).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(coverage_actions, text=self._audit_t('action.create_ka', default='Create Knowledge Article'), command=lambda: self._audit_create_asset_from_coverage('KA')).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(coverage_actions, text=self._audit_t('action.create_adr', default='Create Decision Record'), command=lambda: self._audit_create_asset_from_coverage('ADR')).grid(row=0, column=2)

        review_actions = ttk.Frame(self.audit_sections[self._audit_t('section.review', default='Review Gaps')].content)
        review_actions.grid(row=1, column=0, sticky='e', pady=(8, 0))
        ttk.Button(review_actions, text=self._audit_t('action.open_item', default='Open Item'), command=self._audit_open_review_item).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(review_actions, text=self._audit_t('action.open_review_calendar', default='Open Review Calendar'), command=lambda: self.show_governance('Review Calendar')).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(review_actions, text=self._audit_t('action.open_governance', default='Open Governance'), command=lambda: self.show_governance('Validation Queue')).grid(row=0, column=2)

        search_actions = ttk.Frame(self.audit_sections[self._audit_t('section.search', default='Search Demand vs Knowledge Supply')].content)
        search_actions.grid(row=1, column=0, sticky='e', pady=(8, 0))
        ttk.Button(search_actions, text=self._audit_t('action.create_ka_from_query', default='Create Knowledge Article from query'), command=self._audit_create_ka_from_query).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(search_actions, text=self._audit_t('action.open_search', default='Open Search'), command=lambda: self.show_page('Search')).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(search_actions, text=self._audit_t('action.open_strategy', default='Open Strategy'), command=lambda: self.show_page('Strategy')).grid(row=0, column=2, padx=(0, 6))

        gov_actions = ttk.Frame(self.audit_sections[self._audit_t('section.governance', default='Governance Gaps')].content)
        gov_actions.grid(row=1, column=0, sticky='e', pady=(8, 0))
        ttk.Button(gov_actions, text=self._audit_t('action.open_item', default='Open Item'), command=self._audit_open_governance_item).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(gov_actions, text=self._audit_t('action.open_validation_queue', default='Open Validation Queue'), command=lambda: self.show_governance('Validation Queue')).grid(row=0, column=1, padx=(0, 6))
        ttk.Button(gov_actions, text=self._audit_t('action.open_admin', default='Open Admin'), command=lambda: self.show_admin('Audit Log')).grid(row=0, column=2)

    def _scroll_audit_section_from_summary(self, key):
        section_name = self.audit_summary_section_map.get(key)
        section = (self.audit_sections or {}).get(section_name)
        if not section or not hasattr(self, 'audit_scroll'):
            return
        self.audit_scroll.update_idletasks()
        section_y = 0
        cur = section
        scroll_content = self.audit_scroll.content
        while cur is not None and cur is not scroll_content:
            section_y += cur.winfo_y()
            cur = cur.master
        content_h = max(1, scroll_content.winfo_height())
        self.audit_scroll.canvas.yview_moveto(max(0.0, min(1.0, section_y / content_h)))

    def _audit_selected_values(self, tree):
        selected = tree.selection()
        if not selected:
            return None
        values = tree.item(selected[0], 'values')
        return tuple(values) if values else None

    def _audit_open_selected_process(self):
        values = self._audit_selected_values(self.audit_coverage_tree)
        if not values:
            return
        try:
            pid = int(values[0])
        except (TypeError, ValueError):
            return
        self._process_wizard_open_process_form(pid)

    def _audit_create_asset_from_coverage(self, asset_type):
        values = self._audit_selected_values(self.audit_coverage_tree)
        if not values:
            return
        try:
            pid = int(values[0])
        except (TypeError, ValueError):
            return
        self.show_model('Knowledge Assets')
        self.new_adr()
        self.ka_asset_type_var.set('ADR' if asset_type == 'ADR' else 'KA')
        self._render_asset_content_editor()
        self.ka_process_var.set(str(pid))

    def _audit_open_review_item(self):
        values = self._audit_selected_values(self.audit_review_tree)
        if not values:
            return
        item_type, item_id = values[0], values[1]
        try:
            item_id = int(item_id)
        except (TypeError, ValueError):
            return
        if item_type == 'Process':
            self._process_wizard_open_process_form(item_id)
            return
        self.show_model('Knowledge Assets')
        self.refresh_knowledge_assets_list()
        self.open_knowledge_asset(item_id)

    def _audit_create_ka_from_query(self):
        values = self._audit_selected_values(self.audit_search_tree)
        if not values:
            return
        query = (values[0] or '').strip()
        if not query:
            return
        self.show_model('Knowledge Assets')
        self.new_adr()
        self.ka_asset_type_var.set('KA')
        self._render_asset_content_editor()
        self.ka_title_var.set(self._audit_t('audit.ka_from_search', default='Knowledge Article from search: {query}', query=query[:80]))

    def _audit_open_governance_item(self):
        values = self._audit_selected_values(self.audit_governance_tree)
        if not values:
            return
        item_type, item_id = values[0], values[1]
        try:
            item_id = int(item_id)
        except (TypeError, ValueError):
            return
        if item_type == 'Process':
            self._process_wizard_open_process_form(item_id)
            return
        self.show_model('Knowledge Assets')
        self.refresh_knowledge_assets_list()
        self.open_knowledge_asset(item_id)

    def _audit_run_recommendation_action(self, code):
        if code == 'review_calendar':
            self.show_governance('Review Calendar')
        elif code == 'validation_queue':
            self.show_governance('Validation Queue')
        elif code == 'insights':
            self.show_insights('Analysis')
        elif code == 'search':
            self.show_page('Search')
        elif code == 'knowledge_assets':
            self.show_model('Knowledge Assets')
        elif code == 'process_form':
            self.show_model('Process Form')
        elif code == 'admin_governance':
            self.show_admin('Audit Log')

    def _build_audit_table(self, parent, cols, headings, col_widths=None, col_minwidths=None):
        wrap = ttk.Frame(parent)
        wrap.grid(row=0, column=0, sticky='nsew')
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        tv = ttk.Treeview(wrap, columns=cols, show='headings', height=8, selectmode='browse')
        col_widths = col_widths or {}
        col_minwidths = col_minwidths or {}
        for col in cols:
            tv.heading(col, text=headings.get(col, col))
            default_w = 240 if col in ('process', 'title', 'recommendation', 'query', 'risk', 'signal') else 130
            width = col_widths.get(col, default_w)
            minwidth = col_minwidths.get(col, width)
            tv.column(col, width=width, minwidth=minwidth, anchor='w', stretch=False)
        tv.grid(row=0, column=0, sticky='nsew')
        y = ttk.Scrollbar(wrap, orient='vertical', command=tv.yview)
        y.grid(row=0, column=1, sticky='ns')
        tv.configure(yscrollcommand=y.set)
        x = ttk.Scrollbar(wrap, orient='horizontal', command=tv.xview)
        x.grid(row=1, column=0, sticky='ew')
        tv.configure(xscrollcommand=x.set)
        return tv

    def _audit_insert_rows(self, tree, rows):
        tree.delete(*tree.get_children())
        for idx, row in enumerate(rows):
            iid = str(idx + 1)
            tree.insert('', 'end', iid=iid, values=row)

    def _actor_names(self):
        c = get_connection().cursor()
        rows = c.execute('SELECT id, name FROM actors').fetchall()
        return {int(r[0]): (r[1] or self._audit_t('audit.actor_fallback', default='Actor #{id}', id=r[0])) for r in rows}

    def _render_audit_health_score(self, score):
        container = getattr(self, 'audit_health_container', None)
        if container is None:
            return
        for child in container.winfo_children():
            child.destroy()
        if score is None:
            return
        try:
            import ttkbootstrap as _tb
        except Exception:
            _tb = None
        if score >= 80:
            color = 'success'
            status_text = self.tr('knowledge_audit.v2.health.healthy', default='Healthy')
            icon = '💚'
            status_fg = '#2e7d32'
        elif score >= 60:
            color = 'warning'
            status_text = self.tr('knowledge_audit.v2.health.needs_work', default='Needs work')
            icon = '🧡'
            status_fg = '#b76e00'
        else:
            color = 'danger'
            status_text = self.tr('knowledge_audit.v2.health.critical', default='Critical')
            icon = '❤️'
            status_fg = '#c62828'

        card = ttk.Frame(container, width=300, height=150)
        card.pack_propagate(False)
        card.pack(side='left')

        if _tb is not None:
            accent = _tb.Frame(card, bootstyle=color, width=4)
        else:
            accent = ttk.Frame(card, width=4)
        accent.pack(side='left', fill='y')

        content = ttk.Frame(card, padding=(12, 10))
        content.pack(side='left', fill='both', expand=True)

        icon_lbl_kwargs = {'text': icon, 'font': ('Segoe UI', 28)}
        if _tb is not None:
            icon_lbl = _tb.Label(content, bootstyle=color, **icon_lbl_kwargs)
        else:
            icon_lbl = ttk.Label(content, **icon_lbl_kwargs)
        icon_lbl.pack(side='left', padx=(0, 12))

        text_area = ttk.Frame(content)
        text_area.pack(side='left', fill='both', expand=True)

        value_kwargs = {
            'text': f'{int(round(score))}%',
            'font': ('Segoe UI', 22, 'bold'),
        }
        if _tb is not None:
            value_lbl = _tb.Label(text_area, bootstyle=color, **value_kwargs)
        else:
            value_lbl = ttk.Label(text_area, **value_kwargs)
        value_lbl.pack(anchor='w')

        ttk.Label(
            text_area,
            text=self._audit_t('audit.health.label', default='Knowledge Health Score'),
            font=('Segoe UI', 9),
            foreground='gray',
        ).pack(anchor='w', pady=(2, 0))

        ttk.Label(
            text_area,
            text=status_text,
            font=('Segoe UI', 10, 'bold'),
            foreground=status_fg,
        ).pack(anchor='w', pady=(2, 0))

    def _render_audit_recommendations(self, recos):
        container = getattr(self, 'audit_recommendations_container', None)
        empty_lbl = getattr(self, 'audit_recommendations_empty_lbl', None)
        if container is None:
            return
        for child in container.winfo_children():
            child.destroy()
        if not recos:
            if empty_lbl is not None:
                empty_lbl.grid()
            return
        if empty_lbl is not None:
            empty_lbl.grid_remove()
        for idx, reco in enumerate(recos):
            banner = create_info_banner(
                container,
                f"[{reco['priority']}] {reco['message']}",
                level=reco.get('level', 'info'),
            )
            banner.grid(row=idx, column=0, sticky='ew', pady=(0, 6))
            action_label = reco.get('action_label')
            code = reco.get('code')
            if action_label and code:
                import ttkbootstrap as _tb
                _tb.Button(
                    banner,
                    text=action_label,
                    bootstyle=reco.get('level', 'info'),
                    command=lambda c=code: self._audit_run_recommendation_action(c),
                ).pack(side='right', padx=(8, 0))

    def _audit_filtered_items(self):
        scope = getattr(self, 'audit_scope_var', tk.StringVar(value='Global')).get()
        inst = getattr(self, 'audit_institution_var', tk.StringVar(value='All')).get()
        dept = getattr(self, 'audit_department_var', tk.StringVar(value='All')).get()
        type_filter = getattr(self, 'audit_type_var', tk.StringVar(value='All')).get()
        status_filter = getattr(self, 'audit_status_var', tk.StringVar(value='All')).get()
        procs = get_process_catalog()
        assets = get_knowledge_assets_catalog()

        process_meta = {int(proc['id']): (get_process_by_id(proc['id']) or {}) for proc in procs}

        if scope in ('Institution', 'Department'):
            procs = [
                proc for proc in procs
                if inst == 'All' or process_meta.get(int(proc['id']), {}).get('institution') == inst
            ]
            if scope == 'Department':
                procs = [
                    proc for proc in procs
                    if dept == 'All' or process_meta.get(int(proc['id']), {}).get('department') == dept
                ]

        allowed_process_ids = {int(proc['id']) for proc in procs}
        if scope in ('Institution', 'Department'):
            assets = [asset for asset in assets if not asset.get('process_id') or int(asset.get('process_id')) in allowed_process_ids]

        type_filter_code = {'Decision Record': 'ADR', 'Knowledge Article': 'KA'}.get(type_filter, type_filter)
        if type_filter_code == 'Process':
            assets = []
        elif type_filter_code in ('ADR', 'KA'):
            procs = []
            assets = [asset for asset in assets if (asset.get('asset_type') or '').upper() == type_filter_code]

        if status_filter != 'All':
            procs = [proc for proc in procs if normalize_status(proc.get('status')) == status_filter]
            assets = [asset for asset in assets if normalize_status(asset.get('status')) == status_filter]

        return procs, assets

    def refresh_knowledge_audit(self):
        if not hasattr(self, 'audit_body'):
            return
        role = self._current_user_role()
        if role == ROLES['VIEWER']:
            read_only_label = self._audit_t('audit.viewer.read_only', default='Read-only')
            viewer_msg = self._audit_t('audit.viewer.message', default='Knowledge Audit is restricted for Viewer role')
            for tree in (self.audit_coverage_tree, self.audit_review_tree, self.audit_dependency_tree, self.audit_search_tree, self.audit_governance_tree, self.audit_promoted_feedback_tree):
                col_count = len(tree['columns'])
                row = [''] * col_count
                row[0] = read_only_label
                if col_count > 1:
                    row[1] = viewer_msg
                self._audit_insert_rows(tree, [tuple(row)])
            self._render_audit_recommendations([])
            self._render_audit_health_score(None)
            return

        actors = self._actor_names()
        procs, assets = self._audit_filtered_items()
        c = get_connection().cursor()

        all_procs = get_process_catalog()
        institutions = ['All'] + sorted({(get_process_by_id(p['id']) or {}).get('institution') for p in all_procs if (get_process_by_id(p['id']) or {}).get('institution')})
        departments = ['All'] + sorted({(get_process_by_id(p['id']) or {}).get('department') for p in all_procs if (get_process_by_id(p['id']) or {}).get('department')})
        self.audit_institution_cb.configure(values=institutions)
        self.audit_department_cb.configure(values=departments)
        if self.audit_institution_var.get() not in institutions:
            self.audit_institution_var.set('All')
        if self.audit_department_var.get() not in departments:
            self.audit_department_var.set('All')

        published = [p for p in procs if normalize_status(p.get('status')) == 'Published']
        linked_assets = defaultdict(list)
        for a in assets:
            pid = a.get('process_id')
            if pid:
                linked_assets[int(pid)].append(a)
        yes_label = self._audit_t('audit.yes', default='Yes')
        no_label = self._audit_t('audit.no', default='No')
        coverage_rows = []
        coverage_gap_count = 0
        for p in published:
            pid = int(p['id'])
            linked = linked_assets.get(pid, [])
            has_ka = any((a.get('asset_type') or '').upper() == 'KA' for a in linked)
            has_adr = any((a.get('asset_type') or '').upper() == 'ADR' for a in linked)
            if has_ka and has_adr:
                status = self._audit_t('audit.coverage_status.good', default='Good')
            elif has_ka or has_adr:
                status = self._audit_t('audit.coverage_status.partial', default='Partial')
                coverage_gap_count += 1
            else:
                status = self._audit_t('audit.coverage_status.missing', default='Missing')
                coverage_gap_count += 1
            meta = get_process_by_id(pid) or {}
            coverage_rows.append((pid, p.get('name', ''), meta.get('department') or '—', yes_label if has_ka else no_label, yes_label if has_adr else no_label, status))

        today = date.today().isoformat()
        in30 = (date.today() + timedelta(days=30)).isoformat()
        review_rows = []
        overdue = missing_sched = missing_validator = due_soon = 0
        gap_overdue = self._audit_t('audit.review_gap.overdue_review', default='Overdue review')
        gap_missing_sched = self._audit_t('audit.review_gap.missing_schedule', default='Missing review schedule')
        gap_due_soon = self._audit_t('audit.review_gap.due_soon', default='Due in next 30 days')
        gap_missing_validator = self._audit_t('audit.review_gap.missing_validator', default='Missing validator')
        item_process = self._audit_t('audit.item_type.process', default='Process')
        item_asset = self._audit_t('audit.item_type.asset', default='Asset')
        for p in published:
            meta = get_process_by_id(p['id']) or {}
            nrd = meta.get('next_review_date') or ''
            validator = meta.get('validator_actor_id')
            gap = None
            if nrd and nrd < today:
                gap = gap_overdue; overdue += 1
            elif not nrd:
                gap = gap_missing_sched; missing_sched += 1
            elif nrd <= in30:
                gap = gap_due_soon; due_soon += 1
            if not validator:
                missing_validator += 1
                gap = gap or gap_missing_validator
            if gap:
                review_rows.append((item_process, p['id'], p.get('name', ''), actors.get(meta.get('owner_actor_id'), '—'), actors.get(validator, '—'), nrd or '—', gap))
        pub_assets = [a for a in assets if normalize_status(a.get('status')) == 'Published']
        for a in pub_assets:
            nrd = a.get('next_review_date') or ''
            validator = a.get('validator_actor_id')
            gap = None
            if nrd and nrd < today:
                gap = gap_overdue; overdue += 1
            elif not nrd:
                gap = gap_missing_sched; missing_sched += 1
            elif nrd <= in30:
                gap = gap_due_soon; due_soon += 1
            if not validator:
                missing_validator += 1
                gap = gap or gap_missing_validator
            if gap:
                review_rows.append((a.get('asset_type') or item_asset, a['id'], a.get('title', ''), actors.get(a.get('owner_actor_id'), '—'), actors.get(validator, '—'), nrd or '—', gap))

        task_rows = c.execute('SELECT process_id, actor_id FROM tasks ORDER BY id').fetchall()
        actor_proc = defaultdict(set)
        actor_task = Counter()
        proc_actor = defaultdict(list)
        for pid, aid in task_rows:
            if not aid:
                continue
            actor_proc[aid].add(pid)
            actor_task[aid] += 1
            proc_actor[pid].append(aid)
        inter = get_global_interactions()
        in_counts = Counter()
        out_counts = Counter()
        for row in inter:
            in_counts[row['to']] += int(row.get('weight') or 0)
            out_counts[row['from']] += int(row.get('weight') or 0)
        dep_rows = []
        single_point_label = self.tr('knowledge_audit.v2.dependency.note.single_point', default='Single-point candidate')
        monitor_load_label = self.tr('knowledge_audit.v2.dependency.note.monitor', default='Monitor load')
        for aid, tcount in actor_task.most_common(20):
            name = actors.get(aid, self._audit_t('audit.actor_fallback', default='Actor #{id}', id=aid))
            dominated = sum(1 for plist in proc_actor.values() if plist and Counter(plist).most_common(1)[0][0] == aid and Counter(plist).most_common(1)[0][1] / len(plist) >= 0.7)
            note = single_point_label if dominated >= 2 or len(actor_proc[aid]) >= 5 else monitor_load_label
            dep_rows.append((name, len(actor_proc[aid]), tcount, in_counts.get(name, 0), out_counts.get(name, 0), note))
        dependency_count = sum(1 for r in dep_rows if r[-1] == single_point_label)

        sf = c.execute("SELECT query, COUNT(*) as cnt, SUM(CASE WHEN solved=1 THEN 1 ELSE 0 END) FROM search_feedback GROUP BY query ORDER BY cnt DESC LIMIT 30").fetchall()
        search_rows = []
        unsolved_topics = 0
        sig_unserved = self._audit_t('audit.search_signal.unserved', default='Unserved topic')
        sig_repeated = self._audit_t('audit.search_signal.repeated_unsolved', default='Repeated unsolved')
        sig_low_help = self._audit_t('audit.search_signal.low_helpfulness_risk', default='Low helpfulness risk')
        sig_monitor = self._audit_t('audit.search_signal.monitor', default='Monitor')
        for q, cnt, solved in sf:
            if not q:
                continue
            matches = search_knowledge_assets(q, limit=10)
            success = (float(solved or 0) / float(cnt or 1)) * 100.0
            if len(matches) == 0 and cnt >= 2:
                signal = sig_unserved
                unsolved_topics += 1
            elif success < 40 and cnt >= 2:
                signal = sig_repeated
                unsolved_topics += 1
            elif success < 60:
                signal = sig_low_help
            else:
                signal = sig_monitor
            search_rows.append((q, cnt, f'{success:.1f}%', len(matches), signal))

        ka_feedback_rows = c.execute(
            """
            SELECT kf.asset_id, COUNT(*) AS cnt, SUM(CASE WHEN kf.helpful=1 THEN 1 ELSE 0 END) AS helpful,
                   COALESCE(ka.title, 'Untitled KA')
              FROM ka_feedback kf
              LEFT JOIN knowledge_assets ka ON ka.id = kf.asset_id
             GROUP BY kf.asset_id, ka.title
             ORDER BY cnt DESC
             LIMIT 20
            """
        ).fetchall()
        low_help_assets = 0
        low_help_asset_label = self._audit_t('audit.search_signal.low_helpfulness_asset', default='Low helpfulness asset')
        for aid, cnt, helpful, title in ka_feedback_rows:
            if not aid or (cnt or 0) < 2:
                continue
            helpful_rate = (float(helpful or 0) / float(cnt or 1)) * 100.0
            if helpful_rate < 60.0:
                low_help_assets += 1
                display_title = title if title and title != 'Untitled Knowledge Article' else self._audit_t('audit.untitled_ka', default='Untitled Knowledge Article')
                ka_label = self._audit_t('audit.ka_with_title', default='Knowledge Article #{aid}: {title}', aid=aid, title=display_title)
                search_rows.append((ka_label, cnt, f'{helpful_rate:.1f}%', 1, low_help_asset_label))

        retrieval_rows = c.execute(
            """
            SELECT COALESCE(NULLIF(query,''), '(unknown topic)') AS topic,
                   COUNT(*) AS cnt,
                   AVG(COALESCE(seconds_to_open, 0)) AS avg_sec
              FROM retrieval_metrics
             GROUP BY topic
             ORDER BY cnt DESC
             LIMIT 25
            """
        ).fetchall()
        slow_topics = 0
        unknown_topic = self._audit_t('audit.unknown_topic', default='(unknown topic)')
        for topic, cnt, avg_sec in retrieval_rows:
            if (cnt or 0) < 2 or (avg_sec or 0) < 30:
                continue
            slow_topics += 1
            is_unknown = topic == '(unknown topic)'
            display_topic = unknown_topic if is_unknown else topic
            match_count = 0 if is_unknown else len(search_knowledge_assets(topic, limit=10))
            slow_signal = self._audit_t('audit.search_signal.slow_retrieval', default='Slow retrieval ({avg_sec} avg)', avg_sec=f'{avg_sec:.1f}s')
            search_rows.append((display_topic, cnt, '—', match_count, slow_signal))

        gov_rows = []
        stale_drafts = stuck_reviews = meta_issues = 0
        promoted_feedback_rows = []

        def _table_columns(table_name):
            rows = c.execute(f"PRAGMA table_info({table_name})").fetchall()
            return {r[1] for r in rows}

        proc_cols = _table_columns('processes')
        proc_age_col = 'created_at' if 'created_at' in proc_cols else ('approved_at' if 'approved_at' in proc_cols else None)
        proc_age_expr = proc_age_col if proc_age_col else "NULL"
        proc_rows = c.execute(
            f"SELECT id,name,status,owner_actor_id,validator_actor_id,effective_date,{proc_age_expr} FROM processes"
        ).fetchall()
        gov_stale_draft = self._audit_t('audit.governance_gap.stale_draft', default='Stale draft (>30d)')
        gov_stuck_review = self._audit_t('audit.governance_gap.stuck_review', default='Stuck under review (>14d)')
        gov_missing_eff = self._audit_t('audit.governance_gap.missing_effective_date', default='Published missing effective date')
        gov_orphan = self._audit_t('audit.governance_gap.orphan_metadata', default='Orphaned owner/validator metadata')
        gov_invalid_link = self._audit_t('audit.governance_gap.invalid_link', default='Invalid linked process reference')
        for pid, name, status, owner, validator, eff, created in proc_rows:
            s = normalize_status(status)
            s_display = self.tr_status(s) if s else s
            age = '—'
            age_days = None
            if created:
                try:
                    age_days = (datetime.utcnow() - datetime.fromisoformat(created)).days
                    if age_days == 1:
                        age = self._audit_t('audit.age_day_one', default='1 day')
                    else:
                        age = self._audit_t('audit.age_days_n', default='{days} days', days=age_days)
                except Exception:
                    age_days = None
                    age = '—'
            if s == 'Draft' and age_days is not None and age_days > 30:
                stale_drafts += 1
                gov_rows.append((item_process, pid, name, s_display, gov_stale_draft, age, actors.get(owner, '—')))
            if s == 'Under Review' and age_days is not None and age_days > 14:
                stuck_reviews += 1
                gov_rows.append((item_process, pid, name, s_display, gov_stuck_review, age, actors.get(validator, '—')))
            if s == 'Published' and not eff:
                meta_issues += 1
                gov_rows.append((item_process, pid, name, s_display, gov_missing_eff, age, actors.get(owner, '—')))
            if not owner or not validator:
                meta_issues += 1
                gov_rows.append((item_process, pid, name, s_display, gov_orphan, age, actors.get(owner or validator, '—')))

        asset_cols = _table_columns('knowledge_assets')
        asset_age_col = 'created_at' if 'created_at' in asset_cols else ('updated_at' if 'updated_at' in asset_cols else None)
        asset_age_expr = asset_age_col if asset_age_col else "NULL"
        asset_rows = c.execute(
            f"SELECT id,title,asset_type,status,owner_actor_id,validator_actor_id,effective_date,process_id,{asset_age_expr} FROM knowledge_assets"
        ).fetchall()
        for aid, title, atype, status, owner, validator, eff, process_id, created in asset_rows:
            s = normalize_status(status)
            s_display = self.tr_status(s) if s else s
            age = '—'
            age_days = None
            if created:
                try:
                    age_days = (datetime.utcnow() - datetime.fromisoformat(created)).days
                    if age_days == 1:
                        age = self._audit_t('audit.age_day_one', default='1 day')
                    else:
                        age = self._audit_t('audit.age_days_n', default='{days} days', days=age_days)
                except Exception:
                    age_days = None
                    age = '—'
            if s == 'Draft' and age_days is not None and age_days > 30:
                stale_drafts += 1
                gov_rows.append((atype, aid, title, s_display, gov_stale_draft, age, actors.get(owner, '—')))
            if s == 'Under Review' and age_days is not None and age_days > 14:
                stuck_reviews += 1
                gov_rows.append((atype, aid, title, s_display, gov_stuck_review, age, actors.get(validator, '—')))
            if s == 'Published' and not eff:
                meta_issues += 1
                gov_rows.append((atype, aid, title, s_display, gov_missing_eff, age, actors.get(owner, '—')))
            if not owner or not validator:
                meta_issues += 1
                gov_rows.append((atype, aid, title, s_display, gov_orphan, age, actors.get(owner or validator, '—')))
            if process_id and not get_process_by_id(process_id):
                meta_issues += 1
                gov_rows.append((atype, aid, title, s_display, gov_invalid_link, age, actors.get(owner, '—')))

        repeat_change_rows = c.execute(
            """
            SELECT item_type, item_id, COUNT(*) AS cnt
              FROM review_comments
             WHERE LOWER(COALESCE(to_status,''))='draft'
             GROUP BY item_type, item_id
            HAVING COUNT(*) >= 2
            ORDER BY cnt DESC
            LIMIT 20
            """
        ).fetchall()
        ka_adr_label = self._audit_t('audit.item_type.ka_adr', default='Knowledge Article/Decision Record')
        draft_display = self.tr_status('Draft')
        for item_type, item_id, cnt in repeat_change_rows:
            meta_issues += 1
            label_type = item_process if (item_type or '').lower() == 'process' else ka_adr_label
            item_label = self._audit_t('audit.item_label', default='Item #{item_id}', item_id=item_id)
            repeat_gap = self._audit_t('audit.governance_gap.repeat_changes', default='Repeated request-changes cycle ({cnt}x)', cnt=cnt)
            gov_rows.append((label_type, item_id, item_label, draft_display, repeat_gap, '—', '—'))

        audit_input_by_promotion = {int(row.get('promotion_id')): row for row in list_audit_inputs(limit=400)}
        pending_review_label = self._audit_t('audit.disposition.pending_review', default='Pending Review')
        for promotion in list_feedback_promotions(promotion_type='AuditInput', include_feedback=True, limit=200):
            ai = audit_input_by_promotion.get(int(promotion.get('id')))
            disposition = (ai or {}).get('disposition') or pending_review_label
            if disposition == 'Pending Review':
                disposition = pending_review_label
            status_val = promotion.get('status')
            promoted_feedback_rows.append(
                (
                    promotion.get('feedback_entry_id'),
                    promotion.get('feedback_category') or 'other',
                    promotion.get('feedback_title') or self._audit_t('audit.feedback_fallback', default='Feedback #{id}', id=promotion.get('feedback_entry_id')),
                    self.tr_status(status_val) if status_val else status_val,
                    disposition,
                    actors.get(promotion.get('assigned_to_actor_id'), promotion.get('assigned_to_actor_id') or '—'),
                    (promotion.get('rationale') or '')[:120],
                    promotion.get('created_at'),
                    promotion.get('updated_at'),
                )
            )

        recos = []
        high_label = self._tr_audit_priority('High')
        medium_label = self._tr_audit_priority('Medium')
        if coverage_gap_count:
            recos.append({
                'level': 'danger',
                'priority': high_label,
                'message': self._audit_t('audit.reco.coverage', default='Create Knowledge Article/Decision Record links for {count} published processes with partial/missing coverage.', count=coverage_gap_count),
                'action_label': self._audit_t('audit.reco_action.process_form', default='Open Model → Process Form'),
                'code': 'process_form',
            })
        if overdue:
            recos.append({
                'level': 'danger',
                'priority': high_label,
                'message': self._audit_t('audit.reco.overdue', default='Review {count} overdue published items and update their next review dates.', count=overdue),
                'action_label': self._audit_t('audit.reco_action.review_calendar', default='Open Governance → Review Calendar'),
                'code': 'review_calendar',
            })
        if missing_validator:
            recos.append({
                'level': 'warning',
                'priority': medium_label,
                'message': self._audit_t('audit.reco.missing_validator', default='Assign validators to {count} items missing review ownership.', count=missing_validator),
                'action_label': self._audit_t('audit.reco_action.validation_queue', default='Open Governance → Validation Queue'),
                'code': 'validation_queue',
            })
        if dependency_count:
            recos.append({
                'level': 'warning',
                'priority': medium_label,
                'message': self._audit_t('audit.reco.dependency', default='Diversify assignments for {count} dependency-risk actors/process zones.', count=dependency_count),
                'action_label': self._audit_t('audit.reco_action.insights', default='Open Insights → Analysis'),
                'code': 'insights',
            })
        if unsolved_topics:
            recos.append({
                'level': 'danger',
                'priority': high_label,
                'message': self._audit_t('audit.reco.unsolved', default='Create Knowledge Article for {count} repeated unsolved/unserved search topics.', count=unsolved_topics),
                'action_label': self._audit_t('audit.reco_action.search', default='Open Search'),
                'code': 'search',
            })
        if low_help_assets:
            recos.append({
                'level': 'warning',
                'priority': medium_label,
                'message': self._audit_t('audit.reco.low_help', default='Improve or refactor {count} low-helpfulness KAs based on feedback.', count=low_help_assets),
                'action_label': self._audit_t('audit.reco_action.knowledge_assets', default='Open Model → Knowledge Assets'),
                'code': 'knowledge_assets',
            })
        if slow_topics:
            recos.append({
                'level': 'warning',
                'priority': medium_label,
                'message': self._audit_t('audit.reco.slow_topics', default='Investigate {count} slow-retrieval topics with high search demand.', count=slow_topics),
                'action_label': self._audit_t('audit.reco_action.search', default='Open Search'),
                'code': 'search',
            })
        if stale_drafts or stuck_reviews or meta_issues:
            recos.append({
                'level': 'warning',
                'priority': medium_label,
                'message': self._audit_t('audit.reco.governance', default='Clean governance integrity issues: {stale} stale drafts, {stuck} stuck reviews, {meta} metadata gaps.', stale=stale_drafts, stuck=stuck_reviews, meta=meta_issues),
                'action_label': self._audit_t('audit.reco_action.admin_governance', default='Open Admin / Governance'),
                'code': 'admin_governance',
            })

        self.audit_summary_vars['coverage'].set(str(coverage_gap_count))
        self.audit_summary_vars['review'].set(str(overdue + missing_sched + missing_validator))
        self.audit_summary_vars['dependency'].set(str(dependency_count))
        self.audit_summary_vars['search'].set(str(unsolved_topics + low_help_assets + slow_topics))
        self.audit_summary_vars['governance'].set(str(stale_drafts + stuck_reviews + meta_issues))

        governance_issue_count = stale_drafts + stuck_reviews + meta_issues
        deductions = min(100, coverage_gap_count * 5 + overdue * 5 + governance_issue_count * 3)
        health_score = max(0, 100 - deductions)
        self._render_audit_health_score(health_score)

        self._audit_insert_rows(self.audit_coverage_tree, coverage_rows)
        self._audit_insert_rows(self.audit_review_tree, review_rows)
        self._audit_insert_rows(self.audit_dependency_tree, dep_rows)
        self._audit_insert_rows(self.audit_search_tree, search_rows)
        self._audit_insert_rows(self.audit_governance_tree, gov_rows)
        self._audit_insert_rows(self.audit_promoted_feedback_tree, promoted_feedback_rows)
        self._render_audit_recommendations(recos)

        if hasattr(self, 'audit_empty_state_lbl'):
            no_signals = not (
                coverage_rows
                or review_rows
                or dep_rows
                or search_rows
                or gov_rows
                or promoted_feedback_rows
                or recos
            )
            if no_signals:
                self.audit_empty_state_lbl.grid()
            else:
                self.audit_empty_state_lbl.grid_remove()

        # Full-bleed empty state when there's no source data at all
        if hasattr(self, 'audit_full_empty_state'):
            no_processes = not get_process_catalog()
            no_assets = not get_knowledge_assets_catalog()
            try:
                actor_count = c.execute('SELECT COUNT(*) FROM actors').fetchone()[0]
            except Exception:
                actor_count = 0
            no_actors = not actor_count
            show_full_empty = no_processes and no_assets and no_actors
            try:
                if show_full_empty:
                    self.audit_full_empty_state.grid(row=10, column=0, sticky='nsew', pady=(SECTION_GAP, 0))
                else:
                    self.audit_full_empty_state.grid_remove()
            except tk.TclError:
                pass

    # ------------------------------------------------------------------
    # Knowledge Map tab
    # ------------------------------------------------------------------

    def _build_knowledge_map_tab(self, frm):
        # Override the tab frame's default row 0 weight so the heading sits at the top
        frm.grid_rowconfigure(0, weight=0)
        frm.grid_rowconfigure(1, weight=0)
        frm.grid_rowconfigure(2, weight=0)
        frm.grid_rowconfigure(3, weight=1)
        frm.grid_rowconfigure(4, weight=0)
        frm.grid_columnconfigure(0, weight=1)

        heading_row = ttk.Frame(frm)
        heading_row.grid(row=0, column=0, sticky='nw', padx=PADX, pady=(PADY, 2))
        ttk.Label(
            heading_row,
            text=self.tr('knowledge_audit.v2.km.heading', default='Process-Knowledge Map'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda: self._show_knowledge_audit_tab_help_popup('knowledge_map'),
        ).pack(side='left')

        ttk.Label(
            frm,
            text=self.tr(
                'knowledge_audit.v2.km.subtext',
                default='Inventory of who holds what knowledge across processes. Use this to identify Tacit + Critical entries that need capture.',
            ),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=1, column=0, sticky='nw', padx=PADX, pady=(0, 6))

        # toolbar
        bar = ttk.Frame(frm)
        bar.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(0, 4))
        ttk.Label(bar, text=self._audit_t('km_map.filter.criticality', default='Filter by Criticality:')).grid(row=0, column=0, sticky='w')
        self.km_map_criticality_var = tk.StringVar(value='All')
        ttk.Combobox(
            bar, textvariable=self.km_map_criticality_var,
            values=['All', 'Critical', 'Important', 'Low'],
            state='readonly', width=14,
        ).grid(row=0, column=1, sticky='w', padx=(6, 0))
        self.km_map_criticality_var.trace_add('write', lambda *_: self._refresh_knowledge_map())

        role = self._current_user_role()
        if role in (ROLES['EDITOR'], ROLES['REVIEWER'], ROLES['ADMIN']):
            ttk.Button(bar, text=self._audit_t('km_map.action.new_entry', default='New Entry'), command=self._km_new_map_entry_dialog).grid(
                row=0, column=2, sticky='e', padx=(12, 0))
        bar.grid_columnconfigure(2, weight=1)

        # treeview
        cols = ('id', 'process', 'domain', 'holder', 'criticality', 'state', 'priority')
        headings = {
            'id': self._audit_t('km_map.col.id', default='ID'),
            'process': self._audit_t('km_map.col.process', default='Process'),
            'domain': self._audit_t('km_map.col.domain', default='Knowledge Domain'),
            'holder': self._audit_t('km_map.col.holder', default='Knowledge Holder'),
            'criticality': self._audit_t('km_map.col.criticality', default='Criticality'),
            'state': self._audit_t('km_map.col.state', default='Current State'),
            'priority': self._audit_t('km_map.col.priority', default='Capture Priority'),
        }
        wrap = ttk.Frame(frm)
        wrap.grid(row=3, column=0, sticky='nsew', padx=PADX, pady=PADY)
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        tv = ttk.Treeview(wrap, columns=cols, show='headings', selectmode='browse')
        col_widths = {'id': 60, 'process': 240, 'domain': 220, 'holder': 160,
                      'criticality': 140, 'state': 180, 'priority': 160}
        col_minwidths = {'id': 60, 'process': 240, 'domain': 220, 'holder': 160,
                         'criticality': 140, 'state': 180, 'priority': 160}
        for col in cols:
            tv.heading(col, text=headings[col])
            tv.column(col, width=col_widths.get(col, 140), minwidth=col_minwidths.get(col, 120), anchor='w', stretch=False)
        tv.grid(row=0, column=0, sticky='nsew')
        ys = ttk.Scrollbar(wrap, orient='vertical', command=tv.yview)
        ys.grid(row=0, column=1, sticky='ns')
        tv.configure(yscrollcommand=ys.set)
        xs = ttk.Scrollbar(wrap, orient='horizontal', command=tv.xview)
        xs.grid(row=1, column=0, sticky='ew')
        tv.configure(xscrollcommand=xs.set)
        self.km_map_tree = tv
        self.km_map_table_wrap = wrap
        tv.bind('<<TreeviewSelect>>', lambda _e: self._km_map_update_action_state(), add='+')
        tv.bind('<Double-1>', lambda _e: self._km_map_open_selected(), add='+')

        # action bar (Open / Edit / Delete + hint)
        action_bar = ttk.Frame(frm)
        action_bar.grid(row=4, column=0, sticky='ew', padx=PADX, pady=(0, PADY))
        self.km_map_open_btn = ttk.Button(
            action_bar,
            text=self.tr('knowledge_audit.v2.km.btn.open', default='Open Entry'),
            command=self._km_map_open_selected,
            state='disabled',
        )
        self.km_map_open_btn.grid(row=0, column=0, padx=(0, 6))
        self.km_map_edit_btn = ttk.Button(
            action_bar,
            text=self.tr('knowledge_audit.v2.km.btn.edit', default='Edit Entry'),
            command=self._km_map_edit_selected,
            state='disabled',
        )
        self.km_map_edit_btn.grid(row=0, column=1, padx=(0, 6))
        self.km_map_delete_btn = None
        if role == ROLES['ADMIN']:
            self.km_map_delete_btn = ttk.Button(
                action_bar,
                text=self.tr('knowledge_audit.v2.km.btn.delete', default='Delete Entry'),
                command=self._km_map_delete_selected,
                state='disabled',
            )
            self.km_map_delete_btn.grid(row=0, column=2, padx=(0, 6))
        self.km_map_hint_lbl = ttk.Label(
            action_bar,
            text=self.tr('knowledge_audit.v2.hint.select_row', default='Select a row to act.'),
            foreground='gray',
        )
        self.km_map_hint_lbl.grid(row=0, column=3, sticky='w', padx=(8, 0))
        action_bar.grid_columnconfigure(3, weight=1)

        self.km_map_empty_state = create_empty_state(
            frm,
            icon='🗺️',
            title_key='knowledge_audit.v2.empty.km.title',
            body_key='knowledge_audit.v2.empty.km.body',
            tr_func=self.tr,
        )

        # Framework alignment footer (Knowledge Map)
        frm.grid_rowconfigure(5, weight=0)
        ttk.Label(
            frm,
            text=self.tr(
                'knowledge_audit.v2.framework_note.knowledge_map',
                default=(
                    'Framework alignment: Annex B §3 (Process-Knowledge Mapping). '
                    'Feeds the Capture Wizard backlog and Strategy Priority Domains.'
                ),
            ),
            font=('Segoe UI', 9),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=5, column=0, sticky='w', padx=PADX, pady=(0, PADY))

        self._refresh_knowledge_map()

    def _refresh_knowledge_map(self):
        if not hasattr(self, 'km_map_tree'):
            return
        crit_filter = getattr(self, 'km_map_criticality_var', tk.StringVar(value='All')).get()
        entries = list_km_knowledge_map_entries(
            criticality='' if crit_filter == 'All' else crit_filter
        )
        self.km_map_tree.delete(*self.km_map_tree.get_children())
        for e in entries:
            self.km_map_tree.insert('', 'end', values=(
                e.get('id', ''),
                e.get('process_name') or e.get('process_id') or '—',
                e.get('knowledge_domain') or '—',
                e.get('holder_name') or e.get('knowledge_holder_actor_id') or '—',
                self._tr_km_criticality(e.get('criticality')),
                self._tr_km_state(e.get('current_state')),
                self._tr_km_priority(e.get('capture_priority')),
            ))
        if hasattr(self, 'km_map_empty_state') and hasattr(self, 'km_map_table_wrap'):
            if entries:
                self.km_map_empty_state.grid_remove()
                self.km_map_table_wrap.grid()
            else:
                self.km_map_table_wrap.grid_remove()
                self.km_map_empty_state.grid(row=3, column=0, sticky='nsew', padx=PADX, pady=PADY)
        self._km_map_update_action_state()

    def _km_map_selected_id(self):
        tree = getattr(self, 'km_map_tree', None)
        if tree is None or not hasattr(tree, 'selection'):
            return None
        sel = tree.selection()
        if not sel:
            return None
        values = tree.item(sel[0], 'values')
        if not values:
            return None
        try:
            return int(values[0])
        except (TypeError, ValueError):
            return None

    def _km_map_update_action_state(self):
        has_selection = self._km_map_selected_id() is not None
        for attr in ('km_map_open_btn', 'km_map_edit_btn', 'km_map_delete_btn'):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state='normal' if has_selection else 'disabled')
                except tk.TclError:
                    pass
        hint = getattr(self, 'km_map_hint_lbl', None)
        if hint is not None:
            try:
                hint.grid_remove() if has_selection else hint.grid()
            except tk.TclError:
                pass

    def _km_map_get_entry(self, entry_id):
        for entry in list_km_knowledge_map_entries():
            try:
                if int(entry.get('id') or 0) == int(entry_id):
                    return entry
            except (TypeError, ValueError):
                continue
        return None

    def _km_map_open_selected(self):
        entry_id = self._km_map_selected_id()
        if entry_id is None:
            return
        entry = self._km_map_get_entry(entry_id)
        if entry is None:
            return
        self._km_map_show_detail_dialog(entry)

    def _km_map_show_detail_dialog(self, entry):
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        dlg.title(self.tr('knowledge_audit.v2.km.btn.open', default='Open Entry'))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.resizable(False, False)
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        ttk.Label(
            outer,
            text=self.tr('knowledge_audit.v2.km.btn.open', default='Open Entry'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))
        rows = [
            (self._audit_t('km_map.col.id', default='ID'), entry.get('id', '')),
            (self._audit_t('km_map.col.process', default='Process'), entry.get('process_name') or entry.get('process_id') or '—'),
            (self._audit_t('km_map.col.domain', default='Knowledge Domain'), entry.get('knowledge_domain') or '—'),
            (self._audit_t('km_map.col.holder', default='Knowledge Holder'), entry.get('holder_name') or entry.get('knowledge_holder_actor_id') or '—'),
            (self._audit_t('km_map.col.criticality', default='Criticality'), self._tr_km_criticality(entry.get('criticality'))),
            (self._audit_t('km_map.col.state', default='Current State'), self._tr_km_state(entry.get('current_state'))),
            (self._audit_t('km_map.col.priority', default='Capture Priority'), self._tr_km_priority(entry.get('capture_priority'))),
            (self._audit_t('km_map.field.gap_description', default='Gap Description'), entry.get('gap_description') or '—'),
            (self._audit_t('km_map.field.notes', default='Notes'), entry.get('notes') or '—'),
        ]
        body = ttk.Frame(outer)
        body.pack(fill='both', expand=True)
        for r, (label, value) in enumerate(rows):
            ttk.Label(body, text=label + ':', font=('Segoe UI', 10, 'bold')).grid(row=r, column=0, sticky='nw', padx=(0, 10), pady=2)
            ttk.Label(body, text=str(value), wraplength=420, justify='left').grid(row=r, column=1, sticky='w', pady=2)
        ttk.Button(
            outer,
            text=self.tr('knowledge_audit.v2.help.close', default='Close'),
            command=dlg.destroy,
        ).pack(anchor='e', pady=(10, 0))
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

    def _km_map_edit_selected(self):
        entry_id = self._km_map_selected_id()
        if entry_id is None:
            return
        entry = self._km_map_get_entry(entry_id)
        if entry is None:
            return
        self._km_new_map_entry_dialog(entry=entry)

    def _km_map_delete_selected(self):
        entry_id = self._km_map_selected_id()
        if entry_id is None:
            return
        if self._current_user_role() != ROLES['ADMIN']:
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr('knowledge_audit.v2.km.confirm.delete', default='Delete this knowledge map entry?'),
        ):
            return
        try:
            from database import delete_km_knowledge_map_entry
            delete_km_knowledge_map_entry(entry_id)
        except Exception as exc:
            messagebox.showerror(
                self.tr('common.dialog.error_title', default='Error'),
                str(exc),
            )
            return
        self._refresh_knowledge_map()

    def _km_new_map_entry_dialog(self, entry=None):
        role = self._current_user_role()
        if role not in (ROLES['EDITOR'], ROLES['REVIEWER'], ROLES['ADMIN']):
            messagebox.showwarning(
                self._audit_t('dialog.access_denied', default='Access Denied'),
                self._audit_t('km_map.error.no_permission', default='You do not have permission to create entries.'),
            )
            return

        is_edit = entry is not None
        dlg = tk.Toplevel(self)
        if is_edit:
            dlg.title(self._audit_t('km_map.dialog.edit_title', default='Edit Knowledge Map Entry'))
        else:
            dlg.title(self._audit_t('km_map.dialog.new_title', default='New Knowledge Map Entry'))
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.grid_columnconfigure(1, weight=1)

        c = get_connection().cursor()
        procs = c.execute('SELECT id, name FROM processes ORDER BY name').fetchall()
        actors = c.execute('SELECT id, name FROM actors ORDER BY name').fetchall()
        proc_labels = ['—'] + [f'{p[0]}: {p[1]}' for p in procs]
        actor_labels = ['—'] + [f'{a[0]}: {a[1]}' for a in actors]
        proc_ids = {lbl: p[0] for lbl, p in zip(proc_labels[1:], procs)}
        actor_ids = {lbl: a[0] for lbl, a in zip(actor_labels[1:], actors)}

        def _label_for(prefix_id, choices, target_id):
            for lbl in choices[1:]:
                try:
                    if int(lbl.split(':', 1)[0]) == int(target_id):
                        return lbl
                except (TypeError, ValueError):
                    continue
            return '—'

        fields = {}

        def lbl_entry(row, label, var_key, widget_factory):
            ttk.Label(dlg, text=label).grid(row=row, column=0, sticky='w', padx=PADX, pady=4)
            w = widget_factory(dlg)
            w.grid(row=row, column=1, sticky='ew', padx=PADX, pady=4)
            fields[var_key] = w

        proc_var = tk.StringVar(value='—')
        holder_var = tk.StringVar(value='—')
        crit_var = tk.StringVar(value='Critical')
        state_var = tk.StringVar(value='Documented')
        prio_var = tk.StringVar(value='High')

        if is_edit:
            if entry.get('process_id') is not None:
                proc_var.set(_label_for('p', proc_labels, entry.get('process_id')))
            if entry.get('knowledge_holder_actor_id') is not None:
                holder_var.set(_label_for('a', actor_labels, entry.get('knowledge_holder_actor_id')))
            if entry.get('criticality'):
                crit_var.set(entry.get('criticality'))
            if entry.get('current_state'):
                state_var.set(entry.get('current_state'))
            if entry.get('capture_priority'):
                prio_var.set(entry.get('capture_priority'))

        ttk.Label(dlg, text=self._audit_t('km_map.field.process', default='Process')).grid(row=0, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=proc_var, values=proc_labels, state='readonly', width=32).grid(row=0, column=1, sticky='ew', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('km_map.field.domain_required', default='Knowledge Domain *')).grid(row=1, column=0, sticky='w', padx=PADX, pady=4)
        domain_entry = ttk.Entry(dlg, width=34)
        domain_entry.grid(row=1, column=1, sticky='ew', padx=PADX, pady=4)
        if is_edit and entry.get('knowledge_domain'):
            domain_entry.insert(0, entry.get('knowledge_domain'))

        ttk.Label(dlg, text=self._audit_t('km_map.field.holder', default='Knowledge Holder')).grid(row=2, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=holder_var, values=actor_labels, state='readonly', width=32).grid(row=2, column=1, sticky='ew', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('km_map.field.criticality', default='Criticality')).grid(row=3, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=crit_var, values=['Critical', 'Important', 'Low'], state='readonly', width=18).grid(row=3, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('km_map.field.current_state', default='Current State')).grid(row=4, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=state_var, values=['Documented', 'Partially Documented', 'Tacit Only'], state='readonly', width=22).grid(row=4, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('km_map.field.gap_description', default='Gap Description')).grid(row=5, column=0, sticky='w', padx=PADX, pady=4)
        gap_entry = ttk.Entry(dlg, width=34)
        gap_entry.grid(row=5, column=1, sticky='ew', padx=PADX, pady=4)
        if is_edit and entry.get('gap_description'):
            gap_entry.insert(0, entry.get('gap_description'))

        ttk.Label(dlg, text=self._audit_t('km_map.field.capture_priority', default='Capture Priority')).grid(row=6, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=prio_var, values=['High', 'Medium', 'Low'], state='readonly', width=14).grid(row=6, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('km_map.field.notes', default='Notes')).grid(row=7, column=0, sticky='w', padx=PADX, pady=4)
        notes_entry = ttk.Entry(dlg, width=34)
        notes_entry.grid(row=7, column=1, sticky='ew', padx=PADX, pady=4)
        if is_edit and entry.get('notes'):
            notes_entry.insert(0, entry.get('notes'))

        def _save():
            domain = domain_entry.get().strip()
            if not domain:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self._audit_t('km_map.validation.domain_required', default='Knowledge Domain is required.'),
                    parent=dlg,
                )
                return
            proc_lbl = proc_var.get()
            holder_lbl = holder_var.get()
            actor_id = getattr(self, '_current_actor_id', lambda: None)()
            if is_edit:
                update_km_knowledge_map_entry(
                    entry.get('id'),
                    actor_id,
                    process_id=proc_ids.get(proc_lbl),
                    knowledge_domain=domain,
                    knowledge_holder_actor_id=actor_ids.get(holder_lbl),
                    criticality=crit_var.get(),
                    current_state=state_var.get(),
                    gap_description=gap_entry.get().strip(),
                    capture_priority=prio_var.get(),
                    notes=notes_entry.get().strip(),
                )
            else:
                insert_km_knowledge_map_entry(
                    process_id=proc_ids.get(proc_lbl),
                    knowledge_domain=domain,
                    knowledge_holder_actor_id=actor_ids.get(holder_lbl),
                    criticality=crit_var.get(),
                    current_state=state_var.get(),
                    gap_description=gap_entry.get().strip(),
                    capture_priority=prio_var.get(),
                    notes=notes_entry.get().strip(),
                    created_by_actor_id=actor_id,
                )
            dlg.destroy()
            self._refresh_knowledge_map()

        btn_row = ttk.Frame(dlg)
        btn_row.grid(row=8, column=0, columnspan=2, sticky='e', padx=PADX, pady=(8, PADY))
        ttk.Button(btn_row, text=self.tr('common.action.save', default='Save'), command=_save).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(btn_row, text=self.tr('common.action.cancel', default='Cancel'), command=dlg.destroy).grid(row=0, column=1)

    # ------------------------------------------------------------------
    # Risk Register tab
    # ------------------------------------------------------------------

    def _build_risk_register_tab(self, frm):
        # Override the tab frame's default row 0 weight so the heading sits at the top
        frm.grid_rowconfigure(0, weight=0)
        frm.grid_rowconfigure(1, weight=0)
        frm.grid_rowconfigure(2, weight=0)
        frm.grid_rowconfigure(3, weight=1)
        frm.grid_rowconfigure(4, weight=0)
        frm.grid_columnconfigure(0, weight=1)

        heading_row = ttk.Frame(frm)
        heading_row.grid(row=0, column=0, sticky='nw', padx=PADX, pady=(PADY, 2))
        ttk.Label(
            heading_row,
            text=self.tr('knowledge_audit.v2.risk.heading', default='Knowledge Risk Register'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            heading_row,
            on_click=lambda: self._show_knowledge_audit_tab_help_popup('risk_register'),
        ).pack(side='left')

        ttk.Label(
            frm,
            text=self.tr(
                'knowledge_audit.v2.risk.subtext',
                default='Identified knowledge risks with likelihood, impact, and current status. Required for ISO 30401 risk-based thinking.',
            ),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=1, column=0, sticky='nw', padx=PADX, pady=(0, 6))

        bar = ttk.Frame(frm)
        bar.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(0, 4))
        ttk.Label(bar, text=self._audit_t('risk.filter.status', default='Filter by Status:')).grid(row=0, column=0, sticky='w')
        self.km_risk_status_var = tk.StringVar(value='All')
        ttk.Combobox(
            bar, textvariable=self.km_risk_status_var,
            values=['All', 'Open', 'Mitigated', 'Accepted', 'Closed'],
            state='readonly', width=14,
        ).grid(row=0, column=1, sticky='w', padx=(6, 0))
        self.km_risk_status_var.trace_add('write', lambda *_: self._refresh_risk_register())

        role = self._current_user_role()
        if role in (ROLES['EDITOR'], ROLES['REVIEWER'], ROLES['ADMIN']):
            ttk.Button(bar, text=self._audit_t('risk.action.new', default='New Risk'), command=self._km_new_risk_dialog).grid(
                row=0, column=2, sticky='e', padx=(12, 0))
        bar.grid_columnconfigure(2, weight=1)

        cols = ('id', 'domain', 'risk', 'type', 'likelihood', 'impact', 'status')
        headings = {
            'id': self._audit_t('risk.col.id', default='ID'),
            'domain': self._audit_t('risk.col.domain', default='Knowledge Domain'),
            'risk': self._audit_t('risk.col.description', default='Risk Description'),
            'type': self._audit_t('risk.col.type', default='Risk Type'),
            'likelihood': self._audit_t('risk.col.likelihood', default='Likelihood'),
            'impact': self._audit_t('risk.col.impact', default='Impact'),
            'status': self._audit_t('risk.col.status', default='Status'),
        }
        wrap = ttk.Frame(frm)
        wrap.grid(row=3, column=0, sticky='nsew', padx=PADX, pady=PADY)
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        tv = ttk.Treeview(wrap, columns=cols, show='headings', selectmode='browse')
        col_widths = {'id': 60, 'domain': 180, 'risk': 360, 'type': 160,
                      'likelihood': 100, 'impact': 100, 'status': 100}
        col_minwidths = {'id': 60, 'domain': 160, 'risk': 360, 'type': 140,
                         'likelihood': 100, 'impact': 100, 'status': 100}
        for col in cols:
            tv.heading(col, text=headings[col])
            tv.column(col, width=col_widths.get(col, 110), minwidth=col_minwidths.get(col, 100), anchor='w', stretch=False)
        tv.grid(row=0, column=0, sticky='nsew')
        ys = ttk.Scrollbar(wrap, orient='vertical', command=tv.yview)
        ys.grid(row=0, column=1, sticky='ns')
        tv.configure(yscrollcommand=ys.set)
        xs = ttk.Scrollbar(wrap, orient='horizontal', command=tv.xview)
        xs.grid(row=1, column=0, sticky='ew')
        tv.configure(xscrollcommand=xs.set)
        self.km_risk_tree = tv
        self.km_risk_table_wrap = wrap
        tv.bind('<<TreeviewSelect>>', lambda _e: self._km_risk_update_action_state(), add='+')
        tv.bind('<Double-1>', lambda _e: self._km_risk_open_selected(), add='+')

        # action bar (Open / Edit / Change Status / Delete + hint)
        action_bar = ttk.Frame(frm)
        action_bar.grid(row=4, column=0, sticky='ew', padx=PADX, pady=(0, PADY))
        self.km_risk_open_btn = ttk.Button(
            action_bar,
            text=self.tr('knowledge_audit.v2.risk.btn.open', default='Open Risk'),
            command=self._km_risk_open_selected,
            state='disabled',
        )
        self.km_risk_open_btn.grid(row=0, column=0, padx=(0, 6))
        self.km_risk_edit_btn = ttk.Button(
            action_bar,
            text=self.tr('knowledge_audit.v2.risk.btn.edit', default='Edit Risk'),
            command=self._km_risk_edit_selected,
            state='disabled',
        )
        self.km_risk_edit_btn.grid(row=0, column=1, padx=(0, 6))
        ttk.Label(
            action_bar,
            text=self.tr('knowledge_audit.v2.risk.btn.change_status', default='Change Status') + ':',
        ).grid(row=0, column=2, padx=(8, 4))
        self.km_risk_change_status_var = tk.StringVar(value='Open')
        self.km_risk_change_status_cb = ttk.Combobox(
            action_bar,
            textvariable=self.km_risk_change_status_var,
            values=['Open', 'Accepted', 'Mitigated', 'Closed'],
            state='disabled',
            width=12,
        )
        self.km_risk_change_status_cb.grid(row=0, column=3, padx=(0, 4))
        self.km_risk_change_status_btn = ttk.Button(
            action_bar,
            text=self.tr('knowledge_audit.v2.risk.btn.change_status', default='Change Status'),
            command=self._km_risk_change_status_selected,
            state='disabled',
        )
        self.km_risk_change_status_btn.grid(row=0, column=4, padx=(0, 6))
        self.km_risk_delete_btn = None
        if role == ROLES['ADMIN']:
            self.km_risk_delete_btn = ttk.Button(
                action_bar,
                text=self.tr('knowledge_audit.v2.risk.btn.delete', default='Delete Risk'),
                command=self._km_risk_delete_selected,
                state='disabled',
            )
            self.km_risk_delete_btn.grid(row=0, column=5, padx=(0, 6))
        self.km_risk_hint_lbl = ttk.Label(
            action_bar,
            text=self.tr('knowledge_audit.v2.hint.select_row', default='Select a row to act.'),
            foreground='gray',
        )
        self.km_risk_hint_lbl.grid(row=0, column=6, sticky='w', padx=(8, 0))
        action_bar.grid_columnconfigure(6, weight=1)

        self.km_risk_empty_state = create_empty_state(
            frm,
            icon='⚠️',
            title_key='knowledge_audit.v2.empty.risk.title',
            body_key='knowledge_audit.v2.empty.risk.body',
            tr_func=self.tr,
        )

        # Framework alignment footer (Risk Register)
        frm.grid_rowconfigure(5, weight=0)
        ttk.Label(
            frm,
            text=self.tr(
                'knowledge_audit.v2.framework_note.risk_register',
                default=(
                    'Framework alignment: ISO 30401 §6.1.1 (risks and opportunities); '
                    'ISO 9001 §6.1 (risk-based thinking); Annex B §4 (Risk Register).'
                ),
            ),
            font=('Segoe UI', 9),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=5, column=0, sticky='w', padx=PADX, pady=(0, PADY))

        self._refresh_risk_register()

    def _refresh_risk_register(self):
        if not hasattr(self, 'km_risk_tree'):
            return
        status_filter = getattr(self, 'km_risk_status_var', tk.StringVar(value='All')).get()
        entries = list_km_risk_register_entries(
            status='' if status_filter == 'All' else status_filter
        )
        self.km_risk_tree.delete(*self.km_risk_tree.get_children())
        for e in entries:
            self.km_risk_tree.insert('', 'end', values=(
                e.get('id', ''),
                e.get('knowledge_domain') or '—',
                e.get('risk_description') or '—',
                self._tr_risk_type(e.get('risk_type')),
                self._tr_risk_level(e.get('likelihood')),
                self._tr_risk_level(e.get('impact')),
                self._tr_risk_status(e.get('status')),
            ))
        if hasattr(self, 'km_risk_empty_state') and hasattr(self, 'km_risk_table_wrap'):
            if entries:
                self.km_risk_empty_state.grid_remove()
                self.km_risk_table_wrap.grid()
            else:
                self.km_risk_table_wrap.grid_remove()
                self.km_risk_empty_state.grid(row=3, column=0, sticky='nsew', padx=PADX, pady=PADY)
        self._km_risk_update_action_state()

    def _km_risk_selected_id(self):
        tree = getattr(self, 'km_risk_tree', None)
        if tree is None or not hasattr(tree, 'selection'):
            return None
        sel = tree.selection()
        if not sel:
            return None
        values = tree.item(sel[0], 'values')
        if not values:
            return None
        try:
            return int(values[0])
        except (TypeError, ValueError):
            return None

    def _km_risk_get_entry(self, entry_id):
        for entry in list_km_risk_register_entries():
            try:
                if int(entry.get('id') or 0) == int(entry_id):
                    return entry
            except (TypeError, ValueError):
                continue
        return None

    def _km_risk_update_action_state(self):
        has_selection = self._km_risk_selected_id() is not None
        for attr in ('km_risk_open_btn', 'km_risk_edit_btn', 'km_risk_change_status_btn', 'km_risk_delete_btn'):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state='normal' if has_selection else 'disabled')
                except tk.TclError:
                    pass
        cb = getattr(self, 'km_risk_change_status_cb', None)
        if cb is not None:
            try:
                cb.configure(state='readonly' if has_selection else 'disabled')
            except tk.TclError:
                pass
        if has_selection:
            entry = self._km_risk_get_entry(self._km_risk_selected_id())
            if entry and entry.get('status'):
                try:
                    self.km_risk_change_status_var.set(entry.get('status'))
                except Exception:
                    pass
        hint = getattr(self, 'km_risk_hint_lbl', None)
        if hint is not None:
            try:
                hint.grid_remove() if has_selection else hint.grid()
            except tk.TclError:
                pass

    def _km_risk_open_selected(self):
        entry_id = self._km_risk_selected_id()
        if entry_id is None:
            return
        entry = self._km_risk_get_entry(entry_id)
        if entry is None:
            return
        self._km_risk_show_detail_dialog(entry)

    def _km_risk_show_detail_dialog(self, entry):
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        dlg.title(self.tr('knowledge_audit.v2.risk.btn.open', default='Open Risk'))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.resizable(False, False)
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        ttk.Label(
            outer,
            text=self.tr('knowledge_audit.v2.risk.btn.open', default='Open Risk'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))
        rows = [
            (self._audit_t('risk.col.id', default='ID'), entry.get('id', '')),
            (self._audit_t('risk.col.domain', default='Knowledge Domain'), entry.get('knowledge_domain') or '—'),
            (self._audit_t('risk.col.description', default='Risk Description'), entry.get('risk_description') or '—'),
            (self._audit_t('risk.col.type', default='Risk Type'), self._tr_risk_type(entry.get('risk_type'))),
            (self._audit_t('risk.col.likelihood', default='Likelihood'), self._tr_risk_level(entry.get('likelihood'))),
            (self._audit_t('risk.col.impact', default='Impact'), self._tr_risk_level(entry.get('impact'))),
            (self._audit_t('risk.field.mitigation', default='Mitigation'), entry.get('mitigation') or '—'),
            (self._audit_t('risk.field.owner', default='Owner'), entry.get('owner_name') or entry.get('owner_actor_id') or '—'),
            (self._audit_t('risk.col.status', default='Status'), self._tr_risk_status(entry.get('status'))),
            (self._audit_t('risk.field.linked_process', default='Linked Process'), entry.get('linked_process_name') or entry.get('linked_process_id') or '—'),
        ]
        body = ttk.Frame(outer)
        body.pack(fill='both', expand=True)
        for r, (label, value) in enumerate(rows):
            ttk.Label(body, text=label + ':', font=('Segoe UI', 10, 'bold')).grid(row=r, column=0, sticky='nw', padx=(0, 10), pady=2)
            ttk.Label(body, text=str(value), wraplength=460, justify='left').grid(row=r, column=1, sticky='w', pady=2)
        # status history
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(10, 6))
        ttk.Label(
            outer,
            text=self.tr('knowledge_audit.v2.risk.history.title', default='Status change history'),
            font=('Segoe UI', 10, 'bold'),
        ).pack(anchor='w', pady=(0, 4))
        history = []
        try:
            from database import list_km_risk_status_history
            history = list_km_risk_status_history(entry.get('id'))
        except Exception:
            history = []
        if not history:
            ttk.Label(
                outer,
                text=self.tr('knowledge_audit.v2.risk.history.empty', default='No status changes recorded.'),
                foreground='gray',
            ).pack(anchor='w')
        else:
            for h in history:
                line = f"{h.get('changed_at', '')} — {self._tr_risk_status(h.get('from_status'))} → {self._tr_risk_status(h.get('to_status'))}"
                rationale = h.get('rationale') or ''
                if rationale:
                    line += f" — {rationale}"
                ttk.Label(outer, text=line, wraplength=560, justify='left').pack(anchor='w')
        ttk.Button(
            outer,
            text=self.tr('knowledge_audit.v2.help.close', default='Close'),
            command=dlg.destroy,
        ).pack(anchor='e', pady=(10, 0))
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

    def _km_risk_edit_selected(self):
        entry_id = self._km_risk_selected_id()
        if entry_id is None:
            return
        entry = self._km_risk_get_entry(entry_id)
        if entry is None:
            return
        self._km_new_risk_dialog(entry=entry)

    def _km_risk_change_status_selected(self):
        entry_id = self._km_risk_selected_id()
        if entry_id is None:
            return
        entry = self._km_risk_get_entry(entry_id)
        if entry is None:
            return
        new_status = self.km_risk_change_status_var.get()
        old_status = entry.get('status') or 'Open'
        if new_status == old_status:
            return
        rationale = simpledialog.askstring(
            self.tr('knowledge_audit.v2.risk.btn.change_status', default='Change Status'),
            self.tr(
                'knowledge_audit.v2.risk.prompt.change_status_rationale',
                default='Enter rationale for status change:',
            ),
            parent=self,
        )
        if rationale is None:
            return
        actor_id = getattr(self, '_current_actor_id', lambda: None)()
        update_km_risk_register_entry(entry_id, actor_id, status=new_status)
        try:
            from database import insert_km_risk_status_change
            insert_km_risk_status_change(
                risk_id=entry_id,
                from_status=old_status,
                to_status=new_status,
                rationale=rationale,
                changed_by_actor_id=actor_id,
            )
        except Exception:
            pass
        self._refresh_risk_register()

    def _km_risk_delete_selected(self):
        entry_id = self._km_risk_selected_id()
        if entry_id is None:
            return
        if self._current_user_role() != ROLES['ADMIN']:
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr('knowledge_audit.v2.risk.confirm.delete', default='Delete this risk?'),
        ):
            return
        try:
            from database import delete_km_risk_register_entry
            delete_km_risk_register_entry(entry_id)
        except Exception as exc:
            messagebox.showerror(
                self.tr('common.dialog.error_title', default='Error'),
                str(exc),
            )
            return
        self._refresh_risk_register()

    def _km_new_risk_dialog(self, entry=None):
        role = self._current_user_role()
        if role not in (ROLES['EDITOR'], ROLES['REVIEWER'], ROLES['ADMIN']):
            messagebox.showwarning(
                self._audit_t('dialog.access_denied', default='Access Denied'),
                self._audit_t('risk.error.no_permission', default='You do not have permission to create risk entries.'),
            )
            return

        is_edit = entry is not None
        dlg = tk.Toplevel(self)
        if is_edit:
            dlg.title(self._audit_t('risk.dialog.edit_title', default='Edit Risk Register Entry'))
        else:
            dlg.title(self._audit_t('risk.dialog.new_title', default='New Risk Register Entry'))
        dlg.resizable(False, False)
        dlg.grab_set()
        dlg.grid_columnconfigure(1, weight=1)

        c = get_connection().cursor()
        procs = c.execute('SELECT id, name FROM processes ORDER BY name').fetchall()
        actors = c.execute('SELECT id, name FROM actors ORDER BY name').fetchall()
        proc_labels = ['—'] + [f'{p[0]}: {p[1]}' for p in procs]
        actor_labels = ['—'] + [f'{a[0]}: {a[1]}' for a in actors]
        proc_ids = {lbl: p[0] for lbl, p in zip(proc_labels[1:], procs)}
        actor_ids = {lbl: a[0] for lbl, a in zip(actor_labels[1:], actors)}

        def _label_for(choices, target_id):
            for lbl in choices[1:]:
                try:
                    if int(lbl.split(':', 1)[0]) == int(target_id):
                        return lbl
                except (TypeError, ValueError):
                    continue
            return '—'

        risk_type_var = tk.StringVar(value='Knowledge Loss')
        likelihood_var = tk.StringVar(value='Medium')
        impact_var = tk.StringVar(value='Medium')
        status_var = tk.StringVar(value='Open')
        owner_var = tk.StringVar(value='—')
        proc_var = tk.StringVar(value='—')

        if is_edit:
            if entry.get('risk_type'):
                risk_type_var.set(entry.get('risk_type'))
            if entry.get('likelihood'):
                likelihood_var.set(entry.get('likelihood'))
            if entry.get('impact'):
                impact_var.set(entry.get('impact'))
            if entry.get('status'):
                status_var.set(entry.get('status'))
            if entry.get('owner_actor_id') is not None:
                owner_var.set(_label_for(actor_labels, entry.get('owner_actor_id')))
            if entry.get('linked_process_id') is not None:
                proc_var.set(_label_for(proc_labels, entry.get('linked_process_id')))

        ttk.Label(dlg, text=self._audit_t('risk.field.domain_required', default='Knowledge Domain *')).grid(row=0, column=0, sticky='w', padx=PADX, pady=4)
        domain_entry = ttk.Entry(dlg, width=36)
        domain_entry.grid(row=0, column=1, sticky='ew', padx=PADX, pady=4)
        if is_edit and entry.get('knowledge_domain'):
            domain_entry.insert(0, entry.get('knowledge_domain'))

        ttk.Label(dlg, text=self._audit_t('risk.field.description_required', default='Risk Description *')).grid(row=1, column=0, sticky='w', padx=PADX, pady=4)
        risk_entry = ttk.Entry(dlg, width=36)
        risk_entry.grid(row=1, column=1, sticky='ew', padx=PADX, pady=4)
        if is_edit and entry.get('risk_description'):
            risk_entry.insert(0, entry.get('risk_description'))

        ttk.Label(dlg, text=self._audit_t('risk.field.type', default='Risk Type')).grid(row=2, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=risk_type_var,
                     values=['Knowledge Loss', 'Duplication', 'Inconsistency', 'Compliance Gap', 'Access Failure'],
                     state='readonly', width=22).grid(row=2, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('risk.field.likelihood', default='Likelihood')).grid(row=3, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=likelihood_var, values=['High', 'Medium', 'Low'],
                     state='readonly', width=14).grid(row=3, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('risk.field.impact', default='Impact')).grid(row=4, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=impact_var, values=['High', 'Medium', 'Low'],
                     state='readonly', width=14).grid(row=4, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('risk.field.mitigation', default='Mitigation')).grid(row=5, column=0, sticky='w', padx=PADX, pady=4)
        mitigation_entry = ttk.Entry(dlg, width=36)
        mitigation_entry.grid(row=5, column=1, sticky='ew', padx=PADX, pady=4)
        if is_edit and entry.get('mitigation'):
            mitigation_entry.insert(0, entry.get('mitigation'))

        ttk.Label(dlg, text=self._audit_t('risk.field.owner', default='Owner')).grid(row=6, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=owner_var, values=actor_labels,
                     state='readonly', width=28).grid(row=6, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('risk.field.status', default='Status')).grid(row=7, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=status_var, values=['Open', 'Mitigated', 'Accepted', 'Closed'],
                     state='readonly', width=14).grid(row=7, column=1, sticky='w', padx=PADX, pady=4)

        ttk.Label(dlg, text=self._audit_t('risk.field.linked_process', default='Linked Process')).grid(row=8, column=0, sticky='w', padx=PADX, pady=4)
        ttk.Combobox(dlg, textvariable=proc_var, values=proc_labels,
                     state='readonly', width=28).grid(row=8, column=1, sticky='w', padx=PADX, pady=4)

        def _save():
            domain = domain_entry.get().strip()
            risk = risk_entry.get().strip()
            if not domain or not risk:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self._audit_t('risk.validation.domain_and_description_required', default='Knowledge Domain and Risk Description are required.'),
                    parent=dlg,
                )
                return
            actor_id = getattr(self, '_current_actor_id', lambda: None)()
            if is_edit:
                update_km_risk_register_entry(
                    entry.get('id'),
                    actor_id,
                    knowledge_domain=domain,
                    risk_description=risk,
                    risk_type=risk_type_var.get(),
                    likelihood=likelihood_var.get(),
                    impact=impact_var.get(),
                    mitigation=mitigation_entry.get().strip(),
                    owner_actor_id=actor_ids.get(owner_var.get()),
                    status=status_var.get(),
                    linked_process_id=proc_ids.get(proc_var.get()),
                )
            else:
                insert_km_risk_register_entry(
                    knowledge_domain=domain,
                    risk_description=risk,
                    risk_type=risk_type_var.get(),
                    likelihood=likelihood_var.get(),
                    impact=impact_var.get(),
                    mitigation=mitigation_entry.get().strip(),
                    owner_actor_id=actor_ids.get(owner_var.get()),
                    status=status_var.get(),
                    linked_process_id=proc_ids.get(proc_var.get()),
                    created_by_actor_id=actor_id,
                )
            dlg.destroy()
            self._refresh_risk_register()

        btn_row = ttk.Frame(dlg)
        btn_row.grid(row=9, column=0, columnspan=2, sticky='e', padx=PADX, pady=(8, PADY))
        ttk.Button(btn_row, text=self.tr('common.action.save', default='Save'), command=_save).grid(row=0, column=0, padx=(0, 6))
        ttk.Button(btn_row, text=self.tr('common.action.cancel', default='Cancel'), command=dlg.destroy).grid(row=0, column=1)

    # ------------------------------------------------------------------
    # Audit Questionnaire tab
    # ------------------------------------------------------------------

    def _build_audit_questionnaire_tab(self, frm):
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        scroll = ScrollableFrame(frm)
        scroll.grid(row=0, column=0, sticky='nsew')
        scroll.content.grid_columnconfigure(0, weight=1)
        bind_mousewheel(scroll, scroll.canvas)
        bind_mousewheel(scroll.content, scroll.canvas)

        body = ttk.Frame(scroll.content, padding=(SPACING['lg'], SPACING['lg'], SPACING['lg'], SPACING['lg']))
        body.grid(row=0, column=0, sticky='nsew')
        body.grid_columnconfigure(0, weight=1)

        questionnaire_heading = ttk.Frame(body)
        questionnaire_heading.grid(row=0, column=0, sticky='ew', pady=(0, 4))
        ttk.Label(
            questionnaire_heading,
            text=self._audit_t('questionnaire.title', default='KM Maturity Questionnaire'),
            font=('', 13, 'bold'),
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            questionnaire_heading,
            on_click=lambda: self._show_knowledge_audit_tab_help_popup('questionnaire'),
        ).pack(side='left')
        intro_banner = create_info_banner(
            body,
            'knowledge_audit.questionnaire.intro',
            level='info',
            tr_func=self.tr,
        )
        intro_banner.grid(row=1, column=0, sticky='ew', pady=(0, 8))
        ttk.Label(body, text=self._audit_t('questionnaire.subtitle', default='Rate each statement from 0 (not applicable) to 5 (fully in place).'),
                  style='Muted.TLabel', wraplength=700).grid(row=2, column=0, sticky='w', pady=(0, 12))

        # Scale legend (single horizontal row, color-coded)
        legend = create_card(body, padding=(SPACING['md'], SPACING['sm']))
        legend.grid(row=3, column=0, sticky='ew', pady=(0, 12))
        legend_inner = ttk.Frame(legend)
        legend_inner.pack(fill='x')
        legend_keys = [
            (0, 'knowledge_audit.v2.scale.0', '0 — Not applicable'),
            (1, 'knowledge_audit.v2.scale.1', '1 — Initial'),
            (2, 'knowledge_audit.v2.scale.2', '2 — Repeatable'),
            (3, 'knowledge_audit.v2.scale.3', '3 — Defined'),
            (4, 'knowledge_audit.v2.scale.4', '4 — Managed'),
            (5, 'knowledge_audit.v2.scale.5', '5 — Optimizing'),
        ]
        for col_idx, (val, key, default) in enumerate(legend_keys):
            tk.Label(
                legend_inner,
                text=self.tr(key, default=default),
                font=('Segoe UI', 9, 'bold'),
                fg=_SCORE_COLORS.get(val, '#444444'),
                padx=8, pady=2,
            ).grid(row=0, column=col_idx, sticky='w', padx=(0, 8))

        self.km_q_score_vars = {}
        self.km_q_notes_vars = {}

        compact_label_keys = [
            (0, 'knowledge_audit.v2.scale.compact.0', 'N/A'),
            (1, 'knowledge_audit.v2.scale.compact.1', 'Initial'),
            (2, 'knowledge_audit.v2.scale.compact.2', 'Repeatable'),
            (3, 'knowledge_audit.v2.scale.compact.3', 'Defined'),
            (4, 'knowledge_audit.v2.scale.compact.4', 'Managed'),
            (5, 'knowledge_audit.v2.scale.compact.5', 'Optimizing'),
        ]

        # Question rows start at body row 4 (after heading/banner/subtitle/legend)
        questions_row_offset = 4

        for q_idx, (q_key, q_text) in enumerate(_KM_MATURITY_QUESTIONS):
            localized_q = self._audit_t(f'questionnaire.{q_key}', default=q_text)
            q_frame = ttk.LabelFrame(body, text=f'Q{q_idx + 1}. {localized_q}', padding=(8, 6))
            q_frame.grid(row=q_idx + questions_row_offset, column=0, sticky='ew', pady=(0, 8))

            # Inner score block (radios + compact labels)
            score_block = ttk.Frame(q_frame)
            score_block.grid(row=0, column=0, sticky='w')
            ttk.Label(score_block, text=self._audit_t('questionnaire.score_label', default='Score:')).grid(row=0, column=0, sticky='w', padx=(0, 6), rowspan=2)

            score_var = tk.IntVar(value=3)
            self.km_q_score_vars[q_key] = score_var
            for score_val in range(0, 6):
                ttk.Radiobutton(
                    score_block, text=str(score_val), variable=score_var, value=score_val,
                ).grid(row=0, column=score_val + 1, sticky='w', padx=2)
                # compact label under radio
                tk.Label(
                    score_block,
                    text=self.tr(compact_label_keys[score_val][1], default=compact_label_keys[score_val][2]),
                    font=('Segoe UI', 7),
                    fg=_SCORE_COLORS.get(score_val, '#666666'),
                ).grid(row=1, column=score_val + 1, sticky='n', padx=2)

            # Notes block
            notes_block = ttk.Frame(q_frame)
            notes_block.grid(row=0, column=1, sticky='ew', padx=(16, 0))
            ttk.Label(notes_block, text=self._audit_t('questionnaire.notes_label', default='Notes:')).grid(row=0, column=0, sticky='w', padx=(0, 4))
            notes_var = tk.StringVar()
            self.km_q_notes_vars[q_key] = notes_var
            ttk.Entry(notes_block, textvariable=notes_var, width=36).grid(row=0, column=1, sticky='ew')
            notes_block.grid_columnconfigure(1, weight=1)
            q_frame.grid_columnconfigure(1, weight=1)

        # Save Assessment / Reset Form action bar (replaces the old "Submit Responses" button)
        questions_end_row = questions_row_offset + len(_KM_MATURITY_QUESTIONS)
        save_bar = ttk.Frame(body)
        save_bar.grid(row=questions_end_row, column=0, sticky='ew', pady=(8, 0))
        save_bar.grid_columnconfigure(2, weight=1)
        self.km_q_save_btn = ttk.Button(
            save_bar,
            text=self.tr('knowledge_audit.v2.assessment.btn.save', default='Save Assessment'),
            command=self._km_save_assessment,
        )
        self.km_q_save_btn.grid(row=0, column=0, padx=(0, 6))
        self.km_q_reset_btn = ttk.Button(
            save_bar,
            text=self.tr('knowledge_audit.v2.assessment.btn.reset', default='Reset Form'),
            command=self._km_reset_questionnaire,
        )
        self.km_q_reset_btn.grid(row=0, column=1, padx=(0, 6))
        ttk.Label(
            save_bar,
            text=self.tr(
                'knowledge_audit.v2.assessment.history.hint',
                default='Saved assessments are stored in Assessment History below.',
            ),
            foreground='gray',
        ).grid(row=0, column=2, sticky='e', padx=(8, 0))

        # Assessment History sub-section
        ttk.Separator(body, orient='horizontal').grid(
            row=questions_end_row + 1, column=0, sticky='ew', pady=(16, 8))
        history_heading = ttk.Frame(body)
        history_heading.grid(row=questions_end_row + 2, column=0, sticky='ew', pady=(0, 4))
        ttk.Label(
            history_heading,
            text=self.tr('knowledge_audit.v2.assessment.history.heading', default='Assessment History'),
            font=('Segoe UI', 11, 'bold'),
        ).pack(side='left', padx=(0, 6))
        create_help_button(
            history_heading,
            on_click=self._show_assessment_history_help_popup,
            size='tiny',
        ).pack(side='left')

        sum_cols = ('id', 'date', 'assessor', 'avg_score', 'maturity', 'questions_answered')
        sum_heads = {
            'id': self.tr('knowledge_audit.v2.assessment.col.id', default='ID'),
            'date': self.tr('knowledge_audit.v2.assessment.col.date', default='Date'),
            'assessor': self.tr('knowledge_audit.v2.assessment.col.assessor', default='Assessor'),
            'avg_score': self.tr('knowledge_audit.v2.assessment.col.avg_score', default='Average Score'),
            'maturity': self.tr('knowledge_audit.v2.assessment.col.maturity', default='Maturity Level'),
            'questions_answered': self.tr('knowledge_audit.v2.assessment.col.questions_answered', default='Total Questions Answered'),
        }
        sum_wrap = ttk.Frame(body)
        sum_wrap.grid(row=questions_end_row + 3, column=0, sticky='nsew')
        sum_wrap.grid_columnconfigure(0, weight=1)
        sum_wrap.grid_rowconfigure(0, weight=1)
        body.grid_rowconfigure(questions_end_row + 3, weight=1)
        sum_tv = ttk.Treeview(sum_wrap, columns=sum_cols, show='headings', height=6, selectmode='browse')
        col_widths = {
            'id': 60, 'date': 150, 'assessor': 180,
            'avg_score': 120, 'maturity': 140, 'questions_answered': 200,
        }
        for col in sum_cols:
            sum_tv.heading(col, text=sum_heads[col])
            sum_tv.column(col, width=col_widths.get(col, 130), anchor='w', stretch=False)
        sum_tv.grid(row=0, column=0, sticky='nsew')
        sum_ys = ttk.Scrollbar(sum_wrap, orient='vertical', command=sum_tv.yview)
        sum_ys.grid(row=0, column=1, sticky='ns')
        sum_tv.configure(yscrollcommand=sum_ys.set)
        sum_tv.bind('<<TreeviewSelect>>', lambda _e: self._km_assessment_update_action_state(), add='+')
        sum_tv.bind('<Double-1>', lambda _e: self._km_assessment_open_selected(), add='+')
        self.km_q_summary_tree = sum_tv
        self.km_q_history_wrap = sum_wrap

        # Empty state for history
        self.km_q_history_empty_state = create_empty_state(
            body,
            icon='📋',
            title_key='knowledge_audit.v2.empty.history.title',
            body_key='knowledge_audit.v2.empty.history.body',
            tr_func=self.tr,
        )

        # Action bar for history (Open / Compare / Delete)
        history_actions = ttk.Frame(body)
        history_actions.grid(row=questions_end_row + 4, column=0, sticky='ew', pady=(6, 0))
        history_actions.grid_columnconfigure(3, weight=1)
        self.km_q_history_open_btn = ttk.Button(
            history_actions,
            text=self.tr('knowledge_audit.v2.assessment.btn.open', default='Open Assessment'),
            command=self._km_assessment_open_selected,
            state='disabled',
        )
        self.km_q_history_open_btn.grid(row=0, column=0, padx=(0, 6))
        self.km_q_history_compare_btn = ttk.Button(
            history_actions,
            text=self.tr('knowledge_audit.v2.assessment.btn.compare', default='Compare to Current'),
            command=self._km_assessment_compare_selected,
            state='disabled',
        )
        self.km_q_history_compare_btn.grid(row=0, column=1, padx=(0, 6))
        self.km_q_history_delete_btn = None
        role = self._current_user_role()
        if role == ROLES['ADMIN']:
            self.km_q_history_delete_btn = ttk.Button(
                history_actions,
                text=self.tr('knowledge_audit.v2.assessment.btn.delete', default='Delete Assessment'),
                command=self._km_assessment_delete_selected,
                state='disabled',
            )
            self.km_q_history_delete_btn.grid(row=0, column=2, padx=(0, 6))
        self.km_q_history_hint_lbl = ttk.Label(
            history_actions,
            text=self.tr('knowledge_audit.v2.hint.select_row', default='Select a row to act.'),
            foreground='gray',
        )
        self.km_q_history_hint_lbl.grid(row=0, column=3, sticky='w', padx=(8, 0))

        # Framework alignment footer note
        ttk.Label(
            body,
            text=self.tr(
                'knowledge_audit.v2.framework_note.questionnaire',
                default=(
                    'Framework alignment: Annex B §5 (Audit Questionnaire); Annex G '
                    '(Maturity Assessment). Results feed the Maturity Level on the Deployment page.'
                ),
            ),
            font=('Segoe UI', 9),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=questions_end_row + 5, column=0, sticky='w', pady=(16, 0))

        self._refresh_audit_questionnaire_summary()

    def _km_save_assessment(self):
        """Persist the current questionnaire form as a new assessment snapshot."""
        role = self._current_user_role()
        if role not in (ROLES['EDITOR'], ROLES['REVIEWER'], ROLES['ADMIN']):
            messagebox.showwarning(
                self._audit_t('dialog.access_denied', default='Access Denied'),
                self._audit_t('questionnaire.error.no_permission', default='You do not have permission to submit responses.'),
            )
            return
        if not hasattr(self, 'km_q_score_vars') or not self.km_q_score_vars:
            return
        actor_id = getattr(self, '_current_actor_id', lambda: None)()
        if not actor_id:
            messagebox.showwarning(
                self._audit_t('dialog.access_denied', default='Access Denied'),
                self._audit_t('questionnaire.error.no_permission', default='You do not have permission to submit responses.'),
            )
            return
        responses = {}
        for q_key, _q_text in _KM_MATURITY_QUESTIONS:
            score_var = self.km_q_score_vars.get(q_key)
            notes_var = self.km_q_notes_vars.get(q_key)
            if score_var is None:
                continue
            try:
                score = int(score_var.get())
            except Exception:
                score = 0
            notes = notes_var.get().strip() if notes_var is not None else ''
            responses[q_key] = {'score': score, 'notes': notes}

        # Also keep the per-question response log for backward compatibility
        # with tooling that still reads km_audit_questionnaire_responses.
        audit_date = date.today().isoformat()
        for q_key, q_text in _KM_MATURITY_QUESTIONS:
            entry = responses.get(q_key, {})
            score = entry.get('score', 0)
            notes = entry.get('notes', '')
            score_label = {0: 'N/A', 1: 'Initial', 2: 'Repeatable',
                           3: 'Defined', 4: 'Managed', 5: 'Optimizing'}.get(score, str(score))
            insert_km_questionnaire_response(
                respondent_actor_id=actor_id,
                question_key=q_key,
                question_text=q_text,
                response=score_label,
                score=score,
                notes=notes,
                audit_date=audit_date,
            )

        try:
            insert_km_audit_assessment(
                assessor_actor_id=actor_id,
                responses=responses,
            )
        except Exception as exc:
            messagebox.showerror(
                self.tr('common.dialog.error_title', default='Error'),
                str(exc),
            )
            return

        messagebox.showinfo(
            self._audit_t('questionnaire.submitted_title', default='Submitted'),
            self._audit_t(
                'questionnaire.submitted_message',
                default='All {count} responses saved for {date}.',
                count=len(_KM_MATURITY_QUESTIONS),
                date=audit_date,
            ),
        )
        self._refresh_audit_questionnaire_summary()

    def _km_reset_questionnaire(self):
        """Clear all radios (back to 3) and notes after confirmation."""
        if not hasattr(self, 'km_q_score_vars'):
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr(
                'knowledge_audit.v2.assessment.confirm.reset',
                default='Reset all answers? Unsaved progress will be lost.',
            ),
        ):
            return
        for var in self.km_q_score_vars.values():
            try:
                var.set(3)
            except Exception:
                pass
        for var in self.km_q_notes_vars.values():
            try:
                var.set('')
            except Exception:
                pass

    def _km_assessment_selected_id(self):
        tree = getattr(self, 'km_q_summary_tree', None)
        if tree is None or not hasattr(tree, 'selection'):
            return None
        sel = tree.selection()
        if not sel:
            return None
        values = tree.item(sel[0], 'values')
        if not values:
            return None
        try:
            return int(values[0])
        except (TypeError, ValueError):
            return None

    def _km_assessment_update_action_state(self):
        has_selection = self._km_assessment_selected_id() is not None
        for attr in ('km_q_history_open_btn', 'km_q_history_compare_btn', 'km_q_history_delete_btn'):
            btn = getattr(self, attr, None)
            if btn is not None:
                try:
                    btn.configure(state='normal' if has_selection else 'disabled')
                except tk.TclError:
                    pass
        hint = getattr(self, 'km_q_history_hint_lbl', None)
        if hint is not None:
            try:
                hint.grid_remove() if has_selection else hint.grid()
            except tk.TclError:
                pass

    def _km_assessment_open_selected(self):
        assessment_id = self._km_assessment_selected_id()
        if assessment_id is None:
            return
        try:
            entry = get_km_audit_assessment(assessment_id)
        except Exception:
            entry = None
        if entry is None:
            return
        self._km_assessment_show_detail_dialog(entry)

    def _km_assessment_show_detail_dialog(self, entry):
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        dlg.title(self.tr('knowledge_audit.v2.assessment.btn.open', default='Open Assessment'))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.resizable(False, True)
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        avg = entry.get('average_score') or 0.0
        _, mat_key = _maturity_level_for_score(avg)
        meta_lines = [
            (self.tr('knowledge_audit.v2.assessment.col.id', default='ID'), entry.get('id')),
            (self.tr('knowledge_audit.v2.assessment.col.date', default='Date'), entry.get('created_at') or ''),
            (
                self.tr('knowledge_audit.v2.assessment.col.assessor', default='Assessor'),
                entry.get('assessor_name')
                or self._audit_t('audit.actor_fallback', default='Actor #{id}', id=entry.get('assessor_actor_id')),
            ),
            (self.tr('knowledge_audit.v2.assessment.col.avg_score', default='Average Score'), f'{float(avg):.1f}'),
            (self.tr('knowledge_audit.v2.assessment.col.maturity', default='Maturity Level'), self.tr(mat_key, default='Initial')),
        ]
        meta_frame = ttk.Frame(outer)
        meta_frame.pack(fill='x', pady=(0, 8))
        for r, (label, value) in enumerate(meta_lines):
            ttk.Label(meta_frame, text=str(label) + ':', font=('Segoe UI', 10, 'bold')).grid(row=r, column=0, sticky='nw', padx=(0, 10), pady=2)
            ttk.Label(meta_frame, text=str(value), wraplength=480, justify='left').grid(row=r, column=1, sticky='w', pady=2)
        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(4, 8))

        responses = entry.get('responses') or {}
        body = ttk.Frame(outer)
        body.pack(fill='both', expand=True)
        body.grid_columnconfigure(2, weight=1)
        ttk.Label(body, text='Q', font=('Segoe UI', 9, 'bold')).grid(row=0, column=0, sticky='w', padx=(0, 6))
        ttk.Label(body, text=self._audit_t('questionnaire.score_label', default='Score:').rstrip(':'),
                  font=('Segoe UI', 9, 'bold')).grid(row=0, column=1, sticky='w', padx=(0, 6))
        ttk.Label(body, text=self._audit_t('questionnaire.notes_label', default='Notes:').rstrip(':'),
                  font=('Segoe UI', 9, 'bold')).grid(row=0, column=2, sticky='w')
        for q_idx, (q_key, q_text) in enumerate(_KM_MATURITY_QUESTIONS):
            r = q_idx + 1
            localized_q = self._audit_t(f'questionnaire.{q_key}', default=q_text)
            entry_data = responses.get(q_key, {}) if isinstance(responses, dict) else {}
            score = entry_data.get('score', '—') if isinstance(entry_data, dict) else '—'
            notes = entry_data.get('notes', '') if isinstance(entry_data, dict) else ''
            ttk.Label(body, text=f'Q{q_idx + 1}. {localized_q}', wraplength=380, justify='left').grid(row=r, column=0, sticky='nw', padx=(0, 6), pady=2)
            ttk.Label(body, text=str(score)).grid(row=r, column=1, sticky='nw', padx=(0, 6), pady=2)
            ttk.Label(body, text=str(notes), wraplength=320, justify='left', foreground='gray').grid(row=r, column=2, sticky='nw', pady=2)

        ttk.Button(
            outer,
            text=self.tr('knowledge_audit.v2.help.close', default='Close'),
            command=dlg.destroy,
        ).pack(anchor='e', pady=(10, 0))
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

    def _km_assessment_compare_selected(self):
        assessment_id = self._km_assessment_selected_id()
        if assessment_id is None:
            return
        try:
            entry = get_km_audit_assessment(assessment_id)
        except Exception:
            entry = None
        if entry is None:
            return
        responses = entry.get('responses') or {}
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        dlg = tk.Toplevel(parent)
        dlg.title(self.tr('knowledge_audit.v2.assessment.btn.compare', default='Compare to Current'))
        try:
            dlg.transient(parent)
        except tk.TclError:
            pass
        dlg.resizable(False, True)
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        ttk.Label(
            outer,
            text=self.tr('knowledge_audit.v2.assessment.btn.compare', default='Compare to Current'),
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 6))
        ttk.Label(outer, text=f"#{entry.get('id', '')} — {entry.get('created_at', '')}", foreground='gray').pack(anchor='w', pady=(0, 8))

        cols = ('q', 'past', 'current', 'delta')
        head = {
            'q': 'Question',
            'past': self.tr('knowledge_audit.v2.assessment.col.avg_score', default='Past'),
            'current': self.tr('knowledge_audit.v2.assessment.btn.compare', default='Current'),
            'delta': 'Δ',
        }
        wrap = ttk.Frame(outer)
        wrap.pack(fill='both', expand=True)
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        tv = ttk.Treeview(wrap, columns=cols, show='headings', height=10, selectmode='browse')
        widths = {'q': 360, 'past': 80, 'current': 90, 'delta': 60}
        for col in cols:
            tv.heading(col, text=head[col])
            tv.column(col, width=widths.get(col, 110), anchor='w', stretch=False)
        tv.grid(row=0, column=0, sticky='nsew')
        ys = ttk.Scrollbar(wrap, orient='vertical', command=tv.yview)
        ys.grid(row=0, column=1, sticky='ns')
        tv.configure(yscrollcommand=ys.set)

        for q_idx, (q_key, q_text) in enumerate(_KM_MATURITY_QUESTIONS):
            localized_q = self._audit_t(f'questionnaire.{q_key}', default=q_text)
            past = responses.get(q_key, {}).get('score') if isinstance(responses, dict) else None
            try:
                current = int(self.km_q_score_vars[q_key].get()) if q_key in (self.km_q_score_vars or {}) else None
            except Exception:
                current = None
            try:
                delta = (int(current) - int(past)) if (past is not None and current is not None) else None
            except (TypeError, ValueError):
                delta = None
            delta_str = ('+' + str(delta)) if (delta is not None and delta > 0) else (str(delta) if delta is not None else '—')
            tv.insert('', 'end', values=(
                f'Q{q_idx + 1}. {localized_q}',
                '—' if past is None else str(past),
                '—' if current is None else str(current),
                delta_str,
            ))

        ttk.Button(
            outer,
            text=self.tr('knowledge_audit.v2.help.close', default='Close'),
            command=dlg.destroy,
        ).pack(anchor='e', pady=(10, 0))
        try:
            dlg.grab_set()
        except tk.TclError:
            pass

    def _km_assessment_delete_selected(self):
        assessment_id = self._km_assessment_selected_id()
        if assessment_id is None:
            return
        if self._current_user_role() != ROLES['ADMIN']:
            return
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr(
                'knowledge_audit.v2.assessment.confirm.delete',
                default='Delete this assessment record?',
            ),
        ):
            return
        try:
            delete_km_audit_assessment(assessment_id)
        except Exception as exc:
            messagebox.showerror(
                self.tr('common.dialog.error_title', default='Error'),
                str(exc),
            )
            return
        self._refresh_audit_questionnaire_summary()

    def _show_assessment_history_help_popup(self):
        title = self.tr(
            'knowledge_audit.v2.assessment.history.help.title',
            default='About Assessment History',
        )
        body = self.tr(
            'knowledge_audit.v2.assessment.history.help.body',
            default=(
                'Assessment History is the longitudinal record of all maturity assessments saved over time. Use it to:\n\n'
                '- Track maturity evolution — Compare assessments year over year to verify improvement\n'
                '- Identify regressions — A drop in any dimension flags an attention area\n'
                '- Build evidence — Past assessments are part of the ISO 30401 audit trail\n'
                '- Support strategy revisions — Maturity trends inform the next Strategy version\n\n'
                'Maturity Level mapping (from Average Score):\n'
                '- 0.0–1.0 → Initial\n'
                '- 1.0–2.0 → Repeatable\n'
                '- 2.0–3.0 → Defined\n'
                '- 3.0–4.0 → Managed\n'
                '- 4.0–5.0 → Optimizing\n\n'
                "These levels feed the Deployment page's Maturity Assessment, which uses the latest assessment as the canonical maturity snapshot."
            ),
        )
        self._show_knowledge_audit_popup(title, body)

    def _refresh_audit_questionnaire_summary(self):
        if not hasattr(self, 'km_q_summary_tree'):
            return
        try:
            assessments = list_km_audit_assessments()
        except Exception:
            assessments = []
        self.km_q_summary_tree.delete(*self.km_q_summary_tree.get_children())
        for entry in assessments:
            avg = entry.get('average_score') or 0.0
            try:
                avg_f = float(avg)
            except (TypeError, ValueError):
                avg_f = 0.0
            _, mat_key = _maturity_level_for_score(avg_f)
            responses = entry.get('responses') or {}
            answered = sum(
                1 for v in responses.values()
                if isinstance(v, dict) and v.get('score') is not None
            ) if isinstance(responses, dict) else 0
            self.km_q_summary_tree.insert('', 'end', values=(
                entry.get('id', ''),
                entry.get('created_at', ''),
                entry.get('assessor_name')
                or self._audit_t('audit.actor_fallback', default='Actor #{id}', id=entry.get('assessor_actor_id')),
                f'{avg_f:.1f}',
                self.tr(mat_key, default='Initial'),
                answered,
            ))

        # Toggle empty state vs the table.
        if hasattr(self, 'km_q_history_empty_state') and hasattr(self, 'km_q_history_wrap'):
            if assessments:
                try:
                    self.km_q_history_empty_state.grid_remove()
                except tk.TclError:
                    pass
                try:
                    self.km_q_history_wrap.grid()
                except tk.TclError:
                    pass
            else:
                try:
                    self.km_q_history_wrap.grid_remove()
                except tk.TclError:
                    pass
                try:
                    # Place empty state in the same row as the history table.
                    grid_info = self.km_q_history_wrap.grid_info()
                    row = grid_info.get('row')
                    if row is not None:
                        self.km_q_history_empty_state.grid(row=int(row), column=0, sticky='nsew')
                except tk.TclError:
                    pass
        self._km_assessment_update_action_state()

    # ------------------------------------------------------------------
    # Help popups (page-level + per-tab + per-section)
    # ------------------------------------------------------------------

    _KA_PAGE_HELP_DEFAULT_TITLE = 'About Knowledge Audit'
    _KA_PAGE_HELP_DEFAULT_BODY = (
        'The Knowledge Audit page is the diagnostic engine of the KM framework. '
        "It assesses the health of your organization's knowledge system across multiple dimensions "
        'and produces actionable recommendations.\n\n'
        'Four tabs work together:\n\n'
        '- Audit Inputs — The main analytical view. Computes the Knowledge Health Score, surfaces gaps and risks across '
        'Coverage / Reviews / Dependencies / Search / Governance, and recommends concrete next actions.\n\n'
        '- Knowledge Map — A process-by-process inventory of who holds what knowledge, how critical it is, and how well-documented it currently is. '
        'This is the canonical knowledge mapping artifact required by Annex B.\n\n'
        '- Risk Register — Identified knowledge risks (knowledge loss, compliance gaps, inconsistency, duplication, access failure) with likelihood, impact, '
        'and status tracking. Required for ISO 30401 risk-based thinking.\n\n'
        '- Audit Questionnaire — A self-assessment instrument scoring KM maturity dimensions on a 0–5 scale. '
        'Used as input to the Maturity Assessment in the Deployment page.\n\n'
        'How to use this page:\n'
        'Run an audit periodically (typically quarterly or annually). Apply the Audit Filters to scope the assessment '
        '(Global / Institution / Department / Type). Review each section\'s findings, drill into the gaps, take the recommended actions, '
        'and re-run the audit at the next cadence to measure improvement. Audit results feed the Reports & Evidence pack and inform Strategy revisions.\n\n'
        'Framework alignment: ISO 30401 §6.1.2 (knowledge needs), §9.1 (monitoring, measurement, analysis, evaluation); '
        'EFQM Results criterion; Annex B (Knowledge Audit Toolkit) of the framework.'
    )

    _KA_TAB_HELP_DEFAULTS = {
        'audit_inputs': (
            'About Audit Inputs',
            (
                'The Audit Inputs tab is the main analytical workspace of the Knowledge Audit. '
                "Everything below is computed from the data already in the system; you don't enter audit data directly here — you analyze it.\n\n"
                'What the tab contains:\n'
                '- Knowledge Health Score — A 0–100% aggregate of all five audit dimensions. Color: green (≥80%), amber (60–79%), red (<60%).\n'
                '- Audit Filters — Scope the analysis to Global / a specific Institution / Department / Type / Status.\n'
                '- Knowledge Audit Summary — Five metric cards, one per audit dimension, showing the count of issues found.\n'
                '- Coverage & Gaps — Lists processes that lack a Knowledge Article or Decision Record.\n'
                '- Dependency Risk — Identifies actors who concentrate too many process roles or handoffs (single-point-of-failure candidates).\n'
                '- Search & Retrieval — Pairs user queries with their success rate and the number of matching assets, surfacing gap signals.\n'
                '- Governance & Quality — Lists Review Gaps (items past their next review date) and Governance Gaps (items with metadata or workflow issues).\n'
                '- Promoted Feedback Inputs — Feedback items that have been promoted to audit-level disposition, with rationale.\n'
                '- Recommendations — Algorithmically-generated next-action banners with severity tags and direct navigation links.\n\n'
                'How to read this tab:\n'
                'Top-down. Start with the Health Score, drill into the worst-performing summary card, take the recommended actions, and re-run.'
            ),
        ),
        'knowledge_map': (
            'About the Knowledge Map',
            (
                'The Knowledge Map is the canonical inventory of who holds what knowledge in the organization, mapped to processes.\n\n'
                'Each entry has:\n'
                '- Process — The business process the knowledge supports\n'
                '- Domain — The knowledge domain (e.g., Tax law, HR policies, IT architecture)\n'
                '- Holder — The actor who currently holds this knowledge\n'
                '- Criticality — How important the knowledge is (Critical / Important / Low)\n'
                '- Current State — How well-documented it is (Tacit Only / Partially Documented / Documented)\n'
                '- Capture Priority — How urgently capture work is needed (High / Medium / Low)\n\n'
                'Use this tab to:\n'
                '- Identify Tacit Only + Critical entries — these are the highest-priority capture targets\n'
                '- Identify single-holder entries on Critical processes — these are dependency risks\n'
                '- Track progress over time as items move from Tacit Only to Partially Documented to Documented\n\n'
                "Framework alignment: Annex B §3 (Process-Knowledge Mapping). The Knowledge Map is the input to the Capture Wizard backlog and the Strategy's Priority Domains."
            ),
        ),
        'risk_register': (
            'About the Risk Register',
            (
                'The Risk Register tracks identified knowledge-related risks with their likelihood, impact, and current status.\n\n'
                'Each risk has:\n'
                '- Domain — The area of risk (Tax Expertise, SOPs, Templates, Search, Access, etc.)\n'
                '- Description — The specific risk statement\n'
                '- Type — Knowledge Loss / Compliance Gap / Inconsistency / Duplication / Access Failure\n'
                '- Likelihood — Low / Medium / High\n'
                '- Impact — Low / Medium / High\n'
                '- Status — Open / Accepted / Mitigated / Closed\n\n'
                'Risk types explained:\n'
                '- Knowledge Loss — A holder may leave or become unavailable, taking critical tacit knowledge with them\n'
                '- Compliance Gap — Outdated or missing knowledge causes regulatory non-conformance\n'
                '- Inconsistency — Naming, structure, or content varies across the repository, hurting findability\n'
                '- Duplication — Multiple sources of truth for the same knowledge create maintenance burden and confusion\n'
                '- Access Failure — Restricted access blocks legitimate users from getting work done\n\n'
                'Risk lifecycle:\n'
                'Open → Accepted (consciously tolerated, with rationale) OR Mitigated (action taken to reduce) OR Closed (no longer applicable).\n\n'
                'Framework alignment: ISO 30401 §6.1.1 (risks and opportunities), ISO 9001 §6.1 (risk-based thinking), Annex B §4 (Risk Register).'
            ),
        ),
        'questionnaire': (
            'About the Audit Questionnaire',
            (
                "The Audit Questionnaire is a self-assessment instrument that scores your organization's KM maturity across multiple dimensions.\n\n"
                'Scale:\n'
                '- 0 — Not applicable / not yet considered\n'
                '- 1 — Initial / ad hoc — done occasionally, no consistent approach\n'
                '- 2 — Repeatable — done in some areas, basic patterns in place\n'
                '- 3 — Defined — documented, communicated, applied across most areas\n'
                '- 4 — Managed — measured with KPIs, systematically improved\n'
                '- 5 — Optimizing — embedded in culture, continuously refined\n\n'
                'How to use:\n'
                '1. Score each statement honestly — over-scoring defeats the purpose\n'
                '2. Add Notes for context (especially when scoring 0 or 5)\n'
                '3. Save the assessment to capture a maturity snapshot\n'
                '4. Compare to past assessments to track maturity evolution\n'
                "5. Feed the highest-impact low scores into the Strategy's improvement priorities\n\n"
                'Cadence:\n'
                'Run a full questionnaire annually. Run targeted dimension reassessments quarterly when an improvement initiative is underway.\n\n'
                'Framework alignment: Annex B §5 (Audit Questionnaire), Annex G (Maturity Assessment) — questionnaire results feed the Maturity Level computed on the Deployment page.'
            ),
        ),
    }

    _KA_SECTION_HELP_DEFAULTS = {
        'health_score': (
            'About the Knowledge Health Score',
            (
                'The Knowledge Health Score is a 0–100% aggregate of the five audit dimensions:\n\n'
                '- Coverage (weight 25%) — Percentage of processes with both a Knowledge Article and a Decision Record\n'
                '- Reviews (weight 20%) — Percentage of published items that are NOT overdue for periodic review\n'
                '- Dependencies (weight 20%) — Percentage of actors below the single-point-of-failure threshold\n'
                '- Search (weight 15%) — Average success rate of recent search queries\n'
                '- Governance (weight 20%) — Percentage of items without metadata or workflow integrity issues\n\n'
                'Color thresholds:\n'
                '- Green (≥80%) — Healthy\n'
                '- Amber (60–79%) — Needs work\n'
                '- Red (<60%) — Critical\n\n'
                "The score is computed live whenever you change Audit Filters. It is NOT a benchmark against other organizations; "
                "it is your organization's current state against its own ideal."
            ),
        ),
        'filters': (
            'About Audit Filters',
            (
                'Filters scope the entire Audit Inputs analysis. Changing a filter recomputes the Health Score, all summary metrics, '
                'and all drill-down tables on this tab.\n\n'
                '- Scope — Global (whole organization) / Institution / Department. Sets the breadth.\n'
                '- Institution — Specific institution to analyze (when Scope = Institution).\n'
                '- Department — Specific department (when Scope = Department).\n'
                '- Type — Filter to specific knowledge asset types (KA / ADR / SOP / etc.) or processes only.\n'
                '- Status — Filter to specific lifecycle states (Draft / Under Review / Published / Archived).\n\n'
                'Tip: Run a Global audit first to see overall health, then drill down to the worst-performing institution or department.'
            ),
        ),
        'summary_cards': (
            'About the Audit Summary Cards',
            (
                'The five summary cards each surface one audit dimension\'s issue count.\n\n'
                '- Coverage Gaps — Processes missing a Knowledge Article or Decision Record. Indicates documentation debt.\n'
                '- Overdue Reviews — Published items past their Next Review Date. Indicates governance debt.\n'
                '- Dependency Risks — Actors with too many process roles or handoffs (single-point-of-failure candidates). Indicates resilience risk.\n'
                '- Search-Supply Gaps — User search queries with low success rate or no matching assets. Indicates retrievability or content gaps.\n'
                '- Governance Integrity — Items with metadata, workflow, or naming issues. Indicates quality discipline gaps.\n\n'
                'Click into the corresponding section below to see the specific items flagged, then take the recommended action.'
            ),
        ),
        'coverage_gaps': (
            'About Coverage & Gaps',
            (
                'This section drills into Coverage Gaps — processes that lack proper documentation.\n\n'
                'Each row is a process, with:\n'
                '- PID — Process ID\n'
                '- Process — Process name\n'
                '- Department — Owning department\n'
                '- Has Knowledge Article — Whether the process has at least one published KA\n'
                '- Has Decision Record — Whether the process has at least one ADR documenting key decisions\n'
                '- Coverage Status — Computed status based on the above\n\n'
                'Action buttons:\n'
                '- Open Process — Navigate to the Processes page with this process pre-selected\n'
                '- Create Knowledge Article — Open the Capture Wizard with KA type pre-selected and process linked\n'
                '- Create Decision Record — Open the Capture Wizard with ADR type pre-selected'
            ),
        ),
        'dependency_risk': (
            'About Dependency Risk',
            (
                'This section identifies actors with concentrated knowledge ownership — single-point-of-failure candidates.\n\n'
                'Each row shows:\n'
                '- Actor — The person being analyzed\n'
                '- Process Count — Number of distinct processes they own a role on\n'
                '- Task Count — Number of process tasks assigned to them\n'
                '- Handoffs In/Out — Number of handoffs they receive/originate\n'
                '- Risk Note — Computed signal:\n'
                "  - 'Single-point candidate' — High concentration; they should be cross-trained or redundancy planned\n"
                "  - 'Monitor load' — Above-average concentration; watch for change\n"
                '  - blank — Within normal range\n\n'
                'Recommended actions for Single-point candidates:\n'
                '1. Schedule a knowledge capture session (Capture Wizard)\n'
                "2. Identify a backup actor and assign them as RACI 'Responsible' alongside\n"
                '3. Document tacit knowledge into formal SOPs and AARs'
            ),
        ),
        'search_retrieval': (
            'About Search & Retrieval',
            (
                'This section pairs actual user search queries with their success rate, surfacing where the repository fails users.\n\n'
                'Each row shows:\n'
                '- Query — The search term users entered\n'
                '- Search Count — Number of times this query was issued\n'
                '- Success Rate — Percentage of those searches that the user clicked into a result\n'
                '- Matching Assets — Number of assets currently matching this query\n'
                '- Gap Signal — Computed signal:\n'
                "  - 'Critical' — Low success rate AND high search count (users repeatedly fail)\n"
                "  - 'Monitor' — Mixed signals; watch\n"
                "  - 'OK' — Healthy retrieval\n\n"
                'Recommended actions for Critical signals:\n'
                '1. Check whether matching assets exist but are misclassified or poorly titled\n'
                '2. If no asset exists, this is a content gap — add to Capture backlog\n'
                '3. If assets exist but search misses them, improve metadata, tags, or synonyms'
            ),
        ),
        'governance_quality': (
            'About Governance & Quality',
            (
                'This section surfaces governance debt across two tables:\n\n'
                'Review Gaps — Items past their Next Review Date. Each row shows Type / ID / Title / Owner / Validator / Next Review Date / Gap Type. '
                'Acting on these items keeps the repository trustworthy.\n\n'
                'Governance Gaps — Items with metadata, workflow, or naming issues. Each row shows Type / ID / Title / Status / Gap Type / Age / Assigned To. '
                'Common gap types:\n'
                "- 'Orphaned owner/validator' — The assigned actor no longer exists or has no permission\n"
                "- 'Stale draft' — Draft has not progressed for >90 days\n"
                "- 'Missing metadata' — Required fields like Classification or Effective Date are blank\n"
                "- 'Stuck in review' — Item has been Under Review beyond SLA\n\n"
                'Action buttons:\n'
                "- Open Item — Navigate to the item's edit page\n"
                '- Open Review Calendar — Switch to Review & Approve → Review Calendar tab\n'
                '- Open Governance — Switch to Review & Approve → Decisions tab\n'
                '- Open Validation Queue — Switch to Review & Approve → Validation Queue tab\n'
                '- Open Admin — Switch to Administration page (for orphaned actor fixes)'
            ),
        ),
        'promoted_feedback': (
            'About Promoted Feedback Inputs',
            (
                "Feedback Inputs become 'Promoted' when audit-level review determines they signal a systemic issue worth tracking at the audit level "
                '(not just resolving as individual feedback).\n\n'
                'Each row shows:\n'
                '- Feedback ID — Reference to the original feedback item\n'
                '- Category — Type of issue surfaced\n'
                '- Title — Short title from the original feedback\n'
                '- Promotion Status — Why it was promoted (Pattern / Strategic / Cross-cutting)\n'
                '- Audit Disposition — How the audit team has positioned it (Watch / Investigate / Action / Closed)\n'
                '- Owner — Audit team member responsible\n'
                '- Rationale — Why the audit team promoted this feedback\n'
                '- Created / Updated dates\n\n'
                'Why this matters:\n'
                'Most feedback resolves at the operational level (Sharing & Culture → Feedback / Improvement). '
                'But some feedback reveals deeper systemic patterns — those get promoted here for cross-cycle tracking. '
                "This is the audit team's input mechanism distinct from operational feedback handling."
            ),
        ),
        'recommendations': (
            'About Recommendations',
            (
                'Recommendations are algorithmically generated next-action banners based on the audit findings above.\n\n'
                'Severity tags:\n'
                '- [High] — Red banner; act immediately\n'
                '- [Medium] — Amber banner; act this cycle\n'
                '- [Low] — Blue banner; act when capacity allows\n\n'
                'Each banner includes:\n'
                "- A specific recommendation tied to a finding (e.g., 'Diversify assignments for 1 dependency-risk actors/process zones')\n"
                '- A direct navigation link to the relevant page where the action can be taken\n\n'
                'How recommendations are generated:\n'
                'A rules engine evaluates the dimensional findings and produces recommendations when thresholds are crossed. Examples:\n'
                "- Dependency Risk single-point candidate count > 0 → 'Diversify assignments...'\n"
                "- Governance Gap count > threshold → 'Clean governance integrity issues...'\n"
                "- Coverage Gap on Critical process → 'Capture critical process X...'\n"
                "- Search-Supply gap with high count → 'Investigate search query X...'\n\n"
                "Recommendations are not exhaustive. Review the underlying findings as well — some issues need human judgment that rules can't surface."
            ),
        ),
    }

    def _show_knowledge_audit_help_popup(self):
        title = self.tr(
            'knowledge_audit.v2.help.page.title',
            default=self._KA_PAGE_HELP_DEFAULT_TITLE,
        )
        body = self.tr(
            'knowledge_audit.v2.help.page.body',
            default=self._KA_PAGE_HELP_DEFAULT_BODY,
        )
        self._show_knowledge_audit_popup(title, body)

    def _show_knowledge_audit_tab_help_popup(self, slug):
        descriptor = self._KA_TAB_HELP_DEFAULTS.get(slug)
        if not descriptor:
            return
        default_title, default_body = descriptor
        title = self.tr(f'knowledge_audit.v2.help.{slug}.title', default=default_title)
        body = self.tr(f'knowledge_audit.v2.help.{slug}.body', default=default_body)
        self._show_knowledge_audit_popup(title, body)

    def _show_knowledge_audit_section_help_popup(self, slug):
        descriptor = self._KA_SECTION_HELP_DEFAULTS.get(slug)
        if not descriptor:
            return
        default_title, default_body = descriptor
        title = self.tr(f'knowledge_audit.v2.help.{slug}.title', default=default_title)
        body = self.tr(f'knowledge_audit.v2.help.{slug}.body', default=default_body)
        self._show_knowledge_audit_popup(title, body)

    def _show_knowledge_audit_popup(self, title, body):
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
            text=self.tr('knowledge_audit.v2.help.close', default='Close'),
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
