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
import logging
from collections import Counter, defaultdict
from pathlib import Path
from datetime import datetime, date, timedelta

from database import ROLES, AssetVersionConflict
from data.repositories.governance_repo import (
    get_governance_asset_rows,
    get_governance_process_rows,
    get_review_comments,
)
from database import (
    insert_governance_decision,
    list_governance_decisions,
    update_governance_decision,
    insert_governance_meeting,
    list_governance_meetings,
    update_governance_meeting,
    list_raci_matrix,
    update_raci_entry,
    insert_raci_entry,
    delete_raci_entry,
)
from data.repositories.task_repo import get_access_groups, get_all_employees
from services.asset_service import (
    get_knowledge_asset,
    mark_knowledge_asset_reviewed,
    update_knowledge_asset_status,
)
from services.evidence_service import (
    build_item_evidence_payload as build_item_evidence,
    export_item_evidence_file as export_item_evidence,
    load_item_timeline as get_item_timeline,
)
from services.governance_service import build_review_calendar as build_review_calendar_rows
from services.process_service import get_process_by_id, mark_process_reviewed, update_process_status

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
from governance import (
    can_approve_publish,
    can_publish_asset,
    can_request_changes_entity,
    can_view_asset,
    can_view_process,
    explain_approve_publish,
    get_current_user,
)
from services.workflows.process_wizard import process_wizard_quality_report, process_wizard_auto_number
from ui_shared.forms.process_fields import get_process_field_options, bind_institution_department, build_process_governance_fields
from policy.navigation_policy import can_role_access_page, can_view_page, can_view_tab, get_allowed_pages, get_allowed_tabs
from ui_components.task_editor_dialog import open_task_editor
from ui_components.design_system import (
    create_empty_state,
    create_help_button,
    create_page_header,
)
from ui_infra.ui_safe import safe_get_current_tab_name, widget_exists
from ui_components.scrollable_frame import ScrollableFrame
from ui_shared.tokens import SPACING, SECTION_GAP, CARD_GAP, MIN_WINDOW_SIZE, make_section, make_card
from ui_infra.interaction_messages import (
    access_denied_text,
    action_unavailable_text,
    item_missing_text,
    stale_action_text,
)


PADX, PADY = 12, 8
LOGGER = logging.getLogger(__name__)


class GovernancePageMixin:
    _GOV_ASSET_FIELD_KEYS = frozenset({
        'asset_type', 'title', 'status', 'classification', 'process_id',
        'owner_actor_id', 'validator_actor_id', 'effective_date',
        'review_frequency_months', 'next_review_date', 'tags', 'version',
    })

    _GOV_EVIDENCE_FIELD_KEYS = frozenset({
        'status', 'version', 'owner', 'validator', 'effective_date',
        'next_review_date', 'review_frequency_months', 'last_reviewed_at',
        'approved_at', 'created_at', 'updated_at', 'supersedes_process_id',
        'latest_action', 'latest_actor', 'latest_ts', 'id', 'asset_type',
        'title', 'classification', 'access_group_id', 'institution',
        'department',
    })

    def _gov_t(self, key, default=None, **kwargs):
        return self.tr(f'governance.{key}', default=default, **kwargs)

    _GOV_TYPES = ('All', 'Process', 'ADR', 'KA', 'SOP', 'FAQ', 'CHECKLIST', 'AAR')
    _GOV_RANGES = ('All', 'This week', 'Next 30 days', 'This month', 'Custom')

    def _gov_label(self, code):
        if code in ('Under Review', 'Published'):
            return self.tr_status(code)
        return self._gov_t('option.' + code.lower().replace(' ', '_'), default=code)

    def _gov_options(self, choices):
        return [self._gov_label(code) for code in choices]

    def _gov_code(self, label):
        choices = (*self._GOV_TYPES, *self._GOV_RANGES, *CLASSIFICATIONS)
        return next((code for code in choices if self._gov_label(code) == label), label)

    def _gov_asset_field_label(self, key):
        fallback = key.replace('_', ' ').title()
        if key in self._GOV_ASSET_FIELD_KEYS:
            return self.tr(f'governance.asset.field.{key}', default=fallback)
        return fallback

    def _gov_evidence_field_label(self, key):
        fallback = key.replace('_', ' ').title()
        if key in self._GOV_EVIDENCE_FIELD_KEYS:
            return self.tr(f'governance.evidence.field.{key}', default=fallback)
        return fallback

    def show_governance(self, tab_name='Validation Queue'):
        tab_aliases = {
            'Validation Queue': 'Validation Queue',
            'Review Calendar': 'Review Calendar',
            'Decisions': 'Decisions',
            'Meetings': 'Meetings',
            'RACI Matrix': 'RACI Matrix',
        }
        target = tab_aliases.get(tab_name, 'Validation Queue')
        self.show_page('Governance')
        if not hasattr(self, 'governance_tab_ids'):
            return
        if not can_view_tab(self._current_user_role(), 'Governance', target):
            allowed_tabs = get_allowed_tabs(self._current_user_role(), 'Governance')
            target = allowed_tabs[0] if allowed_tabs else None
            if not target:
                self.show_page(self._first_allowed_page())
                return
        tab_id = self.governance_tab_ids.get(target)
        if tab_id:
            self.governance_notebook.select(tab_id)
            self._ensure_governance_tab_built(target)
            self._refresh_governance_tab(target)

    def _build_governance_page(self, frm):
        frm.grid_rowconfigure(2, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, columnspan=2, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        header = create_page_header(
            header_row,
            title_key='governance.intro.title',
            subtitle_key='governance.intro.subtitle',
            tr_func=self.tr,
        )
        header.grid(row=0, column=0, sticky='ew')

        page_help_btn = create_help_button(
            header_row,
            on_click=self._show_review_approve_page_help_popup,
        )
        page_help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 12), pady=8)
        Tooltip(page_help_btn, self.tr('review_approve.v2.page_help_title', default='About Review & Approve'))

        self.governance_notebook = ttk.Notebook(frm)
        self.governance_notebook.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=(0, PADY))

        tab_names = get_allowed_tabs(self._current_user_role(), 'Governance')
        self.governance_tab_ids = {}
        self.governance_tab_frames = {}
        self.governance_tab_built = {}
        for tab_name in tab_names:
            tab_frame = ttk.Frame(self.governance_notebook)
            tab_frame.grid_rowconfigure(0, weight=1)
            tab_frame.grid_columnconfigure(0, weight=1)
            localized_tab = self._gov_t(f"tab.{tab_name.lower().replace(' ', '_').replace('/', '_')}", default=tab_name)
            self.governance_notebook.add(tab_frame, text=localized_tab)
            tab_id = self.governance_notebook.tabs()[-1]
            self.governance_tab_ids[tab_name] = tab_id
            self.governance_tab_frames[tab_name] = tab_frame
            self.governance_tab_built[tab_name] = False

        default_tab = 'Validation Queue' if 'Validation Queue' in self.governance_tab_ids else (tab_names[0] if tab_names else None)
        if default_tab:
            self._ensure_governance_tab_built(default_tab)
        self.governance_notebook.bind('<<NotebookTabChanged>>', self._on_governance_tab_changed)

    def _current_governance_tab_name(self):
        tab_name = safe_get_current_tab_name(getattr(self, 'governance_notebook', None), getattr(self, 'governance_tab_ids', {}))
        if not tab_name:
            LOGGER.debug('[ui-safe] current Governance tab unavailable')
            return None
        return tab_name

    def _show_review_approve_page_help_popup(self):
        title = self.tr(
            'review_approve.v2.page_help_title',
            default='About Review & Approve',
        )
        body = self.tr(
            'review_approve.v2.page_help_body',
            default=(
                'This page is the governance hub for Knowledge Management. '
                'It brings together five workflows in one place:\n\n'
                '- Validation Queue — Review items submitted for publication. Decide whether to '
                'approve, request changes, or flag exceptions before items become published knowledge.\n\n'
                '- Review Calendar — Track post-publication periodic reviews. Published items have a '
                'Next Review Date; this calendar shows what is due, overdue, or upcoming so reviewers '
                'can keep content fresh.\n\n'
                '- Decisions — Record formal governance decisions made by the KM Committee or sponsors. '
                'Each decision has an owner, due date, and status, providing a traceable audit trail of '
                'how the framework is steered.\n\n'
                '- Meetings — Log governance meeting rhythms (weekly triage, monthly KPI review, '
                'quarterly maturity assessment). This is the operational heartbeat of the KM Committee.\n\n'
                '- RACI Responsibility Matrix — Define who is Responsible, Accountable, Consulted, and '
                'Informed for each KM activity. This is the canonical role definition for the framework.\n\n'
                'Together these five tabs implement the governance layer of the KM framework, in '
                'alignment with ISO 30401 leadership and ISO 9001 management responsibility requirements.'
            ),
        )
        self._show_review_approve_help_popup(title, body)

    def _show_review_approve_tab_help_popup(self, tab_key):
        slug_map = {
            'Validation Queue': 'validation_queue',
            'Review Calendar': 'review_calendar',
            'Decisions': 'decisions',
            'Meetings': 'meetings',
            'RACI Matrix': 'raci',
        }
        slug = slug_map.get(tab_key)
        if not slug:
            return
        defaults = self._review_approve_tab_help_defaults().get(slug, {})
        title = self.tr(
            f'review_approve.v2.tab_help.{slug}.title',
            default=defaults.get('title', ''),
        )
        body = self.tr(
            f'review_approve.v2.tab_help.{slug}.body',
            default=defaults.get('body', ''),
        )
        self._show_review_approve_help_popup(title, body)

    def _review_approve_tab_help_defaults(self):
        return {
            'validation_queue': {
                'title': 'About the Validation Queue',
                'body': (
                    'The Validation Queue lists items that have been submitted for pre-publication '
                    'review by the assigned Validator. This is where governance decisions about '
                    'whether to publish are made.\n\n'
                    'How items get here:\n'
                    'An owner submits a draft Process or Knowledge Asset for review. The item moves '
                    "to 'Under Review' status and appears in the Validation Queue of its assigned "
                    'Validator.\n\n'
                    'Filters:\n'
                    '- Type — Process or Knowledge Asset\n'
                    '- Status — Under Review (default), Returned for Changes, etc.\n'
                    '- Classification — Internal, Confidential, Restricted\n'
                    '- Only items assigned to me — Hide items assigned to other validators\n'
                    '- Age (days) — How long the item has been waiting. Items older than the SLA '
                    'need attention.\n\n'
                    'Actions:\n'
                    '- Open — View full item details\n'
                    '- Approve Publish — Move item to Published status\n'
                    '- Request Changes — Send the item back to the owner with comments\n'
                    '- Mark Reviewed (Periodic) — Confirm a periodic review without changing '
                    'publication status\n\n'
                    'Exports:\n'
                    '- Export Queue Report — Snapshot of the current queue for offline review\n'
                    '- Export Returned for Changes — Items sent back to owners\n'
                    '- Export Stuck/Exception — Items past SLA or with workflow issues, used as '
                    'evidence for governance review.\n\n'
                    'The Validation Queue is the gate between draft work and published knowledge assets.'
                ),
            },
            'review_calendar': {
                'title': 'About the Review Calendar',
                'body': (
                    'The Review Calendar tracks post-publication periodic reviews. Every published '
                    'item has a Next Review Date set when it was approved (typically 6 or 12 months '
                    'out). This calendar shows you what is due.\n\n'
                    'Two sections:\n'
                    '- Overdue Reviews — Items past their Next Review Date. These are governance '
                    'debt and must be reviewed promptly to keep the repository trustworthy.\n'
                    '- Upcoming Reviews — Items due in the near future, sorted by date.\n\n'
                    'Filters:\n'
                    '- Range / From / To — Limit the calendar window\n'
                    '- Type — Filter by Process or Knowledge Asset type\n'
                    '- Status — Typically Published (the only items eligible for periodic review)\n'
                    '- Only assigned to me — Hide reviews assigned to others\n\n'
                    'Actions:\n'
                    '- Open — View the item\n'
                    '- Mark Reviewed — Confirm the periodic review is complete and reset the Next '
                    'Review Date\n\n'
                    'Why this matters:\n'
                    'Periodic review is a core requirement of ISO 30401 and ISO 9001 — published '
                    'knowledge must remain current and accurate. The Review Calendar is the '
                    'operational tool that makes periodic review visible and trackable.'
                ),
            },
            'decisions': {
                'title': 'About Decisions',
                'body': (
                    'The Decisions log records formal governance decisions made by the KM Committee '
                    'or sponsors. Each decision has an ID, date, summary, owner, due date, and status.\n\n'
                    'When to record a decision:\n'
                    '- A KM Committee meeting reaches a formal conclusion (e.g., '
                    "'Approve KM Strategy 2026', 'Standardize asset templates')\n"
                    '- A sponsor approves a policy change\n'
                    '- An exception is granted\n'
                    '- Any choice that should be traceable in an audit\n\n'
                    'Status lifecycle:\n'
                    '- Open — Decision recorded, action not yet started\n'
                    '- In Progress — Owner is executing the decision\n'
                    '- Closed — Decision implemented and verified\n\n'
                    'Why this matters:\n'
                    'This log provides the audit trail required by ISO 30401 (leadership) and '
                    'ISO 9001 (management responsibility). It also feeds into the Reports & Evidence '
                    'pack for periodic governance review.'
                ),
            },
            'meetings': {
                'title': 'About Meetings',
                'body': (
                    'The Meetings log records governance meeting rhythms. The framework defines '
                    'three standard cadences:\n\n'
                    '- Weekly — Quick triage: review queue, blockers, tactical decisions\n'
                    '- Monthly — KPI review, capture progress, asset additions\n'
                    '- Quarterly — Maturity assessment, strategy alignment, policy updates\n\n'
                    'Each meeting entry captures:\n'
                    '- Type (Weekly / Monthly / Quarterly)\n'
                    '- Scheduled date and Held date (the gap reveals execution discipline)\n'
                    '- Summary (key topics, decisions, action items)\n\n'
                    'Why this matters:\n'
                    'Governance discipline is measured by the regularity of meetings actually held — '
                    'not just scheduled. Auditors and ISO 30401 assessors look for evidence that the '
                    'KM Committee operates on a consistent rhythm. The Meetings log is that evidence.'
                ),
            },
            'raci': {
                'title': 'About the RACI Matrix',
                'body': (
                    'The RACI Matrix defines who does what for each KM activity. It is the canonical '
                    'role definition for the framework.\n\n'
                    'What R/A/C/I mean:\n'
                    '- R — Responsible: The person who does the work. Multiple people can be Responsible.\n'
                    '- A — Accountable: The single person who owns the outcome and signs off. There '
                    'must be exactly one Accountable per activity.\n'
                    '- C — Consulted: Subject matter experts whose input is sought before the work '
                    'is done. Two-way dialogue.\n'
                    '- I — Informed: Stakeholders kept up to date on progress or decisions. One-way '
                    'communication.\n\n'
                    'How to read the matrix:\n'
                    "Each row is a KM activity (e.g., 'Run knowledge audit'). Each column is a "
                    'governance role (Sponsor, KM Lead, Process Owner, etc.). The cell tells you the '
                    "role's involvement in that activity.\n\n"
                    'Why this matters:\n'
                    'RACI prevents the two most common governance failures: tasks that fall through '
                    'the cracks (no R) and decisions that stall (no clear A). It is required '
                    'evidence for ISO 30401 leadership clauses and is referenced in Annex A of the '
                    'framework.'
                ),
            },
        }

    def _show_review_approve_help_popup(self, title, body):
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
            height=24,
            width=78,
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
            text=self.tr('review_approve.v2.help_close', default='Close'),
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
        except Exception:
            pass
    def _on_governance_tab_changed(self, _event=None):
        tab_name = self._select_allowed_tab(self.governance_notebook, self.governance_tab_ids, 'Governance', 'Validation Queue')
        if not tab_name:
            LOGGER.debug('[ui-safe] skip Governance tab change: tab unavailable')
            return
        self._ensure_governance_tab_built(tab_name)
        self._refresh_governance_tab(tab_name)

    def _ensure_governance_tab_built(self, tab_name):
        if self.governance_tab_built.get(tab_name):
            return
        frame = self.governance_tab_frames[tab_name]
        if tab_name == 'Validation Queue':
            content = ttk.Frame(frame, padding=(PADX, 4))
            content.grid(row=0, column=0, sticky='nsew')
            content.grid_columnconfigure(0, weight=1)
            content.grid_rowconfigure(3, weight=1)

            title_row = ttk.Frame(content)
            title_row.grid(row=0, column=0, sticky='ew')
            title_row.grid_columnconfigure(2, weight=1)
            ttk.Label(title_row, text=self._gov_t('validation.title', default='Validation Queue'), style='Title.TLabel').grid(row=0, column=0, sticky='w', padx=(0, 6))
            create_help_button(
                title_row,
                on_click=lambda: self._show_review_approve_tab_help_popup('Validation Queue'),
            ).grid(row=0, column=1, sticky='w')
            ttk.Label(content, text=self._gov_t('validation.subtitle', default='Items awaiting pre-publication decision by assigned reviewer.'), style='Muted.TLabel').grid(row=1, column=0, sticky='w', pady=(0, 2))

            filters = ttk.Frame(content)
            filters.grid(row=2, column=0, sticky='ew', pady=(0, 2))
            for idx in range(10):
                filters.grid_columnconfigure(idx, weight=0)
            filters.grid_columnconfigure(8, weight=1)

            ttk.Label(filters, text=self._gov_t('filter.type', default='Type')).grid(row=0, column=0, sticky='w', padx=(0, 6))
            self.gov_type_var = tk.StringVar(value=self._gov_label('All'))
            ttk.Combobox(filters, textvariable=self.gov_type_var, state='readonly', values=self._gov_options(self._GOV_TYPES), width=12).grid(row=0, column=1, padx=(0, 8))

            ttk.Label(filters, text=self._gov_t('filter.status', default='Status')).grid(row=0, column=2, sticky='w', padx=(0, 6))
            self.gov_status_var = tk.StringVar(value=self._gov_label('Under Review'))
            ttk.Combobox(filters, textvariable=self.gov_status_var, state='readonly', values=self._gov_options(['Under Review']), width=16).grid(row=0, column=3, padx=(0, 8))

            ttk.Label(filters, text=self._gov_t('filter.classification', default='Classification')).grid(row=0, column=4, sticky='w', padx=(0, 6))
            self.gov_class_var = tk.StringVar(value=self._gov_label('All'))
            ttk.Combobox(filters, textvariable=self.gov_class_var, state='readonly', values=self._gov_options(['All', *CLASSIFICATIONS]), width=16).grid(row=0, column=5, padx=(0, 8))

            self.gov_only_mine_var = tk.BooleanVar(value=False)
            ttk.Checkbutton(filters, text=self._gov_t('filter.only_mine', default='Only items assigned to me'), variable=self.gov_only_mine_var).grid(row=0, column=6, padx=(4, 12))

            self.gov_queue_badge_var = tk.StringVar(value=self._gov_t('status.ready', default='Ready'))
            ttk.Label(filters, textvariable=self.gov_queue_badge_var, style='Muted.TLabel').grid(row=0, column=7, sticky='w')
            ttk.Button(filters, text=self._gov_t('action.export_queue', default='Export Queue Report'), command=lambda: self.export_governance_queue_report('Validation Queue')).grid(row=0, column=8, sticky='e', padx=(0, 8))
            ttk.Button(filters, text=self._gov_t('action.refresh', default='Refresh'), command=self.refresh_governance_queue).grid(row=0, column=9, sticky='e')

            table_wrap = ttk.Frame(content)
            table_wrap.grid(row=3, column=0, sticky='nsew')
            table_wrap.grid_rowconfigure(0, weight=1)
            table_wrap.grid_columnconfigure(0, weight=1)

            cols = ('type', 'id', 'title', 'status', 'classification', 'access_group', 'owner', 'validator', 'effective_date', 'next_review_date', 'age_days')
            self.gov_tv = ttk.Treeview(table_wrap, columns=cols, show='headings', selectmode='browse')
            headings = {
                'type': self._gov_t('table.type', default='Type'),
                'id': 'ID',
                'title': self._gov_t('table.title', default='Title'),
                'status': self._gov_t('table.status', default='Status'),
                'classification': self._gov_t('table.classification', default='Classification'),
                'access_group': self._gov_t('table.access_group', default='Access Group'),
                'owner': self._gov_t('table.owner', default='Owner'),
                'validator': self._gov_t('table.validator', default='Validator'),
                'effective_date': self._gov_t('table.effective_date', default='Effective Date'),
                'next_review_date': self._gov_t('table.next_review_date', default='Next Review'),
                'age_days': self._gov_t('table.age_days', default='Age (days)'),
            }
            # PART 3: widen truncated columns. Validator/Owner show full names; Status fits
            # 'Under Review'; Effective Date and Next Review at least 100px each.
            widths = {
                'type': 90, 'id': 70, 'title': 280, 'status': 140, 'classification': 130,
                'access_group': 150, 'owner': 180, 'validator': 180, 'effective_date': 110,
                'next_review_date': 110, 'age_days': 100,
            }
            min_widths = {
                'type': 80, 'id': 60, 'title': 220, 'status': 130, 'classification': 120,
                'access_group': 140, 'owner': 160, 'validator': 160, 'effective_date': 100,
                'next_review_date': 100, 'age_days': 90,
            }
            for col in cols:
                self.gov_tv.heading(col, text=headings[col])
                self.gov_tv.column(
                    col,
                    width=widths[col],
                    minwidth=min_widths[col],
                    anchor='w' if col in ('title', 'access_group', 'owner', 'validator') else 'center',
                    stretch=(col == 'title'),
                )
            self.gov_tv.grid(row=0, column=0, sticky='nsew')
            self.gov_tv.bind('<<TreeviewSelect>>', lambda _e: self._update_governance_action_states())

            tv_scroll = ttk.Scrollbar(table_wrap, orient='vertical', command=self.gov_tv.yview)
            tv_scroll.grid(row=0, column=1, sticky='ns')
            self.gov_tv.configure(yscrollcommand=tv_scroll.set)
            # PART 3: horizontal scrollbar for cases where columns exceed viewport width.
            tv_hscroll = ttk.Scrollbar(table_wrap, orient='horizontal', command=self.gov_tv.xview)
            tv_hscroll.grid(row=1, column=0, sticky='ew')
            self.gov_tv.configure(xscrollcommand=tv_hscroll.set)

            self.gov_empty_state = create_empty_state(
                content,
                icon='✅',
                message_key='governance.validation.empty',
                tr_func=self.tr,
            )
            self.gov_empty_state.grid(row=3, column=0, sticky='nsew')
            self.gov_empty_state.grid_remove()

            actions = ttk.LabelFrame(content, text=self._gov_t('actions.title', default='Actions'))
            actions.grid(row=4, column=0, sticky='ew', pady=(4, 0))
            # PART 5: Group actions into "Item Actions" (Open / Approve / Request Changes /
            # Mark Reviewed Periodic) and "Exports" (Returned for Changes / Stuck/Exception)
            # with sub-labels and a vertical separator dividing the two groups.
            #
            # Note: "Mark Reviewed (Periodic)" stays on Validation Queue because the queue is
            # populated with both Under-Review items (pre-publication) AND Published items
            # whose Validator chooses to confirm a periodic review without changing status —
            # the underlying permission check (`_mark_reviewed_permission`) only enables the
            # button when the entity is actually eligible for periodic review. The Review
            # Calendar tab also exposes the same action for items already published. Keeping
            # both entry points avoids forcing reviewers to switch tabs to record a periodic
            # review for an item they were already looking at.
            ttk.Label(
                actions,
                text=self.tr('review_approve.v2.actions.item_actions_label', default='Item Actions:'),
                style='Muted.TLabel',
            ).grid(row=0, column=0, padx=(8, 6), pady=(4, 0), sticky='w')
            self.gov_open_btn = ttk.Button(actions, text=self._gov_t('action.open', default='Open'), command=self._governance_open_selected)
            self.gov_open_btn.grid(row=1, column=0, padx=(8, 6), pady=4, sticky='w')
            self.gov_publish_btn = ttk.Button(actions, text=self._gov_t('action.approve_publish', default='Approve Publish'), command=self._governance_publish_selected)
            self.gov_publish_btn.grid(row=1, column=1, padx=6, pady=4, sticky='w')
            self.gov_request_changes_btn = ttk.Button(actions, text=self._gov_t('action.request_changes', default='Request Changes'), command=self._governance_request_changes)
            self.gov_request_changes_btn.grid(row=1, column=2, padx=6, pady=4, sticky='w')
            self.gov_mark_reviewed_btn = ttk.Button(actions, text=self._gov_t('action.mark_reviewed_periodic', default='Mark Reviewed (Periodic)'), command=self._governance_mark_reviewed)
            self.gov_mark_reviewed_btn.grid(row=1, column=3, padx=6, pady=4, sticky='w')

            ttk.Separator(actions, orient='vertical').grid(row=0, column=4, rowspan=2, sticky='ns', padx=12, pady=4)

            ttk.Label(
                actions,
                text=self.tr('review_approve.v2.actions.exports_label', default='Exports:'),
                style='Muted.TLabel',
            ).grid(row=0, column=5, padx=(8, 6), pady=(4, 0), sticky='w')
            ttk.Button(actions, text=self._gov_t('action.export_returned', default='Export Returned for Changes'), command=lambda: self.export_governance_queue_report('Returned for Changes')).grid(row=1, column=5, padx=6, pady=4, sticky='w')
            ttk.Button(actions, text=self._gov_t('action.export_stuck', default='Export Stuck/Exception'), command=lambda: self.export_governance_queue_report('Stuck / Exception Items')).grid(row=1, column=6, padx=6, pady=4, sticky='w')

            self.gov_action_status_var = tk.StringVar(value=self._gov_t('hint.select_validation_item', default='Select an item to continue. Validation actions apply to Under Review items.'))
            ttk.Label(actions, textvariable=self.gov_action_status_var, style='Muted.TLabel').grid(row=2, column=0, columnspan=7, padx=(12, 8), pady=(2, 4), sticky='w')

            for var in (self.gov_type_var, self.gov_status_var, self.gov_class_var, self.gov_only_mine_var):
                var.trace_add('write', lambda *_: self.refresh_governance_queue())

            self._governance_rows_by_iid = {}
            self._update_governance_action_states()
        elif tab_name == 'Review Calendar':
            content = ttk.Frame(frame, padding=(PADX, PADY))
            content.grid(row=0, column=0, sticky='nsew')
            content.grid_columnconfigure(0, weight=1)
            content.grid_rowconfigure(4, weight=1)
            content.grid_rowconfigure(5, weight=1)

            title_row = ttk.Frame(content)
            title_row.grid(row=0, column=0, sticky='ew')
            title_row.grid_columnconfigure(2, weight=1)
            ttk.Label(title_row, text=self._gov_t('review.title', default='Review Calendar'), style='Title.TLabel').grid(row=0, column=0, sticky='w', padx=(0, 6))
            create_help_button(
                title_row,
                on_click=lambda: self._show_review_approve_tab_help_popup('Review Calendar'),
            ).grid(row=0, column=1, sticky='w')
            ttk.Label(content, text=self._gov_t('review.subtitle', default='Published items assigned to you for periodic review (post-publication).'), style='Muted.TLabel').grid(row=1, column=0, sticky='w', pady=(2, 6))

            filters = ttk.Frame(content)
            filters.grid(row=2, column=0, sticky='ew', pady=(8, 4))
            for idx in range(14):
                filters.grid_columnconfigure(idx, weight=0)
            filters.grid_columnconfigure(13, weight=1)

            self.review_cal_range_var = tk.StringVar(value=self._gov_label('All'))
            self.review_cal_from_var = tk.StringVar(value='')
            self.review_cal_to_var = tk.StringVar(value='')
            self.review_cal_type_var = tk.StringVar(value=self._gov_label('All'))
            self.review_cal_status_var = tk.StringVar(value=self._gov_label('Published'))
            self.review_cal_only_mine_var = tk.BooleanVar(value=False)

            ttk.Label(filters, text=self._gov_t('review.filter.range', default='Range')).grid(row=0, column=0, sticky='w', padx=(0, 6))
            ttk.Combobox(filters, textvariable=self.review_cal_range_var, state='readonly', values=self._gov_options(self._GOV_RANGES), width=18).grid(row=0, column=1, padx=(0, 8))

            self.review_cal_from_lbl = ttk.Label(filters, text=self._gov_t('review.filter.from', default='From'))
            self.review_cal_from_lbl.grid(row=0, column=2, sticky='w', padx=(0, 4))
            self.review_cal_from_entry = ttk.Entry(filters, textvariable=self.review_cal_from_var, width=12)
            self.review_cal_from_entry.grid(row=0, column=3, padx=(0, 2))
            self.review_cal_from_pick = ttk.Button(filters, text='📅', width=3, command=lambda: self._open_calendar_date_picker(self.review_cal_from_var, title=self._gov_t('dialog.select_review_start', default='Select Review Range Start')))
            self.review_cal_from_pick.grid(row=0, column=4, padx=(0, 8))

            self.review_cal_to_lbl = ttk.Label(filters, text=self._gov_t('review.filter.to', default='To'))
            self.review_cal_to_lbl.grid(row=0, column=5, sticky='w', padx=(0, 4))
            self.review_cal_to_entry = ttk.Entry(filters, textvariable=self.review_cal_to_var, width=12)
            self.review_cal_to_entry.grid(row=0, column=6, padx=(0, 2))
            self.review_cal_to_pick = ttk.Button(filters, text='📅', width=3, command=lambda: self._open_calendar_date_picker(self.review_cal_to_var, title=self._gov_t('dialog.select_review_end', default='Select Review Range End')))
            self.review_cal_to_pick.grid(row=0, column=7, padx=(0, 10))

            ttk.Label(filters, text=self._gov_t('filter.type', default='Type')).grid(row=0, column=8, sticky='w', padx=(0, 4))
            ttk.Combobox(filters, textvariable=self.review_cal_type_var, state='readonly', values=self._gov_options(self._GOV_TYPES), width=12).grid(row=0, column=9, padx=(0, 8))

            ttk.Label(filters, text=self._gov_t('filter.status', default='Status')).grid(row=0, column=10, sticky='w', padx=(0, 4))
            ttk.Combobox(filters, textvariable=self.review_cal_status_var, state='readonly', values=self._gov_options(['Published']), width=14).grid(row=0, column=11, padx=(0, 8))

            self.review_cal_only_mine_chk = ttk.Checkbutton(filters, text=self._gov_t('review.filter.only_mine', default='Only assigned to me'), variable=self.review_cal_only_mine_var)
            self.review_cal_only_mine_chk.grid(row=0, column=12, padx=(4, 8))

            self.review_cal_badge_var = tk.StringVar(value=self._gov_t('status.ready', default='Ready'))
            ttk.Label(filters, textvariable=self.review_cal_badge_var, style='Muted.TLabel').grid(row=0, column=13, sticky='e')

            # PART 4: Move export/refresh buttons to a separate action bar row below the
            # filters so the "Export Review Calendar" button is no longer truncated.
            action_bar = ttk.Frame(content)
            action_bar.grid(row=3, column=0, sticky='ew', pady=(0, 6))
            action_bar.grid_columnconfigure(0, weight=1)
            ttk.Button(action_bar, text=self._gov_t('action.export_review_calendar', default='Export Review Calendar'), command=lambda: self.export_governance_queue_report('Review Calendar')).grid(row=0, column=1, sticky='e', padx=(0, 6))
            ttk.Button(action_bar, text=self._gov_t('action.export_overdue', default='Export Overdue'), command=lambda: self.export_governance_queue_report('Overdue Reviews')).grid(row=0, column=2, sticky='e', padx=(0, 6))
            ttk.Button(action_bar, text=self._gov_t('action.refresh', default='Refresh'), command=self.refresh_review_calendar).grid(row=0, column=3, sticky='e')

            overdue_wrap = ttk.LabelFrame(content, text=self._gov_t('review.section.overdue', default='Overdue Reviews'))
            overdue_wrap.grid(row=4, column=0, sticky='nsew', pady=(0, 6))
            overdue_wrap.grid_rowconfigure(0, weight=1)
            overdue_wrap.grid_columnconfigure(0, weight=1)

            upcoming_wrap = ttk.LabelFrame(content, text=self._gov_t('review.section.upcoming', default='Upcoming Reviews'))
            upcoming_wrap.grid(row=5, column=0, sticky='nsew')
            upcoming_wrap.grid_rowconfigure(0, weight=1)
            upcoming_wrap.grid_columnconfigure(0, weight=1)

            cols = ('due_date', 'type', 'id', 'title', 'status', 'owner', 'validator', 'classification', 'access_group')
            headings = {
                'due_date': self._gov_t('table.due_date', default='Due Date'),
                'type': self._gov_t('table.type', default='Type'),
                'id': 'ID',
                'title': self._gov_t('table.title', default='Title'),
                'status': self._gov_t('table.status', default='Status'),
                'owner': self._gov_t('table.owner', default='Owner'),
                'validator': self._gov_t('table.validator', default='Validator'),
                'classification': self._gov_t('table.classification', default='Classification'),
                'access_group': self._gov_t('table.access_group', default='Access Group')
            }
            # PART 3: widen Review Calendar columns so Validator/Owner names, Classification
            # and Access Group render fully.
            widths = {
                'due_date': 110, 'type': 90, 'id': 70, 'title': 280, 'status': 130,
                'owner': 180, 'validator': 180, 'classification': 130, 'access_group': 150,
            }
            min_widths = {
                'due_date': 100, 'type': 80, 'id': 60, 'title': 220, 'status': 120,
                'owner': 160, 'validator': 160, 'classification': 120, 'access_group': 140,
            }

            self.review_overdue_tv = ttk.Treeview(overdue_wrap, columns=cols, show='headings', selectmode='browse')
            self.review_upcoming_tv = ttk.Treeview(upcoming_wrap, columns=cols, show='headings', selectmode='browse')
            for tv in (self.review_overdue_tv, self.review_upcoming_tv):
                for col in cols:
                    tv.heading(col, text=headings[col])
                    tv.column(
                        col,
                        width=widths[col],
                        minwidth=min_widths[col],
                        anchor='w' if col in ('title', 'owner', 'validator', 'access_group') else 'center',
                        stretch=(col == 'title'),
                    )

            self.review_overdue_tv.bind('<<TreeviewSelect>>', self._on_review_overdue_select)
            self.review_upcoming_tv.bind('<<TreeviewSelect>>', self._on_review_upcoming_select)

            self.review_overdue_tv.grid(row=0, column=0, sticky='nsew')
            self.review_upcoming_tv.grid(row=0, column=0, sticky='nsew')
            ov_scroll = ttk.Scrollbar(overdue_wrap, orient='vertical', command=self.review_overdue_tv.yview)
            ov_scroll.grid(row=0, column=1, sticky='ns')
            self.review_overdue_tv.configure(yscrollcommand=ov_scroll.set)
            up_scroll = ttk.Scrollbar(upcoming_wrap, orient='vertical', command=self.review_upcoming_tv.yview)
            up_scroll.grid(row=0, column=1, sticky='ns')
            self.review_upcoming_tv.configure(yscrollcommand=up_scroll.set)
            # PART 3: horizontal scrollbars for both Review Calendar treeviews.
            ov_hscroll = ttk.Scrollbar(overdue_wrap, orient='horizontal', command=self.review_overdue_tv.xview)
            ov_hscroll.grid(row=1, column=0, sticky='ew')
            self.review_overdue_tv.configure(xscrollcommand=ov_hscroll.set)
            up_hscroll = ttk.Scrollbar(upcoming_wrap, orient='horizontal', command=self.review_upcoming_tv.xview)
            up_hscroll.grid(row=1, column=0, sticky='ew')
            self.review_upcoming_tv.configure(xscrollcommand=up_hscroll.set)

            self.review_overdue_wrap = overdue_wrap
            self.review_upcoming_wrap = upcoming_wrap
            self.review_cal_empty_state = create_empty_state(
                content,
                icon='📅',
                message_key='governance.review.empty',
                tr_func=self.tr,
            )
            self.review_cal_empty_state.grid(row=4, column=0, rowspan=2, sticky='nsew')
            self.review_cal_empty_state.grid_remove()

            actions = ttk.Frame(content)
            actions.grid(row=6, column=0, sticky='ew', pady=(8, 0))
            self.review_cal_open_btn = ttk.Button(actions, text=self._gov_t('action.open', default='Open'), command=self._review_calendar_open_selected)
            self.review_cal_open_btn.grid(row=0, column=0, padx=(0, 6))
            self.review_cal_reviewed_btn = ttk.Button(actions, text=self._gov_t('action.mark_reviewed', default='Mark Reviewed'), command=self._review_calendar_mark_reviewed)
            self.review_cal_reviewed_btn.grid(row=0, column=1, padx=6)
            self.review_cal_action_var = tk.StringVar(value=self._gov_t('hint.select_review_row', default='Select a row to act. Review Calendar supports periodic review actions only.'))
            ttk.Label(actions, textvariable=self.review_cal_action_var, style='Muted.TLabel').grid(row=0, column=4, padx=(10, 0), sticky='w')

            for var in (self.review_cal_range_var, self.review_cal_type_var, self.review_cal_status_var, self.review_cal_only_mine_var):
                var.trace_add('write', lambda *_: self.refresh_review_calendar())
            self.review_cal_from_var.trace_add('write', lambda *_: self.refresh_review_calendar() if self._gov_code(self.review_cal_range_var.get()) == 'Custom' else None)
            self.review_cal_to_var.trace_add('write', lambda *_: self.refresh_review_calendar() if self._gov_code(self.review_cal_range_var.get()) == 'Custom' else None)

            self._review_rows_by_iid = {}
            self._review_calendar_set_custom_date_state()
            self._update_review_calendar_action_states()
        elif tab_name == 'Decisions':
            self._build_decisions_tab(frame)
        elif tab_name == 'Meetings':
            self._build_meetings_tab(frame)
        elif tab_name == 'RACI Matrix':
            self._build_raci_matrix_tab(frame)
        self.governance_tab_built[tab_name] = True

    def _governance_age_days(self, *raw_values):
        today = date.today()
        for raw in raw_values:
            if not raw:
                continue
            txt = str(raw).strip()
            if not txt:
                continue
            base = txt.split(' ', 1)[0]
            try:
                dt = datetime.strptime(base, '%Y-%m-%d').date()
                return max(0, (today - dt).days)
            except ValueError:
                continue
        return ''

    def _governance_selected_row(self):
        if not hasattr(self, 'gov_tv'):
            return None
        sel = self.gov_tv.selection()
        if not sel:
            return None
        return self._governance_rows_by_iid.get(sel[0])

    def _update_governance_action_states(self):
        row = self._governance_selected_row()
        can_open = row is not None
        can_publish = False
        can_request_changes = False
        can_mark_reviewed = False
        msg = self._gov_t('status.select_row', default='Select a row to act.')
        if row:
            role = self._current_user_role()
            if row['type'] == 'Process':
                process = get_process_by_id(row['id']) or {}
                can_publish = can_approve_publish(process, self.current_user_actor_id, role)
                can_request_changes = can_request_changes_entity('Process', process, self.current_user_actor_id, role)[0]
                can_mark_reviewed, reviewed_reason, _reviewed_code = self._mark_reviewed_permission('Process', process)
            else:
                asset = get_knowledge_asset(row['id']) or {}
                can_publish, _reason = can_publish_asset(asset, self.current_user_actor_id, role)
                can_request_changes = can_request_changes_entity(row['type'], asset, self.current_user_actor_id, role)[0]
                can_mark_reviewed, reviewed_reason, _reviewed_code = self._mark_reviewed_permission(row['type'], asset)
            msg = self._gov_t(
                'status.selected_row',
                default='Selected {type} #{id} | Periodic review: {reason}',
                type=row['type'], id=row['id'], reason=reviewed_reason,
            )
        self.gov_open_btn.configure(state='normal' if can_open else 'disabled')
        self.gov_publish_btn.configure(state='normal' if can_publish else 'disabled')
        self.gov_request_changes_btn.configure(state='normal' if can_request_changes else 'disabled')
        self.gov_mark_reviewed_btn.configure(state='normal' if can_mark_reviewed else 'disabled')
        self.gov_action_status_var.set(msg)

    def refresh_governance_queue(self):
        if not hasattr(self, 'gov_tv'):
            return
        actor_id, role = get_current_user(self)
        rows = []
        row_limit = 500
        LOGGER.debug('[coherence] validation terminology normalized on Governance tab status=Under Review')
        proc_rows = get_governance_process_rows(status='Under Review', limit=row_limit)
        asset_rows = get_governance_asset_rows(status='Under Review', limit=row_limit)

        _emp_rows, by_actor_id, _by_actor_name = self._employees_index()
        groups = {gid: name for gid, name in get_access_groups()}
        type_filter = self._gov_code(self.gov_type_var.get())
        class_filter = self._gov_code(self.gov_class_var.get())
        only_mine = self.gov_only_mine_var.get()

        for proc in proc_rows:
            if type_filter not in ('All', 'Process'):
                continue
            if class_filter != 'All' and proc.get('classification') != class_filter:
                continue
            if only_mine and proc.get('validator_actor_id') != actor_id:
                continue
            allowed, _reason = can_view_process(proc, actor_id, role)
            title = (proc.get('name') or '').strip() if allowed else self.tr('access.mask.process', id=proc['id'])
            rows.append({
                'type': 'Process',
                'id': proc['id'],
                'title': title,
                'status': proc.get('status') or 'Draft',
                'classification': proc.get('classification') or 'Internal',
                'access_group': groups.get(proc.get('access_group_id'), 'None'),
                'owner': (by_actor_id.get(proc.get('owner_actor_id')) or ('', '—'))[1] if proc.get('owner_actor_id') else '—',
                'validator': (by_actor_id.get(proc.get('validator_actor_id')) or ('', '—'))[1] if proc.get('validator_actor_id') else '—',
                'effective_date': proc.get('effective_date') or '—',
                'next_review_date': proc.get('next_review_date') or '—',
                'age_days': self._governance_age_days(proc.get('effective_date'), proc.get('approved_at')),
            })

        for asset in asset_rows:
            asset_type = (asset.get('asset_type') or 'ADR').upper()
            if type_filter not in ('All', asset_type):
                continue
            if class_filter != 'All' and asset.get('classification') != class_filter:
                continue
            if only_mine and asset.get('validator_actor_id') != actor_id:
                continue
            allowed, _reason = can_view_asset(asset, actor_id, role)
            label_type = asset_type
            title = (asset.get('title') or '').strip() if allowed else self.tr('access.mask.asset', id=asset['id'])
            rows.append({
                'type': label_type,
                'id': asset['id'],
                'title': title,
                'status': asset.get('status') or 'Draft',
                'classification': asset.get('classification') or 'Internal',
                'access_group': groups.get(asset.get('access_group_id'), 'None'),
                'owner': (by_actor_id.get(asset.get('owner_actor_id')) or ('', '—'))[1] if asset.get('owner_actor_id') else '—',
                'validator': (by_actor_id.get(asset.get('validator_actor_id')) or ('', '—'))[1] if asset.get('validator_actor_id') else '—',
                'effective_date': asset.get('effective_date') or '—',
                'next_review_date': asset.get('next_review_date') or '—',
                'age_days': self._governance_age_days(asset.get('effective_date'), asset.get('updated_at')),
            })

        rows.sort(key=lambda r: (r['status'] != 'Under Review', str(r['next_review_date']), -int(r['id'])))
        self.gov_tv.delete(*self.gov_tv.get_children())
        self._governance_rows_by_iid = {}
        for idx, row in enumerate(rows):
            iid = f"{row['type']}:{row['id']}"
            self._governance_rows_by_iid[iid] = row
            tag = 'even' if idx % 2 == 0 else 'odd'
            self.gov_tv.insert('', 'end', iid=iid, values=(
                row['type'], row['id'], row['title'], self.tr_status(row['status']), self._gov_label(row['classification']), row['access_group'],
                row['owner'], row['validator'], row['effective_date'], row['next_review_date'], row['age_days']
            ), tags=(tag,))
        self._apply_table_stripes(self.gov_tv)
        self.gov_queue_badge_var.set(self._gov_t('status.items_count', default='{count} items', count=len(rows)))
        empty_state = getattr(self, 'gov_empty_state', None)
        table_wrap = self.gov_tv.master if hasattr(self, 'gov_tv') else None
        if empty_state is not None and table_wrap is not None:
            if rows:
                empty_state.grid_remove()
                table_wrap.grid()
            else:
                table_wrap.grid_remove()
                empty_state.grid()
        self._update_governance_action_states()

    def _governance_open_selected(self):
        row = self._governance_selected_row()
        if not row:
            return
        self._governance_open_row(row)

    def _governance_publish_selected(self):
        row = self._governance_selected_row()
        if not row:
            return
        self._governance_publish_row(row)
        self.refresh_governance_queue()

    def _governance_request_changes(self):
        row = self._governance_selected_row()
        if not row:
            return
        self._governance_request_changes_row(row)
        self.refresh_governance_queue()

    def _governance_mark_reviewed(self):
        row = self._governance_selected_row()
        if not row:
            return
        if row['type'] == 'Process':
            entity = get_process_by_id(row['id']) or {}
            kind = 'Process'
        else:
            entity = get_knowledge_asset(row['id']) or {}
            kind = row['type']
        allowed, reason, reason_code = self._mark_reviewed_permission(kind, entity)
        self._log_review_action_execute(self.current_user_actor_id, kind, row['id'], allowed, reason_code)
        if not allowed:
            return messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), action_unavailable_text(
                    self._gov_t('action.mark_reviewed', default='Mark Reviewed'), reason, self.tr))
        if row['type'] == 'Process':
            mark_process_reviewed(row['id'], actor_id=self.current_user_actor_id, context='Governance Queue')
        else:
            mark_knowledge_asset_reviewed(row['id'], actor_id=self.current_user_actor_id, context='Governance Queue')
        self.refresh_governance_queue()


    def _review_calendar_set_custom_date_state(self):
        is_custom = self._gov_code(self.review_cal_range_var.get()) == 'Custom'
        state = 'normal' if is_custom else 'disabled'
        for widget in (
            getattr(self, 'review_cal_from_lbl', None), getattr(self, 'review_cal_to_lbl', None),
            getattr(self, 'review_cal_from_entry', None), getattr(self, 'review_cal_to_entry', None),
            getattr(self, 'review_cal_from_pick', None), getattr(self, 'review_cal_to_pick', None),
        ):
            if widget is None:
                continue
            try:
                widget.configure(state=state)
            except Exception:
                pass

    def _parse_review_calendar_date(self, raw):
        txt = (raw or '').strip()
        if not txt:
            return None
        base = txt.split(' ', 1)[0]
        try:
            return datetime.strptime(base, '%Y-%m-%d').date()
        except ValueError:
            return None

    def _review_calendar_bounds(self):
        today = date.today()
        preset = self._gov_code(self.review_cal_range_var.get())
        if preset == 'All':
            start = date(1970, 1, 1)
            end = date(9999, 12, 31)
        elif preset == 'This week':
            start = today
            end = today + timedelta(days=(6 - today.weekday()))
        elif preset == 'This month':
            start = today
            end = date(today.year, today.month, calendar.monthrange(today.year, today.month)[1])
        elif preset == 'Custom':
            start = self._parse_review_calendar_date(self.review_cal_from_var.get())
            end = self._parse_review_calendar_date(self.review_cal_to_var.get())
            if start is None and end is not None:
                start = today
            if end is None and start is not None:
                end = start
            if start is None or end is None:
                return None, None
            if end < start:
                start, end = end, start
        else:
            start = today
            end = today + timedelta(days=30)
        return start, end

    def _review_calendar_selected_row(self):
        for source, tv in (('overdue', getattr(self, 'review_overdue_tv', None)), ('upcoming', getattr(self, 'review_upcoming_tv', None))):
            if tv is None:
                continue
            sel = tv.selection()
            if sel:
                return self._review_rows_by_iid.get((source, sel[0]))
        return None

    def _on_review_overdue_select(self, _event=None):
        if hasattr(self, 'review_upcoming_tv'):
            self.review_upcoming_tv.selection_remove(self.review_upcoming_tv.selection())
        self._update_review_calendar_action_states()

    def _on_review_upcoming_select(self, _event=None):
        if hasattr(self, 'review_overdue_tv'):
            self.review_overdue_tv.selection_remove(self.review_overdue_tv.selection())
        self._update_review_calendar_action_states()

    def _update_review_calendar_action_states(self):
        row = self._review_calendar_selected_row()
        can_open = row is not None
        can_mark_reviewed = False
        msg = self._gov_t('status.select_row', default='Select a row to act.')
        if row:
            if row['type'] == 'Process':
                process = get_process_by_id(row['id']) or {}
                can_mark_reviewed, reviewed_reason, _reviewed_code = self._mark_reviewed_permission('Process', process)
            else:
                asset = get_knowledge_asset(row['id']) or {}
                can_mark_reviewed, reviewed_reason, _reviewed_code = self._mark_reviewed_permission(row['type'], asset)
            msg = self._gov_t(
                'status.selected_row',
                default='Selected {type} #{id} | Periodic review: {reason}',
                type=row['type'], id=row['id'], reason=reviewed_reason,
            )
        self.review_cal_open_btn.configure(state='normal' if can_open else 'disabled')
        self.review_cal_reviewed_btn.configure(state='normal' if can_mark_reviewed else 'disabled')
        self.review_cal_action_var.set(msg)

    def refresh_review_calendar(self):
        if not hasattr(self, 'review_overdue_tv'):
            return
        self._review_calendar_set_custom_date_state()
        actor_id, role = get_current_user(self)
        if hasattr(self, 'review_cal_only_mine_chk'):
            if role == ROLES['REVIEWER']:
                self.review_cal_only_mine_var.set(True)
                self.review_cal_only_mine_chk.configure(state='disabled')
            else:
                self.review_cal_only_mine_chk.configure(state='normal')
        start_date, end_date = self._review_calendar_bounds()
        if start_date is None or end_date is None:
            self.review_cal_badge_var.set(self._gov_t('badge.set_custom_dates', default='Set custom From/To dates'))
            return

        only_mine = self.review_cal_only_mine_var.get()
        scope = 'assigned' if only_mine else 'global'
        rows = build_review_calendar_rows(actor_id=actor_id, role=role, scope=scope, window='all', limit=2000)

        _emp_rows, by_actor_id, _by_actor_name = self._employees_index()
        groups = {gid: name for gid, name in get_access_groups()}
        type_filter = self._gov_code(self.review_cal_type_var.get())
        today = date.today()
        overdue = []
        upcoming = []

        def _owner_name(actor):
            return (by_actor_id.get(actor) or ('', '—'))[1] if actor else '—'

        for item in rows:
            label_type = item.get('entity_kind')
            if type_filter not in ('All', label_type):
                continue
            due = self._parse_review_calendar_date(item.get('next_review_date'))
            if due is None:
                continue

            row = {
                'type': label_type,
                'id': item.get('entity_id') or item.get('id'),
                'title': item.get('title') or item.get('name') or '',
                'status': item.get('status') or 'Draft',
                'owner': _owner_name(item.get('owner_actor_id')),
                'validator': _owner_name(item.get('validator_actor_id')),
                'classification': item.get('classification') or 'Internal',
                'access_group': groups.get(item.get('access_group_id'), 'None'),
                'due_date': due.strftime('%Y-%m-%d'),
            }
            if due < today:
                overdue.append(row)
            elif start_date <= due <= end_date:
                upcoming.append(row)

        overdue.sort(key=lambda r: (r['due_date'], r['type'], -int(r['id'])))
        upcoming.sort(key=lambda r: (r['due_date'], r['type'], -int(r['id'])))

        self.review_overdue_tv.delete(*self.review_overdue_tv.get_children())
        self.review_upcoming_tv.delete(*self.review_upcoming_tv.get_children())
        self._review_rows_by_iid = {}

        for idx, row in enumerate(overdue):
            iid = f"{row['type']}:{row['id']}"
            self._review_rows_by_iid[('overdue', iid)] = row
            self.review_overdue_tv.insert('', 'end', iid=iid, values=(
                row['due_date'], row['type'], row['id'], row['title'], self.tr_status(row['status']), row['owner'], row['validator'], self._gov_label(row['classification']), row['access_group']
            ), tags=('even' if idx % 2 == 0 else 'odd',))

        for idx, row in enumerate(upcoming):
            iid = f"{row['type']}:{row['id']}"
            self._review_rows_by_iid[('upcoming', iid)] = row
            self.review_upcoming_tv.insert('', 'end', iid=iid, values=(
                row['due_date'], row['type'], row['id'], row['title'], self.tr_status(row['status']), row['owner'], row['validator'], self._gov_label(row['classification']), row['access_group']
            ), tags=('even' if idx % 2 == 0 else 'odd',))

        self._apply_table_stripes(self.review_overdue_tv)
        self._apply_table_stripes(self.review_upcoming_tv)
        self.review_cal_badge_var.set(self._gov_t(
            'badge.overdue_upcoming',
            default='Overdue: {overdue} | Upcoming: {upcoming}',
            overdue=len(overdue), upcoming=len(upcoming),
        ))
        empty_state = getattr(self, 'review_cal_empty_state', None)
        overdue_wrap = getattr(self, 'review_overdue_wrap', None)
        upcoming_wrap = getattr(self, 'review_upcoming_wrap', None)
        if empty_state is not None and overdue_wrap is not None and upcoming_wrap is not None:
            if not overdue and not upcoming:
                overdue_wrap.grid_remove()
                upcoming_wrap.grid_remove()
                empty_state.grid()
            else:
                empty_state.grid_remove()
                overdue_wrap.grid()
                upcoming_wrap.grid()
        LOGGER.debug(f'[coherence] review-calendar normalized periodic rows overdue={len(overdue)} upcoming={len(upcoming)} scope={scope}')
        if not overdue and not upcoming:
            if scope == 'assigned':
                self.review_cal_action_var.set(self._gov_t(
                    'hint.no_assigned_reviews',
                    default='No published items are currently assigned to you for periodic review.',
                ))
            else:
                self.review_cal_action_var.set(self._gov_t(
                    'hint.no_reviews_in_range',
                    default='No published items are due for periodic review in the selected date range.',
                ))
        self._update_review_calendar_action_states()

    def _review_calendar_open_selected(self):
        row = self._review_calendar_selected_row()
        if not row:
            return
        self._governance_open_row(row)

    def _review_calendar_publish_selected(self):
        row = self._review_calendar_selected_row()
        if not row:
            return
        self._governance_publish_row(row)
        self.refresh_review_calendar()

    def _review_calendar_request_changes(self):
        row = self._review_calendar_selected_row()
        if not row:
            return
        self._governance_request_changes_row(row)
        self.refresh_review_calendar()

    def _review_calendar_mark_reviewed(self):
        row = self._review_calendar_selected_row()
        if not row:
            return
        if row['type'] == 'Process':
            entity = get_process_by_id(row['id']) or {}
            kind = 'Process'
        else:
            entity = get_knowledge_asset(row['id']) or {}
            kind = row['type']
        allowed, reason, reason_code = self._mark_reviewed_permission(kind, entity)
        self._log_review_action_execute(self.current_user_actor_id, kind, row['id'], allowed, reason_code)
        if not allowed:
            return messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), action_unavailable_text(
                    self._gov_t('action.mark_reviewed', default='Mark Reviewed'), reason, self.tr))
        if row['type'] == 'Process':
            mark_process_reviewed(row['id'], actor_id=self.current_user_actor_id, context='Review Calendar')
        else:
            mark_knowledge_asset_reviewed(row['id'], actor_id=self.current_user_actor_id, context='Review Calendar')
        self.refresh_review_calendar()

    def _tree_has_item(self, tree, item_id):
        try:
            return bool(tree) and bool(tree.winfo_exists()) and tree.exists(str(item_id))
        except tk.TclError:
            return False

    def _open_read_only_asset_dialog(self, asset):
        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('asset.readonly_title', default='Read-only Asset #{id}', id=asset.get('id')))
        dlg.transient(self)
        dlg.grab_set()
        dlg.geometry('760x520')
        outer = ttk.Frame(dlg, padding=12)
        outer.pack(fill='both', expand=True)
        untitled = self._gov_t('asset.meta.untitled', default='Untitled')
        meta = [
            self._gov_t('asset.meta.type', default='Type: {value}', value=(asset.get('asset_type') or 'ADR').upper()),
            self._gov_t('asset.meta.title', default='Title: {value}', value=asset.get('title') or untitled),
            self._gov_t('asset.meta.status', default='Status: {value}', value=asset.get('status') or '—'),
            self._gov_t('asset.meta.classification', default='Classification: {value}', value=asset.get('classification') or 'Internal'),
            self._gov_t('asset.meta.process_id', default='Process ID: {value}', value=asset.get('process_id') or '—'),
        ]
        ttk.Label(outer, text='\n'.join(meta), justify='left').pack(anchor='w', fill='x')
        text = tk.Text(outer, wrap='word', height=20)
        text.pack(fill='both', expand=True, pady=(8, 8))
        keys = ('context', 'decision', 'rationale', 'consequences', 'content', 'body', 'notes')
        details = []
        for key in keys:
            value = (asset.get(key) or '').strip() if isinstance(asset.get(key), str) else ''
            if value:
                details.append(f"{self._gov_asset_field_label(key)}:\n{value}")
        if not details:
            details.append(self._gov_t('asset.no_details', default='No additional read-only details available for this asset.'))
        text.insert('1.0', '\n\n'.join(details))
        text.configure(state='disabled')
        ttk.Button(outer, text=self.tr('common.action.close', default='Close'), command=dlg.destroy).pack(anchor='e')

    def _governance_open_row(self, row):
        if row['type'] == 'Process':
            pid = int(row['id'])
            if not self.can_navigate_to('Model', 'Process Form'):
                process = get_process_by_id(pid)
                if not process:
                    messagebox.showwarning(self._gov_t('dialog.open_title', default='Open'), item_missing_text(self._gov_t('option.process', default='Process'), pid, self.tr))
                    return
                can_view, reason = can_view_process(process, self.current_user_actor_id, self._current_user_role())
                if not can_view:
                    messagebox.showwarning(self._gov_t('dialog.open_title', default='Open'), access_denied_text(reason, self.tr))
                    return
                self.open_process_read_view(pid)
                return
            self.show_model('Process Form')
            self.refresh_list(caller='governance_open', debounce_ms=0)
            if self._tree_has_item(getattr(self, 'lst', None), pid):
                self.lst.selection_set(str(pid))
                self.lst.focus(str(pid))
                self.lst.see(str(pid))
                self._set_selected_process_id(pid)
                self.refresh_process_form_view(pid, reason='governance_open')
            else:
                messagebox.showwarning(
                    self._gov_t('dialog.open_title', default='Open'),
                    self._gov_t('dialog.process_not_in_view', default='Process #{id} is not available in the current process list view.', id=pid),
                )
        else:
            aid = int(row['id'])
            if not self.can_navigate_to('Model', 'Knowledge Assets'):
                asset = get_knowledge_asset(aid)
                if not asset:
                    messagebox.showwarning(self._gov_t('dialog.open_title', default='Open'), item_missing_text(self._gov_t('option.asset', default='Asset'), aid, self.tr))
                    return
                can_view, reason = can_view_asset(asset, self.current_user_actor_id, self._current_user_role())
                if not can_view:
                    messagebox.showwarning(self._gov_t('dialog.open_title', default='Open'), access_denied_text(reason, self.tr))
                    return
                self.open_asset_read_view(aid)
                return
            self.show_model('Knowledge Assets')
            self.refresh_knowledge_assets_list()
            if self._tree_has_item(getattr(self, 'ka_tv', None), aid):
                self.ka_tv.selection_set(str(aid))
                self.ka_tv.focus(str(aid))
                self.ka_tv.see(str(aid))
                self.open_knowledge_asset(aid)
            else:
                messagebox.showwarning(
                    self._gov_t('dialog.open_title', default='Open'),
                    self._gov_t('dialog.asset_not_in_view', default='Asset #{id} is not available in the current assets list view.', id=aid),
                )

    def _governance_publish_row(self, row):
        if row['type'] == 'Process':
            process = get_process_by_id(row['id'])
            if not process:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), stale_action_text(self._gov_t('action.approve_publish', default='Approve Publish'), self.tr))
                return
            allowed, reason = explain_approve_publish(process, self._current_user_role(), actor_id=self.current_user_actor_id)
            if not allowed:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), action_unavailable_text(
                    self._gov_t('action.approve_publish', default='Approve Publish'), reason, self.tr))
                return
            try:
                update_process_status(row['id'], 'Published', actor_id=self.current_user_actor_id, context='Governance Queue')
            except (PermissionError, ValueError):
                return messagebox.showwarning(
                    self._gov_t('dialog.action_unavailable', default='Action unavailable'),
                    self.tr('model.process.dialog.refresh'),
                )
        else:
            asset = get_knowledge_asset(row['id'])
            if not asset:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), stale_action_text(self._gov_t('action.approve_publish', default='Approve Publish'), self.tr))
                return
            allowed, reason = can_publish_asset(asset, self.current_user_actor_id, self._current_user_role())
            if not allowed:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), action_unavailable_text(
                    self._gov_t('action.approve_publish', default='Approve Publish'), reason, self.tr))
                return
            try:
                update_knowledge_asset_status(row['id'], 'Published', actor_id=self.current_user_actor_id, context='Governance Queue')
            except AssetVersionConflict:
                return messagebox.showwarning(
                    self._gov_t('dialog.action_unavailable', default='Action unavailable'),
                    self.tr('model.ka.dialog.version_conflict', default='This version cannot be published because its predecessor is no longer current.'),
                )

    def _governance_request_changes_row(self, row):
        note = self._prompt_request_changes_note()
        if note is None:
            return
        if row['type'] == 'Process':
            process = get_process_by_id(row['id'])
            if not process:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), stale_action_text(self._gov_t('action.request_changes', default='Request Changes'), self.tr))
                return
            allowed, deny_reason = can_request_changes_entity('Process', process, self.current_user_actor_id, self._current_user_role())
            if not allowed:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), action_unavailable_text(
                    self._gov_t('action.request_changes', default='Request Changes'), deny_reason, self.tr))
                return
            try:
                update_process_status(row['id'], 'Draft', actor_id=self.current_user_actor_id, context='Governance Queue', feedback=note)
            except (PermissionError, ValueError):
                return messagebox.showwarning(
                    self._gov_t('dialog.action_unavailable', default='Action unavailable'),
                    self.tr('model.process.dialog.refresh'),
                )
        else:
            asset = get_knowledge_asset(row['id'])
            if not asset:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), stale_action_text(self._gov_t('action.request_changes', default='Request Changes'), self.tr))
                return
            allowed, deny_reason = can_request_changes_entity(row['type'], asset, self.current_user_actor_id, self._current_user_role())
            if not allowed:
                messagebox.showwarning(self._gov_t('dialog.action_unavailable', default='Action unavailable'), action_unavailable_text(
                    self._gov_t('action.request_changes', default='Request Changes'), deny_reason, self.tr))
                return
            update_knowledge_asset_status(row['id'], 'Draft', actor_id=self.current_user_actor_id,
                                          context='Governance Queue', feedback=note)

    def _prompt_request_changes_note(self):
        note = simpledialog.askstring(
            self._gov_t('action.request_changes', default='Request Changes'),
            self._gov_t('dialog.request_changes_prompt', default='Write the changes requested (will be shown to the owner/editor).'),
        )
        if note is None:
            return None
        note = note.strip()
        if len(note) < 5:
            messagebox.showwarning(
                self._gov_t('action.request_changes', default='Request Changes'),
                self._gov_t('dialog.request_changes_min_chars', default='Please enter at least 5 characters.'),
            )
            return None
        return note

    def _render_feedback_banner(self, item_type, item):
        has_pending = int(item.get('has_pending_feedback') or 0) == 1
        latest_msg = (item.get('last_feedback_message') or '').strip()
        when = (item.get('last_feedback_at') or '').strip()
        by_id = item.get('last_feedback_by')
        by_name = ''
        if by_id:
            by_name = next((nm for eid, nm, *_ in get_all_employees() if eid == by_id), '')
        reviewer_fallback = self._gov_t('feedback.reviewer_fallback', default='Reviewer')
        actor_template_default = 'Actor #{id}'
        banner_default = 'Changes requested by {who} on {when}.'
        if item_type == 'process':
            if hasattr(self, 'process_feedback_banner_var'):
                self.process_feedback_banner_var.set('')
            if hasattr(self, 'process_feedback_preview_var'):
                self.process_feedback_preview_var.set('')
            if hasattr(self, 'btn_process_view_feedback'):
                self._set_button_state(self.btn_process_view_feedback, False, self._gov_t('feedback.none', default='No feedback'))
            if has_pending:
                who = by_name or (self._gov_t('feedback.actor_placeholder', default=actor_template_default, id=by_id) if by_id else reviewer_fallback)
                if hasattr(self, 'process_feedback_banner_var'):
                    self.process_feedback_banner_var.set(self._gov_t('feedback.banner', default=banner_default, who=who, when=when))
                if hasattr(self, 'process_feedback_preview_var'):
                    self.process_feedback_preview_var.set(latest_msg[:160] + ('…' if len(latest_msg) > 160 else ''))
                if hasattr(self, 'btn_process_view_feedback'):
                    self._set_button_state(self.btn_process_view_feedback, True, self._gov_t('feedback.open_requested', default='Open requested changes'))
        else:
            if hasattr(self, 'ka_feedback_banner_var'):
                self.ka_feedback_banner_var.set('')
            if hasattr(self, 'ka_feedback_preview_var'):
                self.ka_feedback_preview_var.set('')
            if hasattr(self, 'ka_btn_view_feedback'):
                self._set_button_state(self.ka_btn_view_feedback, False, self._gov_t('feedback.none', default='No feedback'))
            if has_pending:
                who = by_name or (self._gov_t('feedback.actor_placeholder', default=actor_template_default, id=by_id) if by_id else reviewer_fallback)
                if hasattr(self, 'ka_feedback_banner_var'):
                    self.ka_feedback_banner_var.set(self._gov_t('feedback.banner', default=banner_default, who=who, when=when))
                if hasattr(self, 'ka_feedback_preview_var'):
                    self.ka_feedback_preview_var.set(latest_msg[:160] + ('…' if len(latest_msg) > 160 else ''))
                if hasattr(self, 'ka_btn_view_feedback'):
                    self._set_button_state(self.ka_btn_view_feedback, True, self._gov_t('feedback.open_requested', default='Open requested changes'))

    def _open_feedback_popup(self, item_type, item_id):
        if not item_id:
            return
        comments = get_review_comments(item_type, item_id, limit=100)
        if not comments:
            messagebox.showinfo(self._gov_t('dialog.feedback_title', default='Feedback'), self._gov_t('dialog.no_feedback', default='No feedback found for this item.'))
            return
        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('feedback.popup_title', default='Requested changes'))
        dlg.geometry('760x420')
        dlg.grab_set()
        txt = tk.Text(dlg, wrap='word')
        txt.pack(fill='both', expand=True, padx=PADX, pady=PADY)
        for idx, row in enumerate(comments):
            author = row.get('author_name') or self._gov_t(
                'feedback.actor_placeholder', default='Actor #{id}', id=row.get('author_actor_id') or '',
            )
            header = f"{idx + 1}. {author} — {row.get('created_at') or ''}"
            txt.insert('end', header + '\n')
            txt.insert('end', f"{row.get('from_status') or ''} → {row.get('to_status') or ''}\n")
            txt.insert('end', (row.get('message') or '').strip() + '\n\n')
        txt.configure(state='disabled')

    def _timeline_entity_type(self, kind):
        return 'process' if kind == 'Process' else 'knowledge_asset'

    def _actor_name_label(self, actor_id):
        if not actor_id:
            return '—'
        actors = {row[0]: row[1] for row in get_all_employees()}
        return actors.get(actor_id, self._gov_t('feedback.actor_placeholder', default='Actor #{id}', id=actor_id))

    def _timeline_snapshot_text(self, item, latest_event):
        if not item:
            return self._gov_t(
                'timeline.no_selection',
                default='No item selected. Choose a Process, ADR, or KA to view governance history.',
            )
        owner = self._actor_name_label(item.get('owner_actor_id'))
        validator = self._actor_name_label(item.get('validator_actor_id'))
        return self._gov_t(
            'timeline.snapshot',
            default=(
                'Status: {status} | Version: {version} | Owner: {owner} | Validator: {validator} | '
                'Effective: {effective} | Next review: {next_review} | '
                'Latest action: {latest} | Last updated: {updated}'
            ),
            status=item.get('status') or 'Draft',
            version=item.get('version') or 'v1.0',
            owner=owner,
            validator=validator,
            effective=item.get('effective_date') or '—',
            next_review=item.get('next_review_date') or '—',
            latest=(latest_event or {}).get('event_type') or '—',
            updated=item.get('updated_at') or '—',
        )

    def _render_timeline(self, kind, item_id, item):
        if not hasattr(self, 'timeline_listbox'):
            return
        self.timeline_listbox.delete(0, tk.END)
        if not item_id:
            self.timeline_snapshot_var.set(self._gov_t(
                'timeline.no_selection',
                default='No item selected. Choose a Process, ADR, or KA to view governance history.',
            ))
            self.timeline_stats_var.set(self._gov_t('timeline.stats', default='Timeline'))
            self.timeline_empty_var.set(self._gov_t('timeline.empty_initial', default='No timeline events to show yet.'))
            return
        events = get_item_timeline(self._timeline_entity_type(kind), item_id, limit=400)
        selected = (self.timeline_filter_var.get() if hasattr(self, 'timeline_filter_var') else 'All events')
        filtered = []
        for ev in events:
            et = (ev.get('event_type') or '').lower()
            src = (ev.get('source') or '').lower()
            if selected == 'Governance only' and not any(k in et for k in ('submitted', 'approved', 'published', 'retired', 'reviewed', 'changes', 'resubmitted', 'status', 'created', 'deleted')):
                continue
            if selected == 'Review / feedback only' and not ('feedback' in et or 'request changes' in et or src in ('review_comments', 'ka_feedback')):
                continue
            if selected == 'Version events only' and not ('version' in et or 'superseded' in et):
                continue
            filtered.append(ev)
        if hasattr(self, 'timeline_sort_var') and self.timeline_sort_var.get() == 'Oldest first':
            filtered = list(reversed(filtered))

        latest = filtered[0] if filtered else (events[0] if events else None)
        self.timeline_snapshot_var.set(self._timeline_snapshot_text(item or {}, latest))
        self.timeline_stats_var.set(self._gov_t('timeline.stats_count', default='Timeline • {count} events', count=len(filtered)))
        if not filtered:
            self.timeline_empty_var.set(self._gov_t('timeline.empty_filtered', default='No timeline events match this filter yet.'))
            return
        self.timeline_empty_var.set('')
        for ev in filtered:
            ts = ev.get('timestamp') or ''
            actor = ev.get('actor_name') or (
                self._gov_t('feedback.actor_placeholder', default='Actor #{id}', id=ev.get('actor_id'))
                if ev.get('actor_id')
                else self._gov_t('timeline.system', default='System')
            )
            status_part = ''
            if ev.get('from_status') or ev.get('to_status'):
                status_part = f" | {ev.get('from_status') or '—'} -> {ev.get('to_status') or '—'}"
            # PART 7a: colored bullets in front of each event line based on event type.
            event_type = (ev.get('event_type') or '').lower()
            if 'created' in event_type:
                bullet = '● '
            elif 'submitted' in event_type or 'request' in event_type:
                bullet = '◆ '
            elif 'published' in event_type or 'approved' in event_type:
                bullet = '★ '
            elif 'retired' in event_type or 'deleted' in event_type:
                bullet = '■ '
            elif 'reviewed' in event_type:
                bullet = '✓ '
            else:
                bullet = '• '
            line1 = f"{bullet}{ts} | {ev.get('event_type')} | {actor}{status_part}"
            line2 = ev.get('summary') or ''
            line3 = (ev.get('details') or '').strip()
            self.timeline_listbox.insert(tk.END, line1)
            if line2:
                self.timeline_listbox.insert(tk.END, f"    {line2}")
            if line3:
                self.timeline_listbox.insert(tk.END, f'    "{line3}"')
            self.timeline_listbox.insert(tk.END, '')

    def _build_timeline_panel(self, parent):
        panel = ttk.LabelFrame(parent, text=self._gov_t('timeline.panel_title', default='Governance History'))
        panel.grid_columnconfigure(0, weight=1)
        self.timeline_snapshot_var = tk.StringVar(value=self._gov_t(
            'timeline.no_selection',
            default='No item selected. Choose a Process, ADR, or KA to view governance history.',
        ))
        self.timeline_stats_var = tk.StringVar(value=self._gov_t('timeline.stats', default='Timeline'))
        self.timeline_empty_var = tk.StringVar(value='')
        self.timeline_filter_var = tk.StringVar(value='All events')
        self.timeline_sort_var = tk.StringVar(value='Newest first')
        ttk.Label(panel, textvariable=self.timeline_snapshot_var, style='Muted.TLabel', wraplength=980, justify='left').grid(row=0, column=0, sticky='ew', padx=10, pady=(8, 4))
        ctrl = ttk.Frame(panel)
        ctrl.grid(row=1, column=0, sticky='ew', padx=10, pady=(0, 6))
        ttk.Label(ctrl, text=self._gov_t('timeline.view_label', default='View')).pack(side=tk.LEFT)
        cmb = ttk.Combobox(ctrl, state='readonly', width=22, textvariable=self.timeline_filter_var, values=['All events', 'Governance only', 'Review / feedback only', 'Version events only'])
        cmb.pack(side=tk.LEFT, padx=(6, 10))
        cmb.bind('<<ComboboxSelected>>', lambda _e: self._refresh_active_timeline())
        ttk.Label(ctrl, text=self._gov_t('timeline.sort_label', default='Sort')).pack(side=tk.LEFT)
        sort = ttk.Combobox(ctrl, state='readonly', width=14, textvariable=self.timeline_sort_var, values=['Newest first', 'Oldest first'])
        sort.pack(side=tk.LEFT, padx=(6, 0))
        sort.bind('<<ComboboxSelected>>', lambda _e: self._refresh_active_timeline())
        ttk.Button(ctrl, text=self._gov_t('evidence.open_button', default='Evidence Sheet'), style='Secondary.TButton', command=self.open_current_evidence_sheet).pack(side=tk.LEFT, padx=(10, 6))
        ttk.Button(ctrl, text=self._gov_t('evidence.export_button', default='Export Evidence Sheet'), style='Secondary.TButton', command=self.export_current_evidence_sheet).pack(side=tk.LEFT)
        ttk.Label(ctrl, textvariable=self.timeline_stats_var, style='Muted.TLabel').pack(side=tk.RIGHT)
        wrap = ttk.Frame(panel)
        wrap.grid(row=2, column=0, sticky='nsew', padx=10, pady=(0, 8))
        panel.grid_rowconfigure(2, weight=1)
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        self.timeline_listbox = tk.Listbox(wrap, height=9)
        self.timeline_listbox.grid(row=0, column=0, sticky='nsew')
        sb = ttk.Scrollbar(wrap, orient='vertical', command=self.timeline_listbox.yview)
        sb.grid(row=0, column=1, sticky='ns')
        self.timeline_listbox.configure(yscrollcommand=sb.set)
        ttk.Label(panel, textvariable=self.timeline_empty_var, style='Muted.TLabel').grid(row=3, column=0, sticky='w', padx=10, pady=(0, 8))
        return panel

    def _refresh_active_timeline(self):
        if self.is_model_tab_active('Process Form') and self.selected_process_id:
            self._render_timeline('Process', self.selected_process_id, get_process_by_id(self.selected_process_id) or {})
        elif self.is_model_tab_active('Knowledge Assets') and self.current_asset_id:
            asset = get_knowledge_asset(self.current_asset_id) or {}
            kind = (asset.get('asset_type') or 'ADR').upper()
            self._render_timeline(kind, self.current_asset_id, asset)


    def _current_evidence_target(self):
        if self.is_model_tab_active('Process Form') and self.selected_process_id:
            return 'Process', int(self.selected_process_id)
        if self.is_model_tab_active('Knowledge Assets') and self.current_asset_id:
            asset = get_knowledge_asset(self.current_asset_id) or {}
            kind = (asset.get('asset_type') or 'ADR').upper()
            return kind, int(self.current_asset_id)
        return None, None

    def open_current_evidence_sheet(self):
        kind, entity_id = self._current_evidence_target()
        if not entity_id:
            return messagebox.showinfo(
                self._gov_t('dialog.evidence_sheet_title', default='Evidence Sheet'),
                self._gov_t('dialog.select_item_first', default='Select a Process/ADR/KA item first.'),
            )
        try:
            evidence = build_item_evidence(kind, entity_id, actor_id=self.current_user_actor_id)
        except PermissionError as exc:
            return messagebox.showwarning(self._gov_t('dialog.evidence_sheet_title', default='Evidence Sheet'), str(exc))
        except Exception as exc:
            return messagebox.showerror(
                self._gov_t('dialog.evidence_sheet_title', default='Evidence Sheet'),
                self._gov_t('dialog.evidence_sheet_build_failed', default='Unable to build evidence sheet\n{error}', error=exc),
            )

        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('evidence.dialog_title', default='Evidence Sheet — {kind} #{id}', kind=kind, id=entity_id))
        dlg.geometry('960x700')
        outer = ttk.Frame(dlg, padding=10)
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(0, weight=1)
        outer.rowconfigure(0, weight=1)

        txt = tk.Text(outer, wrap='word')
        txt.grid(row=0, column=0, sticky='nsew')
        sb = ttk.Scrollbar(outer, orient='vertical', command=txt.yview)
        sb.grid(row=0, column=1, sticky='ns')
        txt.configure(yscrollcommand=sb.set)

        snap = evidence.get('governance_snapshot', {})
        ident = evidence.get('identity', {})
        unknown_actor = self._gov_t('evidence.unknown_actor', default='Unknown')
        txt.insert('end', self._gov_t('evidence.dialog_title', default='Evidence Sheet — {kind} #{id}', kind=ident.get('type'), id=ident.get('id')) + '\n')
        txt.insert('end', '=' * 90 + '\n\n')
        txt.insert('end', self._gov_t('evidence.section.snapshot', default='Current Governance Snapshot') + '\n')
        txt.insert('end', '-' * 90 + '\n')
        for k, v in snap.items():
            txt.insert('end', f"{self._gov_evidence_field_label(k)}: {v if v not in (None, '') else '—'}\n")
        txt.insert('end', '\n' + self._gov_t('evidence.section.identity', default='Identity') + '\n' + '-' * 90 + '\n')
        for k, v in ident.items():
            txt.insert('end', f"{self._gov_evidence_field_label(k)}: {v if v not in (None, '') else '—'}\n")
        txt.insert('end', '\n' + self._gov_t('evidence.section.ownership', default='Governance Ownership') + '\n' + '-' * 90 + '\n')
        for k, v in evidence.get('ownership', {}).items():
            txt.insert('end', f"{self._gov_evidence_field_label(k)}: {v if v not in (None, '') else '—'}\n")
        txt.insert('end', '\n' + self._gov_t('evidence.section.dates', default='Governance Dates') + '\n' + '-' * 90 + '\n')
        for k, v in evidence.get('dates', {}).items():
            txt.insert('end', f"{self._gov_evidence_field_label(k)}: {v if v not in (None, '') else '—'}\n")
        txt.insert('end', '\n' + self._gov_t('evidence.section.timeline', default='Timeline / History') + '\n' + '-' * 90 + '\n')
        for ev in evidence.get('timeline', []):
            txt.insert('end', f"- {ev.get('timestamp') or '—'} | {ev.get('event_type') or '—'} | {ev.get('actor_name') or unknown_actor} | {ev.get('summary') or ''}\n")
            if ev.get('details'):
                txt.insert('end', '  ' + self._gov_t('evidence.notes_prefix', default='Notes: {value}', value=ev.get('details')) + '\n')
        txt.insert('end', '\n' + self._gov_t('evidence.section.feedback', default='Review / Feedback Evidence') + '\n' + '-' * 90 + '\n')
        for rc in evidence.get('review_feedback', {}).get('request_changes_history', []):
            txt.insert('end', f"- {rc.get('created_at') or '—'} | {rc.get('author_name') or unknown_actor} | {rc.get('message') or ''}\n")
        for fb in evidence.get('review_feedback', {}).get('ka_feedback', []):
            label = self._gov_t('evidence.helpful', default='Helpful') if fb.get('helpful') else self._gov_t('evidence.not_helpful', default='Not Helpful')
            txt.insert('end', f"- {fb.get('timestamp') or '—'} | {label} | {fb.get('actor_name') or unknown_actor} | {fb.get('notes') or ''}\n")
        txt.insert('end', '\n' + self._gov_t('evidence.section.version_lineage', default='Version Lineage') + '\n' + '-' * 90 + '\n')
        for k, v in evidence.get('version_lineage', {}).items():
            txt.insert('end', f"{self._gov_evidence_field_label(k)}: {v if v not in (None, '') else '—'}\n")
        txt.configure(state='disabled')

    def export_current_evidence_sheet(self):
        kind, entity_id = self._current_evidence_target()
        if not entity_id:
            return messagebox.showinfo(
                self._gov_t('dialog.export_evidence_title', default='Export Evidence Sheet'),
                self._gov_t('dialog.select_item_first', default='Select a Process/ADR/KA item first.'),
            )
        path = filedialog.asksaveasfilename(
            title=self._gov_t('dialog.export_evidence_title', default='Export Evidence Sheet'),
            defaultextension='.md',
            filetypes=[
                (self._gov_t('evidence.filetype.markdown', default='Markdown'), '*.md'),
                (self._gov_t('evidence.filetype.html', default='HTML'), '*.html'),
            ],
            initialfile=f"evidence_{kind.lower()}_{entity_id}.md",
        )
        if not path:
            return
        fmt = 'html' if path.lower().endswith('.html') else 'markdown'
        try:
            export_item_evidence(kind, entity_id, path, actor_id=self.current_user_actor_id, format=fmt)
        except Exception as exc:
            return messagebox.showerror(
                self._gov_t('dialog.export_evidence_title', default='Export Evidence Sheet'),
                self._gov_t('dialog.export_failed', default='Export failed\n{error}', error=exc),
            )
        messagebox.showinfo(
            self._gov_t('dialog.export_evidence_title', default='Export Evidence Sheet'),
            self._gov_t('dialog.evidence_exported_to', default='Evidence exported to\n{path}', path=path),
        )

    def _refresh_governance_tab(self, tab_name):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_page_active('Governance'):
            return
        if tab_name is None:
            LOGGER.debug('[ui-safe] skip Governance refresh: tab unavailable')
            return
        notebook = getattr(self, 'governance_notebook', None)
        if not widget_exists(notebook):
            LOGGER.debug('[ui-safe] skip Governance refresh: notebook unavailable')
            return
        if not can_view_tab(self._current_user_role(), 'Governance', tab_name):
            tab_name = self._select_allowed_tab(notebook, self.governance_tab_ids, 'Governance', 'Validation Queue')
            if not tab_name or not can_view_tab(self._current_user_role(), 'Governance', tab_name):
                self.show_page(self._first_allowed_page())
                return
        self._ensure_governance_tab_built(tab_name)
        if tab_name == 'Validation Queue':
            self.refresh_governance_queue()
        elif tab_name == 'Review Calendar':
            self.refresh_review_calendar()
        elif tab_name == 'Decisions':
            self._refresh_decisions_tab()
        elif tab_name == 'Meetings':
            self._refresh_meetings_tab()
        elif tab_name == 'RACI Matrix':
            self._refresh_raci_matrix_tab()

    # ------------------------------------------------------------------
    # Decisions tab
    # ------------------------------------------------------------------

    def _build_decisions_tab(self, frame):
        role = self._current_user_role()
        can_write = role in ('Reviewer', 'Admin')
        self._dec_can_write = can_write

        content = ttk.Frame(frame, padding=(PADX, PADY))
        content.grid(row=0, column=0, sticky='nsew')
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(2, weight=1)

        title_row = ttk.Frame(content)
        title_row.grid(row=0, column=0, sticky='ew')
        title_row.grid_columnconfigure(2, weight=1)
        ttk.Label(title_row, text=self._gov_t('decisions.title', default='Decision Log'), style='Title.TLabel').grid(row=0, column=0, sticky='w', padx=(0, 6))
        create_help_button(
            title_row,
            on_click=lambda: self._show_review_approve_tab_help_popup('Decisions'),
        ).grid(row=0, column=1, sticky='w')

        filters = ttk.Frame(content)
        filters.grid(row=1, column=0, sticky='ew', pady=(4, 8))
        filters.grid_columnconfigure(3, weight=1)

        ttk.Label(filters, text=self._gov_t('filter.status', default='Status')).grid(row=0, column=0, sticky='w', padx=(0, 6))
        self._dec_status_var = tk.StringVar(value='All')
        ttk.Combobox(
            filters, textvariable=self._dec_status_var, state='readonly',
            values=['All', 'Open', 'In Progress', 'Closed'], width=14,
        ).grid(row=0, column=1, padx=(0, 12))

        if can_write:
            ttk.Button(
                filters, text=self._gov_t('decisions.action.new', default='New Decision'),
                command=self._open_new_decision_dialog,
            ).grid(row=0, column=2, padx=(0, 8))

        ttk.Button(
            filters, text=self._gov_t('action.refresh', default='Refresh'),
            command=self._refresh_decisions_tab,
        ).grid(row=0, column=3, sticky='e')

        table_wrap = ttk.Frame(content)
        table_wrap.grid(row=2, column=0, sticky='nsew')
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        cols = ('id', 'date', 'decision_summary', 'owner', 'due_date', 'status')
        self._dec_tv = ttk.Treeview(table_wrap, columns=cols, show='headings', selectmode='browse')
        headings = {
            'id': self._gov_t('decisions.col.id', default='ID'),
            'date': self._gov_t('decisions.col.date', default='Date'),
            'decision_summary': self._gov_t('decisions.col.summary', default='Summary'),
            'owner': self._gov_t('decisions.col.owner', default='Owner'),
            'due_date': self._gov_t('decisions.col.due_date', default='Due Date'),
            'status': self._gov_t('decisions.col.status', default='Status'),
        }
        # PART 3: widen Owner so full names render; ensure Due Date and Status columns
        # are wide enough not to truncate.
        widths = {'id': 60, 'date': 100, 'decision_summary': 340, 'owner': 200, 'due_date': 110, 'status': 130}
        min_widths = {'id': 50, 'date': 90, 'decision_summary': 240, 'owner': 180, 'due_date': 100, 'status': 120}
        for col in cols:
            self._dec_tv.heading(col, text=headings[col])
            self._dec_tv.column(
                col,
                width=widths[col],
                minwidth=min_widths[col],
                anchor='w' if col in ('decision_summary', 'owner') else 'center',
                stretch=(col == 'decision_summary'),
            )
        self._dec_tv.grid(row=0, column=0, sticky='nsew')
        dec_scroll = ttk.Scrollbar(table_wrap, orient='vertical', command=self._dec_tv.yview)
        dec_scroll.grid(row=0, column=1, sticky='ns')
        self._dec_tv.configure(yscrollcommand=dec_scroll.set)
        # PART 3: horizontal scrollbar for Decisions treeview.
        dec_hscroll = ttk.Scrollbar(table_wrap, orient='horizontal', command=self._dec_tv.xview)
        dec_hscroll.grid(row=1, column=0, sticky='ew')
        self._dec_tv.configure(xscrollcommand=dec_hscroll.set)

        if can_write:
            self._dec_tv.bind('<Double-1>', lambda _e: self._open_edit_decision_dialog())

        self._dec_table_wrap = table_wrap
        self._dec_empty_state = create_empty_state(
            content,
            icon='📋',
            message_key='governance.decisions.empty',
            tr_func=self.tr,
        )
        self._dec_empty_state.grid(row=2, column=0, sticky='nsew')
        self._dec_empty_state.grid_remove()

        # PART 6: Actions section with Open/Edit/Close, matching the Validation Queue pattern.
        actions = ttk.LabelFrame(content, text=self._gov_t('actions.title', default='Actions'))
        actions.grid(row=3, column=0, sticky='ew', pady=(8, 0))
        self._dec_open_btn = ttk.Button(
            actions,
            text=self.tr('review_approve.v2.actions.open_decision', default='Open Decision'),
            command=self._decisions_open_selected,
        )
        self._dec_open_btn.grid(row=0, column=0, padx=(8, 6), pady=4, sticky='w')
        self._dec_edit_btn = ttk.Button(
            actions,
            text=self.tr('review_approve.v2.actions.edit_decision', default='Edit Decision'),
            command=self._decisions_edit_selected,
        )
        self._dec_edit_btn.grid(row=0, column=1, padx=6, pady=4, sticky='w')
        self._dec_close_btn = ttk.Button(
            actions,
            text=self.tr('review_approve.v2.actions.close_decision', default='Close Decision'),
            command=self._decisions_close_selected,
        )
        self._dec_close_btn.grid(row=0, column=2, padx=6, pady=4, sticky='w')

        self._dec_action_status_var = tk.StringVar(
            value=self.tr('review_approve.v2.hint.select_decision', default='Select a decision to act.'),
        )
        ttk.Label(actions, textvariable=self._dec_action_status_var, style='Muted.TLabel').grid(
            row=1, column=0, columnspan=4, padx=(12, 8), pady=(2, 4), sticky='w',
        )
        self._dec_tv.bind('<<TreeviewSelect>>', lambda _e: self._update_decisions_action_states())

        self._dec_status_var.trace_add('write', lambda *_: self._refresh_decisions_tab())
        self._dec_rows_by_iid = {}
        self._update_decisions_action_states()

    def _tr_decision_status(self, code):
        if not code:
            return ''
        key = f"decisions.status.{str(code).lower().replace(' ', '_')}"
        return self._gov_t(key, default=code)

    def _refresh_decisions_tab(self):
        tv = getattr(self, '_dec_tv', None)
        if not widget_exists(tv):
            return
        tv.delete(*tv.get_children())
        self._dec_rows_by_iid = {}
        status_filter = getattr(self, '_dec_status_var', None)
        flt = status_filter.get() if status_filter else 'All'
        try:
            rows = list_governance_decisions(status_filter=flt if flt != 'All' else None)
        except Exception as exc:
            LOGGER.error('Failed to load governance decisions: %s', exc)
            return
        for row in rows:
            iid = f"dec_{row['id']}"
            tv.insert('', 'end', iid=iid, values=(
                row['id'],
                row.get('date') or '',
                row.get('decision_summary') or '',
                row.get('owner_name') or '',
                row.get('due_date') or '',
                self._tr_decision_status(row.get('status')),
            ))
            self._dec_rows_by_iid[iid] = row
        empty_state = getattr(self, '_dec_empty_state', None)
        table_wrap = getattr(self, '_dec_table_wrap', None)
        if empty_state is not None and table_wrap is not None:
            if rows:
                empty_state.grid_remove()
                table_wrap.grid()
            else:
                table_wrap.grid_remove()
                empty_state.grid()
        if hasattr(self, '_update_decisions_action_states'):
            self._update_decisions_action_states()

    def _open_new_decision_dialog(self):
        role = self._current_user_role()
        if role not in ('Reviewer', 'Admin'):
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t('decisions.error.only_reviewer_admin', default='Only Reviewers and Admins can create decisions.'),
            )
            return
        self._open_decision_dialog(decision=None)

    def _open_edit_decision_dialog(self):
        tv = getattr(self, '_dec_tv', None)
        if not tv:
            return
        sel = tv.selection()
        if not sel:
            return
        row = self._dec_rows_by_iid.get(sel[0])
        if not row:
            return
        self._open_decision_dialog(decision=row)

    def _decisions_selected_row(self):
        if not hasattr(self, '_dec_tv'):
            return None
        tv = self._dec_tv
        if not widget_exists(tv):
            return None
        sel = tv.selection()
        if not sel:
            return None
        return self._dec_rows_by_iid.get(sel[0])

    def _update_decisions_action_states(self):
        if not hasattr(self, '_dec_open_btn'):
            return
        row = self._decisions_selected_row()
        can_open = row is not None
        can_write = bool(getattr(self, '_dec_can_write', False))
        can_edit = can_open and can_write
        # Owner-only quick close: enabled when row is selected, current user owns it,
        # and status is not already Closed.
        owner_actor_id = (row or {}).get('owner_actor_id') if row else None
        my_actor = getattr(self, 'current_user_actor_id', None)
        is_owner = bool(my_actor) and owner_actor_id == my_actor
        already_closed = (row or {}).get('status') == 'Closed'
        can_close = can_open and (can_write or is_owner) and not already_closed

        if hasattr(self, '_dec_open_btn'):
            self._dec_open_btn.configure(state='normal' if can_open else 'disabled')
        if hasattr(self, '_dec_edit_btn'):
            self._dec_edit_btn.configure(state='normal' if can_edit else 'disabled')
        if hasattr(self, '_dec_close_btn'):
            self._dec_close_btn.configure(state='normal' if can_close else 'disabled')
        if hasattr(self, '_dec_action_status_var'):
            if not row:
                self._dec_action_status_var.set(
                    self.tr('review_approve.v2.hint.select_decision', default='Select a decision to act.'),
                )
            else:
                self._dec_action_status_var.set(
                    self._gov_t(
                        'decisions.status.selected',
                        default='Selected decision #{id}',
                        id=row.get('id'),
                    )
                )

    def _decisions_open_selected(self):
        row = self._decisions_selected_row()
        if not row:
            return
        self._open_decision_view_dialog(row)

    def _decisions_edit_selected(self):
        if not getattr(self, '_dec_can_write', False):
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t('decisions.error.only_reviewer_admin', default='Only Reviewers and Admins can create decisions.'),
            )
            return
        self._open_edit_decision_dialog()

    def _decisions_close_selected(self):
        row = self._decisions_selected_row()
        if not row:
            return
        if row.get('status') == 'Closed':
            return
        my_actor = getattr(self, 'current_user_actor_id', None)
        is_owner = bool(my_actor) and row.get('owner_actor_id') == my_actor
        can_write = bool(getattr(self, '_dec_can_write', False))
        if not (is_owner or can_write):
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t(
                    'decisions.error.close_not_owner',
                    default='Only the decision owner, Reviewers, or Admins can close this decision.',
                ),
            )
            return
        try:
            update_governance_decision(row['id'], {**row, 'status': 'Closed'})
        except Exception as exc:
            messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc))
            return
        self._refresh_decisions_tab()

    def _open_decision_view_dialog(self, row):
        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('decisions.dialog.view_title', default='Decision #{id}', id=row.get('id')))
        dlg.geometry('640x520')
        dlg.transient(self)
        dlg.grab_set()
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(1, weight=1)

        rows = [
            (self._gov_t('decisions.field.date', default='Date (YYYY-MM-DD)'), row.get('date') or '—'),
            (self._gov_t('decisions.field.summary', default='Summary'), row.get('decision_summary') or '—'),
            (self._gov_t('decisions.field.due_date', default='Due Date (YYYY-MM-DD)'), row.get('due_date') or '—'),
            (self._gov_t('decisions.field.owner_actor_id', default='Owner Actor ID'), row.get('owner_name') or row.get('owner_actor_id') or '—'),
            (self._gov_t('decisions.field.status', default='Status'), self._tr_decision_status(row.get('status'))),
        ]
        for r, (label, value) in enumerate(rows):
            ttk.Label(outer, text=label, anchor='w').grid(row=r, column=0, sticky='w', pady=4, padx=(0, 12))
            ttk.Label(outer, text=str(value), anchor='w').grid(row=r, column=1, sticky='ew', pady=4)

        # Rationale block
        ttk.Label(outer, text=self._gov_t('decisions.field.rationale', default='Rationale'), anchor='nw').grid(
            row=len(rows), column=0, sticky='nw', pady=4, padx=(0, 12),
        )
        rationale_txt = tk.Text(outer, height=10, wrap='word')
        rationale_txt.grid(row=len(rows), column=1, sticky='nsew', pady=4)
        rationale_txt.insert('1.0', row.get('rationale') or '')
        rationale_txt.configure(state='disabled')
        outer.rowconfigure(len(rows), weight=1)

        ttk.Button(outer, text=self.tr('common.action.close', default='Close'), command=dlg.destroy).grid(
            row=len(rows) + 1, column=0, columnspan=2, sticky='e', pady=(12, 0),
        )

    def _open_decision_dialog(self, decision=None):
        is_edit = decision is not None
        dlg = tk.Toplevel(self)
        dlg.title(
            self._gov_t('decisions.dialog.edit_title', default='Edit Decision Status')
            if is_edit
            else self._gov_t('decisions.dialog.new_title', default='New Decision')
        )
        dlg.geometry('560x520')
        dlg.grab_set()

        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(1, weight=1)

        fields = [
            (self._gov_t('decisions.field.date', default='Date (YYYY-MM-DD)'), 'date'),
            (self._gov_t('decisions.field.summary', default='Summary'), 'decision_summary'),
            (self._gov_t('decisions.field.rationale', default='Rationale'), 'rationale'),
            (self._gov_t('decisions.field.due_date', default='Due Date (YYYY-MM-DD)'), 'due_date'),
        ]
        vars_ = {}
        for r, (label, key) in enumerate(fields):
            anchor = 'nw' if key == 'rationale' else 'w'
            ttk.Label(outer, text=label, anchor=anchor).grid(row=r, column=0, sticky=anchor, pady=4, padx=(0, 12))
            v = tk.StringVar(value=decision.get(key, '') if decision else '')
            vars_[key] = v
            if key in ('rationale',):
                txt = tk.Text(outer, height=5, wrap='word')
                txt.grid(row=r, column=1, sticky='ew', pady=4)
                if decision and decision.get(key):
                    txt.insert('1.0', decision.get(key, ''))
                vars_[key] = txt
            else:
                ttk.Entry(outer, textvariable=v).grid(row=r, column=1, sticky='ew', pady=4)

        # Owner
        r_owner = len(fields)
        ttk.Label(outer, text=self._gov_t('decisions.field.owner_actor_id', default='Owner Actor ID')).grid(row=r_owner, column=0, sticky='w', pady=4, padx=(0, 12))
        owner_var = tk.StringVar(value=str(decision.get('owner_actor_id', '') or '') if decision else '')
        ttk.Entry(outer, textvariable=owner_var).grid(row=r_owner, column=1, sticky='ew', pady=4)

        # Status
        r_status = r_owner + 1
        ttk.Label(outer, text=self._gov_t('decisions.field.status', default='Status')).grid(row=r_status, column=0, sticky='w', pady=4, padx=(0, 12))
        status_var = tk.StringVar(value=decision.get('status', 'Open') if decision else 'Open')
        ttk.Combobox(
            outer, textvariable=status_var, state='readonly',
            values=['Open', 'In Progress', 'Closed'],
        ).grid(row=r_status, column=1, sticky='ew', pady=4)

        btn_frame = ttk.Frame(outer)
        btn_frame.grid(row=r_status + 1, column=0, columnspan=2, sticky='ew', pady=(16, 0))

        def _save():
            rationale_widget = vars_.get('rationale')
            rationale_val = (
                rationale_widget.get('1.0', 'end-1c')
                if isinstance(rationale_widget, tk.Text)
                else rationale_widget.get()
            )
            data = {
                'date': vars_['date'].get().strip(),
                'decision_summary': vars_['decision_summary'].get().strip(),
                'rationale': rationale_val.strip(),
                'due_date': vars_['due_date'].get().strip(),
                'owner_actor_id': int(owner_var.get()) if owner_var.get().strip().isdigit() else None,
                'status': status_var.get(),
                'created_by_actor_id': getattr(self, 'current_user_actor_id', None),
            }
            if not data['decision_summary']:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self._gov_t('decisions.validation.summary_required', default='Summary is required.'),
                    parent=dlg,
                )
                return
            try:
                if is_edit:
                    update_governance_decision(decision['id'], data)
                else:
                    insert_governance_decision(data)
            except Exception as exc:
                messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc), parent=dlg)
                return
            dlg.destroy()
            self._refresh_decisions_tab()

        ttk.Button(btn_frame, text=self.tr('common.action.save', default='Save'), command=_save).pack(side='right', padx=(8, 0))
        ttk.Button(btn_frame, text=self.tr('common.action.cancel', default='Cancel'), command=dlg.destroy).pack(side='right', padx=(0, 4))

    # ------------------------------------------------------------------
    # Meetings tab
    # ------------------------------------------------------------------

    def _build_meetings_tab(self, frame):
        role = self._current_user_role()
        can_write = role in ('Reviewer', 'Admin')
        self._mtg_can_write = can_write

        content = ttk.Frame(frame, padding=(PADX, PADY))
        content.grid(row=0, column=0, sticky='nsew')
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(2, weight=1)

        title_row = ttk.Frame(content)
        title_row.grid(row=0, column=0, sticky='ew')
        title_row.grid_columnconfigure(2, weight=1)
        ttk.Label(title_row, text=self._gov_t('meetings.title', default='Meeting Rhythm'), style='Title.TLabel').grid(row=0, column=0, sticky='w', padx=(0, 6))
        create_help_button(
            title_row,
            on_click=lambda: self._show_review_approve_tab_help_popup('Meetings'),
        ).grid(row=0, column=1, sticky='w')

        filters = ttk.Frame(content)
        filters.grid(row=1, column=0, sticky='ew', pady=(4, 8))
        filters.grid_columnconfigure(3, weight=1)

        ttk.Label(filters, text=self._gov_t('filter.type', default='Type')).grid(row=0, column=0, sticky='w', padx=(0, 6))
        self._mtg_type_var = tk.StringVar(value='All')
        ttk.Combobox(
            filters, textvariable=self._mtg_type_var, state='readonly',
            values=['All', 'Weekly', 'Monthly', 'Quarterly'], width=14,
        ).grid(row=0, column=1, padx=(0, 12))

        if can_write:
            ttk.Button(
                filters, text=self._gov_t('meetings.action.record', default='Record Meeting'),
                command=self._open_new_meeting_dialog,
            ).grid(row=0, column=2, padx=(0, 8))

        ttk.Button(
            filters, text=self._gov_t('action.refresh', default='Refresh'),
            command=self._refresh_meetings_tab,
        ).grid(row=0, column=3, sticky='e')

        table_wrap = ttk.Frame(content)
        table_wrap.grid(row=2, column=0, sticky='nsew')
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        cols = ('id', 'meeting_type', 'scheduled_date', 'actual_date', 'summary')
        self._mtg_tv = ttk.Treeview(table_wrap, columns=cols, show='headings', selectmode='browse')
        headings = {
            'id': self._gov_t('meetings.col.id', default='ID'),
            'meeting_type': self._gov_t('meetings.col.type', default='Type'),
            'scheduled_date': self._gov_t('meetings.col.scheduled', default='Scheduled'),
            'actual_date': self._gov_t('meetings.col.actual', default='Actual'),
            'summary': self._gov_t('meetings.col.summary', default='Summary'),
        }
        widths = {'id': 60, 'meeting_type': 110, 'scheduled_date': 120, 'actual_date': 120, 'summary': 360}
        min_widths = {'id': 50, 'meeting_type': 100, 'scheduled_date': 110, 'actual_date': 110, 'summary': 240}
        for col in cols:
            self._mtg_tv.heading(col, text=headings[col])
            self._mtg_tv.column(
                col,
                width=widths[col],
                minwidth=min_widths[col],
                anchor='w' if col == 'summary' else 'center',
                stretch=(col == 'summary'),
            )
        self._mtg_tv.grid(row=0, column=0, sticky='nsew')
        mtg_scroll = ttk.Scrollbar(table_wrap, orient='vertical', command=self._mtg_tv.yview)
        mtg_scroll.grid(row=0, column=1, sticky='ns')
        self._mtg_tv.configure(yscrollcommand=mtg_scroll.set)
        # PART 3: horizontal scrollbar for Meetings treeview.
        mtg_hscroll = ttk.Scrollbar(table_wrap, orient='horizontal', command=self._mtg_tv.xview)
        mtg_hscroll.grid(row=1, column=0, sticky='ew')
        self._mtg_tv.configure(xscrollcommand=mtg_hscroll.set)

        self._mtg_table_wrap = table_wrap
        self._mtg_empty_state = create_empty_state(
            content,
            icon='🤝',
            message_key='governance.meetings.empty',
            tr_func=self.tr,
        )
        self._mtg_empty_state.grid(row=2, column=0, sticky='nsew')
        self._mtg_empty_state.grid_remove()

        # PART 7: Actions section for Meetings tab — Open and Edit, matching Validation Queue.
        actions = ttk.LabelFrame(content, text=self._gov_t('actions.title', default='Actions'))
        actions.grid(row=3, column=0, sticky='ew', pady=(8, 0))
        self._mtg_open_btn = ttk.Button(
            actions,
            text=self.tr('review_approve.v2.actions.open_meeting', default='Open Meeting'),
            command=self._meetings_open_selected,
        )
        self._mtg_open_btn.grid(row=0, column=0, padx=(8, 6), pady=4, sticky='w')
        self._mtg_edit_btn = ttk.Button(
            actions,
            text=self.tr('review_approve.v2.actions.edit_meeting', default='Edit Meeting'),
            command=self._meetings_edit_selected,
        )
        self._mtg_edit_btn.grid(row=0, column=1, padx=6, pady=4, sticky='w')

        self._mtg_action_status_var = tk.StringVar(
            value=self.tr('review_approve.v2.hint.select_meeting', default='Select a meeting to act.'),
        )
        ttk.Label(actions, textvariable=self._mtg_action_status_var, style='Muted.TLabel').grid(
            row=1, column=0, columnspan=3, padx=(12, 8), pady=(2, 4), sticky='w',
        )
        self._mtg_tv.bind('<<TreeviewSelect>>', lambda _e: self._update_meetings_action_states())

        self._mtg_type_var.trace_add('write', lambda *_: self._refresh_meetings_tab())
        self._mtg_rows_by_iid = {}
        self._update_meetings_action_states()

    def _tr_meeting_type(self, code):
        if not code:
            return ''
        key = f"meetings.type.{str(code).lower().replace(' ', '_')}"
        return self._gov_t(key, default=code)

    def _refresh_meetings_tab(self):
        tv = getattr(self, '_mtg_tv', None)
        if not widget_exists(tv):
            return
        tv.delete(*tv.get_children())
        self._mtg_rows_by_iid = {}
        type_filter = getattr(self, '_mtg_type_var', None)
        flt = type_filter.get() if type_filter else 'All'
        try:
            rows = list_governance_meetings(type_filter=flt if flt != 'All' else None)
        except Exception as exc:
            LOGGER.error('Failed to load governance meetings: %s', exc)
            return
        for row in rows:
            iid = f"mtg_{row['id']}"
            tv.insert('', 'end', iid=iid, values=(
                row['id'],
                self._tr_meeting_type(row.get('meeting_type')),
                row.get('scheduled_date') or '',
                row.get('actual_date') or '',
                row.get('summary') or '',
            ))
            self._mtg_rows_by_iid[iid] = row
        empty_state = getattr(self, '_mtg_empty_state', None)
        table_wrap = getattr(self, '_mtg_table_wrap', None)
        if empty_state is not None and table_wrap is not None:
            if rows:
                empty_state.grid_remove()
                table_wrap.grid()
            else:
                table_wrap.grid_remove()
                empty_state.grid()
        if hasattr(self, '_update_meetings_action_states'):
            self._update_meetings_action_states()

    def _meetings_selected_row(self):
        if not hasattr(self, '_mtg_tv'):
            return None
        tv = self._mtg_tv
        if not widget_exists(tv):
            return None
        sel = tv.selection()
        if not sel:
            return None
        return self._mtg_rows_by_iid.get(sel[0])

    def _update_meetings_action_states(self):
        if not hasattr(self, '_mtg_open_btn'):
            return
        row = self._meetings_selected_row()
        can_open = row is not None
        can_edit = can_open and bool(getattr(self, '_mtg_can_write', False))
        if hasattr(self, '_mtg_open_btn'):
            self._mtg_open_btn.configure(state='normal' if can_open else 'disabled')
        if hasattr(self, '_mtg_edit_btn'):
            self._mtg_edit_btn.configure(state='normal' if can_edit else 'disabled')
        if hasattr(self, '_mtg_action_status_var'):
            if not row:
                self._mtg_action_status_var.set(
                    self.tr('review_approve.v2.hint.select_meeting', default='Select a meeting to act.'),
                )
            else:
                self._mtg_action_status_var.set(
                    self._gov_t(
                        'meetings.status.selected',
                        default='Selected meeting #{id}',
                        id=row.get('id'),
                    )
                )

    def _meetings_open_selected(self):
        row = self._meetings_selected_row()
        if not row:
            return
        self._open_meeting_view_dialog(row)

    def _meetings_edit_selected(self):
        if not getattr(self, '_mtg_can_write', False):
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t('meetings.error.only_reviewer_admin', default='Only Reviewers and Admins can record meetings.'),
            )
            return
        row = self._meetings_selected_row()
        if not row:
            return
        self._open_meeting_edit_dialog(row)

    def _open_meeting_view_dialog(self, row):
        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('meetings.dialog.view_title', default='Meeting #{id}', id=row.get('id')))
        dlg.geometry('640x520')
        dlg.transient(self)
        dlg.grab_set()
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(1, weight=1)

        rows = [
            (self._gov_t('meetings.field.type', default='Meeting Type'), self._tr_meeting_type(row.get('meeting_type'))),
            (self._gov_t('meetings.field.scheduled', default='Scheduled Date (YYYY-MM-DD)'), row.get('scheduled_date') or '—'),
            (self._gov_t('meetings.field.actual', default='Actual Date (YYYY-MM-DD)'), row.get('actual_date') or '—'),
            (self._gov_t('meetings.field.attendees', default='Attendee Actor IDs (comma-separated)'), row.get('attendees') or '—'),
            (self._gov_t('meetings.field.decision_ids', default='Decision IDs (comma-separated)'), row.get('decisions_taken') or '—'),
        ]
        for r, (label, value) in enumerate(rows):
            ttk.Label(outer, text=label, anchor='w').grid(row=r, column=0, sticky='w', pady=4, padx=(0, 12))
            ttk.Label(outer, text=str(value), anchor='w').grid(row=r, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.summary', default='Summary'), anchor='nw').grid(
            row=len(rows), column=0, sticky='nw', pady=4, padx=(0, 12),
        )
        summary_txt = tk.Text(outer, height=10, wrap='word')
        summary_txt.grid(row=len(rows), column=1, sticky='nsew', pady=4)
        summary_txt.insert('1.0', row.get('summary') or '')
        summary_txt.configure(state='disabled')
        outer.rowconfigure(len(rows), weight=1)

        ttk.Button(outer, text=self.tr('common.action.close', default='Close'), command=dlg.destroy).grid(
            row=len(rows) + 1, column=0, columnspan=2, sticky='e', pady=(12, 0),
        )

    def _open_meeting_edit_dialog(self, row):
        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('meetings.dialog.edit_title', default='Edit Meeting #{id}', id=row.get('id')))
        dlg.geometry('560x560')
        dlg.transient(self)
        dlg.grab_set()
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(1, weight=1)

        ttk.Label(outer, text=self._gov_t('meetings.field.type', default='Meeting Type')).grid(row=0, column=0, sticky='w', pady=4, padx=(0, 12))
        type_var = tk.StringVar(value=row.get('meeting_type') or 'Monthly')
        ttk.Combobox(
            outer, textvariable=type_var, state='readonly',
            values=['Weekly', 'Monthly', 'Quarterly'],
        ).grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.scheduled', default='Scheduled Date (YYYY-MM-DD)')).grid(row=1, column=0, sticky='w', pady=4, padx=(0, 12))
        sched_var = tk.StringVar(value=row.get('scheduled_date') or '')
        ttk.Entry(outer, textvariable=sched_var).grid(row=1, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.actual', default='Actual Date (YYYY-MM-DD)')).grid(row=2, column=0, sticky='w', pady=4, padx=(0, 12))
        actual_var = tk.StringVar(value=row.get('actual_date') or '')
        ttk.Entry(outer, textvariable=actual_var).grid(row=2, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.summary', default='Summary')).grid(row=3, column=0, sticky='nw', pady=4, padx=(0, 12))
        summary_txt = tk.Text(outer, height=8, wrap='word')
        summary_txt.grid(row=3, column=1, sticky='nsew', pady=4)
        summary_txt.insert('1.0', row.get('summary') or '')
        outer.grid_rowconfigure(3, weight=1)

        btn_frame = ttk.Frame(outer)
        btn_frame.grid(row=4, column=0, columnspan=2, sticky='ew', pady=(16, 0))

        def _save():
            data = {
                'meeting_type': type_var.get(),
                'scheduled_date': sched_var.get().strip(),
                'actual_date': actual_var.get().strip(),
                'summary': summary_txt.get('1.0', 'end-1c').strip(),
            }
            try:
                update_governance_meeting(row['id'], data)
            except Exception as exc:
                messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc), parent=dlg)
                return
            dlg.destroy()
            self._refresh_meetings_tab()

        ttk.Button(btn_frame, text=self.tr('common.action.save', default='Save'), command=_save).pack(side='right', padx=(8, 0))
        ttk.Button(btn_frame, text=self.tr('common.action.cancel', default='Cancel'), command=dlg.destroy).pack(side='right', padx=(0, 4))

    def _open_new_meeting_dialog(self):
        role = self._current_user_role()
        if role not in ('Reviewer', 'Admin'):
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t('meetings.error.only_reviewer_admin', default='Only Reviewers and Admins can record meetings.'),
            )
            return
        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('meetings.dialog.record_title', default='Record Meeting'))
        dlg.geometry('560x560')
        dlg.grab_set()

        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(1, weight=1)

        ttk.Label(outer, text=self._gov_t('meetings.field.type', default='Meeting Type')).grid(row=0, column=0, sticky='w', pady=4, padx=(0, 12))
        type_var = tk.StringVar(value='Monthly')
        ttk.Combobox(
            outer, textvariable=type_var, state='readonly',
            values=['Weekly', 'Monthly', 'Quarterly'],
        ).grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.scheduled', default='Scheduled Date (YYYY-MM-DD)')).grid(row=1, column=0, sticky='w', pady=4, padx=(0, 12))
        sched_var = tk.StringVar()
        ttk.Entry(outer, textvariable=sched_var).grid(row=1, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.actual', default='Actual Date (YYYY-MM-DD)')).grid(row=2, column=0, sticky='w', pady=4, padx=(0, 12))
        actual_var = tk.StringVar()
        ttk.Entry(outer, textvariable=actual_var).grid(row=2, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.attendees', default='Attendee Actor IDs (comma-separated)')).grid(row=3, column=0, sticky='w', pady=4, padx=(0, 12))
        attendees_var = tk.StringVar()
        ttk.Entry(outer, textvariable=attendees_var).grid(row=3, column=1, sticky='ew', pady=4)

        ttk.Label(outer, text=self._gov_t('meetings.field.summary', default='Summary')).grid(row=4, column=0, sticky='nw', pady=4, padx=(0, 12))
        summary_txt = tk.Text(outer, height=6, wrap='word')
        summary_txt.grid(row=4, column=1, sticky='nsew', pady=4)
        outer.grid_rowconfigure(4, weight=1)

        ttk.Label(outer, text=self._gov_t('meetings.field.decision_ids', default='Decision IDs (comma-separated)')).grid(row=5, column=0, sticky='w', pady=4, padx=(0, 12))
        dec_ids_var = tk.StringVar()
        ttk.Entry(outer, textvariable=dec_ids_var).grid(row=5, column=1, sticky='ew', pady=4)

        btn_frame = ttk.Frame(outer)
        btn_frame.grid(row=6, column=0, columnspan=2, sticky='ew', pady=(16, 0))

        def _save():
            raw_attendees = attendees_var.get().strip()
            try:
                attendee_ids = [int(x.strip()) for x in raw_attendees.split(',') if x.strip().isdigit()] if raw_attendees else []
            except ValueError:
                attendee_ids = []
            data = {
                'meeting_type': type_var.get(),
                'scheduled_date': sched_var.get().strip(),
                'actual_date': actual_var.get().strip(),
                'attendees': attendee_ids,
                'summary': summary_txt.get('1.0', 'end-1c').strip(),
                'decisions_taken': dec_ids_var.get().strip(),
                'created_by_actor_id': getattr(self, 'current_user_actor_id', None),
            }
            if not data['meeting_type']:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self._gov_t('meetings.validation.type_required', default='Meeting type is required.'),
                    parent=dlg,
                )
                return
            try:
                insert_governance_meeting(data)
            except Exception as exc:
                messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc), parent=dlg)
                return
            dlg.destroy()
            self._refresh_meetings_tab()

        ttk.Button(btn_frame, text=self.tr('common.action.save', default='Save'), command=_save).pack(side='right', padx=(8, 0))
        ttk.Button(btn_frame, text=self.tr('common.action.cancel', default='Cancel'), command=dlg.destroy).pack(side='right', padx=(0, 4))

    # ------------------------------------------------------------------
    # RACI Matrix tab
    # ------------------------------------------------------------------

    _RACI_ROLE_COLUMNS = (
        ('sponsor', 'Sponsor'),
        ('gov_committee', 'Gov Committee'),
        ('km_lead', 'KM Lead'),
        ('process_owner', 'Process Owner'),
        ('knowledge_owner', 'Knowledge Owner'),
        ('validator', 'Validator'),
        ('repo_admin', 'Repo Admin'),
        ('security', 'Security'),
        ('quality', 'Quality'),
    )
    _RACI_VALUE_COLORS = {
        'R': '#1976d2',
        'A': '#c62828',
        'C': '#f9a825',
        'I': '#757575',
        'A/R': '#6a1b9a',
    }
    _RACI_VALUE_CHOICES = ('', 'R', 'A', 'C', 'I', 'A/R')

    def _raci_role_label(self, key, default):
        return self._gov_t(f'raci.role.{key}', default=default)

    def _build_raci_matrix_tab(self, frame):
        role = self._current_user_role()
        can_write = role == 'Admin'

        content = ttk.Frame(frame, padding=(PADX, PADY))
        content.grid(row=0, column=0, sticky='nsew')
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(4, weight=1)

        title_row = ttk.Frame(content)
        title_row.grid(row=0, column=0, sticky='ew')
        title_row.grid_columnconfigure(2, weight=1)
        ttk.Label(title_row, text=self._gov_t('raci.title', default='RACI Matrix'), style='Title.TLabel').grid(row=0, column=0, sticky='w', padx=(0, 6))
        create_help_button(
            title_row,
            on_click=lambda: self._show_review_approve_tab_help_popup('RACI Matrix'),
        ).grid(row=0, column=1, sticky='w')
        ttk.Label(
            content,
            text=self._gov_t('raci.subtitle', default='Responsibilities across KM activities and governance roles (Annex A).'),
            style='Muted.TLabel',
        ).grid(row=1, column=0, sticky='w', pady=(2, 6))
        ttk.Label(
            content,
            text=self.tr(
                'governance.raci.intro',
                default='The RACI matrix defines who is Responsible, Accountable, Consulted, and Informed for each KM activity.',
            ),
            wraplength=900,
            justify='left',
        ).grid(row=2, column=0, sticky='ew', pady=(0, 8))

        # PART 8: RACI legend reads "R — Responsible / A — Accountable / C — Consulted /
        # I — Informed" (no redundant "R = R — ..." prefix). Each letter is color-coded.
        legend = ttk.Frame(content)
        legend.grid(row=3, column=0, sticky='ew', pady=(0, 6))
        legend_items = [
            ('R', self.tr('review_approve.v2.raci.role_responsible', default='Responsible')),
            ('A', self.tr('review_approve.v2.raci.role_accountable', default='Accountable')),
            ('C', self.tr('review_approve.v2.raci.role_consulted', default='Consulted')),
            ('I', self.tr('review_approve.v2.raci.role_informed', default='Informed')),
        ]
        col = 0
        for code, label in legend_items:
            letter = tk.Label(
                legend, text=code,
                fg=self._RACI_VALUE_COLORS.get(code, '#000000'),
                font=('Segoe UI', 10, 'bold'),
                padx=2, pady=1,
            )
            letter.grid(row=0, column=col, padx=(0, 2))
            ttk.Label(legend, text=f'— {label}').grid(row=0, column=col + 1, padx=(0, 16))
            col += 2
        if can_write:
            ttk.Button(legend, text=self._gov_t('raci.action.add_activity', default='Add Activity'), command=self._open_raci_add_activity_dialog).grid(
                row=0, column=col, padx=(12, 6), sticky='e',
            )
            col += 1
            # PART 9: Edit Activity / Remove Activity buttons (admin/governance role only).
            self._raci_edit_btn = ttk.Button(
                legend,
                text=self.tr('review_approve.v2.actions.edit_activity', default='Edit Activity'),
                command=self._open_raci_edit_activity_dialog,
            )
            self._raci_edit_btn.grid(row=0, column=col, padx=(0, 6), sticky='e')
            col += 1
            self._raci_remove_btn = ttk.Button(
                legend,
                text=self.tr('review_approve.v2.actions.remove_activity', default='Remove Activity'),
                command=self._raci_remove_selected,
            )
            self._raci_remove_btn.grid(row=0, column=col, padx=(0, 6), sticky='e')
            col += 1
        ttk.Button(legend, text=self._gov_t('action.refresh', default='Refresh'), command=self._refresh_raci_matrix_tab).grid(
            row=0, column=col, sticky='e',
        )

        table_wrap = ttk.Frame(content)
        table_wrap.grid(row=4, column=0, sticky='nsew')
        table_wrap.grid_rowconfigure(0, weight=1)
        table_wrap.grid_columnconfigure(0, weight=1)

        cols = ('activity',) + tuple(key for key, _ in self._RACI_ROLE_COLUMNS)
        headings = {'activity': self._gov_t('raci.col.activity', default='Activity')}
        for key, label in self._RACI_ROLE_COLUMNS:
            headings[key] = self._raci_role_label(key, label)
        # PART 3: widen RACI columns so role names render fully ("KM Lead", "Process Owner",
        # "Knowledge Owner", "Repo Admin", "Gov Committee", etc.). Horizontal scrollbar
        # added below in case the viewport is too narrow.
        widths = {'activity': 320}
        min_widths = {'activity': 240}
        for key, _ in self._RACI_ROLE_COLUMNS:
            widths[key] = 140
            min_widths[key] = 120

        self._raci_tv = ttk.Treeview(table_wrap, columns=cols, show='headings', selectmode='browse')
        for col_name in cols:
            self._raci_tv.heading(col_name, text=headings[col_name])
            self._raci_tv.column(
                col_name,
                width=widths[col_name],
                minwidth=min_widths[col_name],
                anchor='w' if col_name == 'activity' else 'center',
                stretch=(col_name == 'activity'),
            )
        self._raci_tv.grid(row=0, column=0, sticky='nsew')
        raci_scroll = ttk.Scrollbar(table_wrap, orient='vertical', command=self._raci_tv.yview)
        raci_scroll.grid(row=0, column=1, sticky='ns')
        self._raci_tv.configure(yscrollcommand=raci_scroll.set)
        # PART 3: horizontal scrollbar when columns exceed viewport.
        raci_hscroll = ttk.Scrollbar(table_wrap, orient='horizontal', command=self._raci_tv.xview)
        raci_hscroll.grid(row=1, column=0, sticky='ew')
        self._raci_tv.configure(xscrollcommand=raci_hscroll.set)

        self._raci_rows_by_iid = {}
        self._raci_can_write = can_write
        if can_write:
            self._raci_tv.bind('<Double-1>', self._on_raci_cell_double_click)
            self._raci_tv.bind('<<TreeviewSelect>>', lambda _e: self._update_raci_action_states())

        # PART 3: tooltips on header hover showing full role names (helpful when columns
        # are narrow). The headings already render full text, but tooltips also work.
        self._raci_install_header_tooltips(headings)
        self._update_raci_action_states()

    def _refresh_raci_matrix_tab(self):
        tv = getattr(self, '_raci_tv', None)
        if not widget_exists(tv):
            return
        tv.delete(*tv.get_children())
        self._raci_rows_by_iid = {}
        try:
            rows = list_raci_matrix()
        except Exception as exc:
            LOGGER.error('Failed to load RACI matrix: %s', exc)
            return
        for row in rows:
            iid = f"raci_{row['id']}"
            values = [row.get('activity') or '']
            for key, _ in self._RACI_ROLE_COLUMNS:
                values.append(row.get(key) or '')
            tv.insert('', 'end', iid=iid, values=values)
            self._raci_rows_by_iid[iid] = row
        if hasattr(self, '_update_raci_action_states'):
            self._update_raci_action_states()

    def _raci_install_header_tooltips(self, headings):
        """Install simple tooltips that show the full heading text when hovering on the
        treeview heading area. Useful when the column is narrow on small screens."""
        tv = getattr(self, '_raci_tv', None)
        if not widget_exists(tv):
            return
        cols = ('activity',) + tuple(key for key, _ in self._RACI_ROLE_COLUMNS)
        tooltip = {'win': None, 'col': None}

        def _hide():
            if tooltip['win'] is not None:
                try:
                    tooltip['win'].destroy()
                except Exception:
                    pass
            tooltip['win'] = None
            tooltip['col'] = None

        def _show_for(col_index, x_root, y_root):
            if col_index < 0 or col_index >= len(cols):
                return
            col_key = cols[col_index]
            text = headings.get(col_key) or col_key
            try:
                win = tk.Toplevel(tv)
                win.wm_overrideredirect(True)
                win.geometry(f'+{x_root + 16}+{y_root + 12}')
                tk.Label(
                    win, text=text, bg='#333', fg='white',
                    padx=6, pady=2, font=('Segoe UI', 9),
                ).pack()
                tooltip['win'] = win
                tooltip['col'] = col_index
            except Exception:
                pass

        def _on_motion(event):
            region = tv.identify('region', event.x, event.y)
            if region != 'heading':
                _hide()
                return
            col_id = tv.identify_column(event.x)
            try:
                idx = int(col_id.replace('#', '')) - 1
            except (ValueError, AttributeError):
                _hide()
                return
            if tooltip['col'] != idx:
                _hide()
                _show_for(idx, event.x_root, event.y_root)

        tv.bind('<Motion>', _on_motion, add='+')
        tv.bind('<Leave>', lambda _e: _hide(), add='+')

    def _raci_selected_row(self):
        if not hasattr(self, '_raci_tv'):
            return None
        tv = self._raci_tv
        if not widget_exists(tv):
            return None
        sel = tv.selection()
        if not sel:
            return None
        return self._raci_rows_by_iid.get(sel[0])

    def _update_raci_action_states(self):
        if not getattr(self, '_raci_can_write', False):
            return
        row = self._raci_selected_row()
        has_sel = row is not None
        if hasattr(self, '_raci_edit_btn'):
            self._raci_edit_btn.configure(state='normal' if has_sel else 'disabled')
        if hasattr(self, '_raci_remove_btn'):
            self._raci_remove_btn.configure(state='normal' if has_sel else 'disabled')

    def _open_raci_edit_activity_dialog(self):
        if not getattr(self, '_raci_can_write', False):
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t('raci.error.only_admin', default='Only Admins can add RACI activities.'),
            )
            return
        row = self._raci_selected_row()
        if not row:
            return

        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('raci.dialog.edit_activity_title', default='Edit Activity'))
        dlg.geometry('600x500')
        dlg.grab_set()
        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(0, weight=1)

        activity_frame = ttk.Frame(outer)
        activity_frame.grid(row=0, column=0, sticky='ew', pady=(0, 8))
        activity_frame.columnconfigure(1, weight=1)
        ttk.Label(activity_frame, text=self._gov_t('raci.col.activity', default='Activity') + ' *').grid(
            row=0, column=0, sticky='w', pady=4, padx=(0, 12),
        )
        activity_var = tk.StringVar(value=row.get('activity') or '')
        ttk.Entry(activity_frame, textvariable=activity_var).grid(row=0, column=1, sticky='ew', pady=4)

        ttk.Label(
            outer,
            text=self._gov_t('raci.dialog.roles_section', default='Role assignments'),
            style='Muted.TLabel',
        ).grid(row=1, column=0, sticky='w', pady=(4, 4))

        roles_grid = ttk.Frame(outer)
        roles_grid.grid(row=2, column=0, sticky='ew')
        roles_grid.columnconfigure(1, weight=1, uniform='raci')
        roles_grid.columnconfigure(3, weight=1, uniform='raci')

        role_vars = {}
        for i, (key, label) in enumerate(self._RACI_ROLE_COLUMNS):
            r = i // 2
            col_pair = (i % 2) * 2
            ttk.Label(roles_grid, text=self._raci_role_label(key, label)).grid(
                row=r, column=col_pair, sticky='w', pady=4, padx=(0 if col_pair == 0 else 16, 8),
            )
            var = tk.StringVar(value=row.get(key) or '')
            ttk.Combobox(
                roles_grid, textvariable=var, state='readonly',
                values=list(self._RACI_VALUE_CHOICES),
            ).grid(row=r, column=col_pair + 1, sticky='ew', pady=4)
            role_vars[key] = var

        btn_frame = ttk.Frame(outer)
        btn_frame.grid(row=3, column=0, sticky='ew', pady=(16, 0))

        def _save():
            name = activity_var.get().strip()
            if not name:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self._gov_t('raci.validation.activity_required', default='Activity name is required.'),
                    parent=dlg,
                )
                return
            data = {'activity': name}
            for key, var in role_vars.items():
                data[key] = var.get()
            try:
                update_raci_entry(row['id'], data)
            except Exception as exc:
                messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc), parent=dlg)
                return
            dlg.destroy()
            self._refresh_raci_matrix_tab()

        ttk.Button(btn_frame, text=self.tr('common.action.save', default='Save'), command=_save).pack(side='right', padx=(8, 0))
        ttk.Button(btn_frame, text=self.tr('common.action.cancel', default='Cancel'), command=dlg.destroy).pack(side='right', padx=(0, 4))

    def _raci_remove_selected(self):
        if not getattr(self, '_raci_can_write', False):
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t('raci.error.only_admin', default='Only Admins can add RACI activities.'),
            )
            return
        row = self._raci_selected_row()
        if not row:
            return
        if not messagebox.askyesno(
            self._gov_t('raci.dialog.remove_title', default='Remove Activity'),
            self._gov_t(
                'raci.dialog.remove_confirm',
                default='Remove activity "{name}"? This cannot be undone.',
                name=row.get('activity') or '',
            ),
        ):
            return
        try:
            from database import delete_raci_entry
            delete_raci_entry(row['id'])
        except ImportError:
            # Fallback: clear all role assignments and rename the activity to mark removal,
            # which keeps the audit trail without requiring a new DB function.
            try:
                cleared = {key: '' for key, _ in self._RACI_ROLE_COLUMNS}
                cleared['activity'] = f"[Removed] {row.get('activity') or ''}".strip()
                update_raci_entry(row['id'], cleared)
            except Exception as exc:
                messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc))
                return
        except Exception as exc:
            messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc))
            return
        self._refresh_raci_matrix_tab()

    def _on_raci_cell_double_click(self, event):
        if not getattr(self, '_raci_can_write', False):
            return
        tv = self._raci_tv
        region = tv.identify('region', event.x, event.y)
        if region != 'cell':
            return
        row_id = tv.identify_row(event.y)
        col_id = tv.identify_column(event.x)
        if not row_id or not col_id:
            return
        try:
            col_index = int(col_id.replace('#', '')) - 1
        except ValueError:
            return
        cols = ('activity',) + tuple(key for key, _ in self._RACI_ROLE_COLUMNS)
        if col_index < 0 or col_index >= len(cols):
            return
        col_key = cols[col_index]
        row = self._raci_rows_by_iid.get(row_id)
        if not row:
            return
        if col_key == 'activity':
            self._edit_raci_activity_label(row)
        else:
            self._open_raci_cell_popup(row, col_key, tv.bbox(row_id, col_id))

    def _open_raci_cell_popup(self, row, col_key, bbox):
        if not bbox:
            return
        x, y, w, _h = bbox
        tv = self._raci_tv
        popup = tk.Toplevel(tv)
        popup.wm_overrideredirect(True)
        popup.transient(tv.winfo_toplevel())
        abs_x = tv.winfo_rootx() + x
        abs_y = tv.winfo_rooty() + y
        popup.geometry(f'+{abs_x}+{abs_y}')

        var = tk.StringVar(value=row.get(col_key) or '')
        combo = ttk.Combobox(
            popup, textvariable=var, state='readonly',
            values=list(self._RACI_VALUE_CHOICES), width=max(6, w // 10),
        )
        combo.pack()
        combo.focus_set()

        def _commit(_event=None):
            if not popup.winfo_exists():
                return
            new_val = var.get()
            try:
                update_raci_entry(row['id'], {col_key: new_val})
            except Exception as exc:
                messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc), parent=tv.winfo_toplevel())
            finally:
                popup.destroy()
                self._refresh_raci_matrix_tab()

        def _cancel(_event=None):
            popup.destroy()

        combo.bind('<<ComboboxSelected>>', _commit)
        combo.bind('<Return>', _commit)
        combo.bind('<Escape>', _cancel)

    def _edit_raci_activity_label(self, row):
        new_name = simpledialog.askstring(
            self._gov_t('raci.dialog.edit_activity_title', default='Edit Activity'),
            self._gov_t('raci.dialog.activity_name_prompt', default='Activity name:'),
            initialvalue=row.get('activity') or '',
            parent=self,
        )
        if new_name is None:
            return
        new_name = new_name.strip()
        if not new_name:
            return
        try:
            update_raci_entry(row['id'], {'activity': new_name})
        except Exception as exc:
            messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc), parent=self)
            return
        self._refresh_raci_matrix_tab()

    def _open_raci_add_activity_dialog(self):
        if self._current_user_role() != 'Admin':
            messagebox.showwarning(
                self._gov_t('dialog.access_denied', default='Access Denied'),
                self._gov_t('raci.error.only_admin', default='Only Admins can add RACI activities.'),
            )
            return
        dlg = tk.Toplevel(self)
        dlg.title(self._gov_t('raci.dialog.add_activity_title', default='Add RACI Activity'))
        dlg.geometry('600x500')
        dlg.grab_set()

        outer = ttk.Frame(dlg, padding=(16, 12))
        outer.pack(fill='both', expand=True)
        outer.columnconfigure(0, weight=1)

        # Activity field at top spans full width
        activity_frame = ttk.Frame(outer)
        activity_frame.grid(row=0, column=0, sticky='ew', pady=(0, 8))
        activity_frame.columnconfigure(1, weight=1)
        ttk.Label(activity_frame, text=self._gov_t('raci.col.activity', default='Activity') + ' *').grid(row=0, column=0, sticky='w', pady=4, padx=(0, 12))
        activity_var = tk.StringVar()
        ttk.Entry(activity_frame, textvariable=activity_var).grid(row=0, column=1, sticky='ew', pady=4)

        # Roles section header
        ttk.Label(
            outer,
            text=self._gov_t('raci.dialog.roles_section', default='Role assignments'),
            style='Muted.TLabel',
        ).grid(row=1, column=0, sticky='w', pady=(4, 4))

        # 2-column grid for role fields
        roles_grid = ttk.Frame(outer)
        roles_grid.grid(row=2, column=0, sticky='ew')
        roles_grid.columnconfigure(1, weight=1, uniform='raci')
        roles_grid.columnconfigure(3, weight=1, uniform='raci')

        role_vars = {}
        for i, (key, label) in enumerate(self._RACI_ROLE_COLUMNS):
            row = i // 2
            col_pair = (i % 2) * 2
            ttk.Label(roles_grid, text=self._raci_role_label(key, label)).grid(
                row=row, column=col_pair, sticky='w', pady=4, padx=(0 if col_pair == 0 else 16, 8),
            )
            var = tk.StringVar(value='')
            ttk.Combobox(
                roles_grid, textvariable=var, state='readonly',
                values=list(self._RACI_VALUE_CHOICES),
            ).grid(row=row, column=col_pair + 1, sticky='ew', pady=4)
            role_vars[key] = var

        btn_frame = ttk.Frame(outer)
        btn_frame.grid(row=3, column=0, sticky='ew', pady=(16, 0))

        def _save_raci():
            name = activity_var.get().strip()
            if not name:
                messagebox.showwarning(
                    self.tr('common.dialog.validation_title', default='Validation'),
                    self._gov_t('raci.validation.activity_required', default='Activity name is required.'),
                    parent=dlg,
                )
                return
            data = {'activity': name, 'is_custom': 1}
            for key, var in role_vars.items():
                data[key] = var.get()
            try:
                insert_raci_entry(data)
            except Exception as exc:
                messagebox.showerror(self._gov_t('dialog.error_title', default='Error'), str(exc), parent=dlg)
                return
            dlg.destroy()
            self._refresh_raci_matrix_tab()

        ttk.Button(btn_frame, text=self.tr('common.action.save', default='Save'), command=_save_raci).pack(side='right', padx=(8, 0))
        ttk.Button(btn_frame, text=self.tr('common.action.cancel', default='Cancel'), command=dlg.destroy).pack(side='right', padx=(0, 4))
