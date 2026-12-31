from data.clock import utc_now
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import ttk, filedialog, messagebox

from database import ROLES, AssetVersionConflict
from data.process_impact import asset_has_open_impact
from data.repositories.task_repo import get_access_groups, get_all_employees
from database import (
    insert_disposal_record,
    update_knowledge_asset_retention,
    insert_access_log_entry,
    upsert_sensitive_data_check,
    get_sensitive_data_check,
)
from services.asset_service import (
    clone_adr_asset_version,
    delete_knowledge_asset,
    get_knowledge_asset,
    get_knowledge_assets_by_ids,
    get_knowledge_assets_catalog,
    get_ka_feedback_summary,
    insert_ka_feedback,
    insert_knowledge_asset,
    mark_knowledge_asset_reviewed,
    update_adr_content,
    update_aar_content,
    update_checklist_content,
    update_faq_content,
    update_ka_content,
    update_knowledge_asset,
    update_knowledge_asset_status,
    update_sop_content,
)
from services.process_service import get_process_catalog, get_process_name, get_process_by_id
from services.search_service import search_processes
from governance import (
    can_actor_mark_reviewed,
    can_create_new_asset_version,
    can_edit_asset,
    can_publish_asset,
    can_request_changes_entity,
    can_retire_entity,
    can_delete_entity,
    can_submit_asset_for_review,
    can_view_asset,
    can_view_process,
    get_current_user,
)
from policy.rbac import CLASSIFICATIONS
from rendering.widgets import Tooltip
from ui_components.scrollable_frame import ScrollableFrame
from ui_components.design_system import style_chip_button
from ui_shared.forms.choices import choice_combo, governance_labels
from ui_infra.interaction_messages import policy_reason_text
from ui_shared.shared_ui import (
    build_action_bar as build_shared_action_bar,
    update_badge_and_guidance,
    compute_missing_prereqs,
    render_prereq_summary,
    set_indicator as set_prereq_indicator,
)

PADX, PADY = 12, 8

ASSET_TYPE_DISPLAY = {
    'ADR': 'Decision Record',
    'KA': 'Knowledge Article',
    'SOP': 'Standard Procedure',
    'FAQ': 'FAQ',
    'CHECKLIST': 'Checklist',
    'AAR': 'Lessons Learned',
}
ASSET_TYPE_CODE = {label: code for code, label in ASSET_TYPE_DISPLAY.items()}

# Lifecycle stage definitions for the visual indicator (PART 3).
KA_LIFECYCLE_STAGES = (
    ('Draft', 'knowledge_assets.v2.lifecycle.draft', '#3b82f6'),
    ('Under Review', 'knowledge_assets.v2.lifecycle.under_review', '#f59e0b'),
    ('Published', 'knowledge_assets.v2.lifecycle.published', '#10b981'),
    ('Superseded', 'status.superseded', '#64748b'),
    ('Retired', 'knowledge_assets.v2.lifecycle.retired', '#6b7280'),
)

# Asset type icon glyphs (PART 1, 2, 12).
ASSET_TYPE_ICON = {
    'ADR': '🎯',
    'KA': '📖',
    'SOP': '📋',
    'FAQ': '❓',
    'CHECKLIST': '✅',
    'AAR': '💡',
}

# Status badge colors (PART 1) — keep colors close to lifecycle.
KA_STATUS_COLORS = {
    'Draft': ('#3b82f6', '#ffffff'),
    'Under Review': ('#f59e0b', '#1f2937'),
    'Published': ('#10b981', '#ffffff'),
    'Retired': ('#6b7280', '#ffffff'),
    'Superseded': ('#9ca3af', '#1f2937'),
}

# Help-popup field key tables for type-specific content (PART 7).
KA_FIELD_HELP = {
    'SOP': {
        'purpose': 'knowledge_assets.v2.help.sop.purpose',
        'scope': 'knowledge_assets.v2.help.sop.scope',
        'responsibilities': 'knowledge_assets.v2.help.sop.responsibilities',
        'procedure_steps': 'knowledge_assets.v2.help.sop.procedure_steps',
        'references': 'knowledge_assets.v2.help.sop.references',
    },
    'ADR': {
        'context': 'knowledge_assets.v2.help.adr.context',
        'decision': 'knowledge_assets.v2.help.adr.decision',
        'rationale': 'knowledge_assets.v2.help.adr.rationale',
        'options_considered': 'knowledge_assets.v2.help.adr.options',
        'consequences': 'knowledge_assets.v2.help.adr.consequences',
    },
    'KA': {
        'problem': 'knowledge_assets.v2.help.ka.problem',
        'symptoms': 'knowledge_assets.v2.help.ka.symptoms',
        'environment': 'knowledge_assets.v2.help.ka.environment',
        'root_cause': 'knowledge_assets.v2.help.ka.root_cause',
        'resolution_steps': 'knowledge_assets.v2.help.ka.resolution',
        'verification': 'knowledge_assets.v2.help.ka.verification',
    },
    'FAQ': {
        'question': 'knowledge_assets.v2.help.faq.question',
        'answer': 'knowledge_assets.v2.help.faq.answer',
    },
    'CHECKLIST': {
        'checklist_items': 'knowledge_assets.v2.help.checklist.items',
    },
    'AAR': {
        'event_description': 'knowledge_assets.v2.help.aar.event',
        'what_was_planned': 'knowledge_assets.v2.help.aar.planned',
        'what_happened': 'knowledge_assets.v2.help.aar.happened',
        'lessons_learned': 'knowledge_assets.v2.help.aar.lessons',
        'recommendations': 'knowledge_assets.v2.help.aar.recommendations',
    },
}


def _normalize_status(value):
    raw = (value or 'Draft').strip()
    return raw or 'Draft'


def _humanize_relative_time(timestamp, tr):
    """Return a short relative time like '3d ago' or absolute date."""
    if not timestamp:
        return ''
    raw = str(timestamp)[:19].replace('T', ' ')
    try:
        ts = datetime.strptime(raw, '%Y-%m-%d %H:%M:%S')
    except (ValueError, TypeError):
        try:
            ts = datetime.strptime(raw[:10], '%Y-%m-%d')
        except (ValueError, TypeError):
            return str(timestamp)
    delta = utc_now() - ts
    if delta < timedelta(minutes=1):
        return tr('home.recent.just_now')
    if delta < timedelta(hours=1):
        n = int(delta.total_seconds() // 60)
        return tr('home.recent.minute_ago') if n == 1 else tr('home.recent.minutes_ago', count=n)
    if delta < timedelta(days=1):
        n = int(delta.total_seconds() // 3600)
        return tr('home.recent.hour_ago') if n == 1 else tr('home.recent.hours_ago', count=n)
    if delta < timedelta(days=30):
        return tr('home.recent.day_ago') if delta.days == 1 else tr('home.recent.days_ago', count=delta.days)
    return ts.strftime('%Y-%m-%d')


def _selected_label(combo, identifier, empty=''):
    if not identifier:
        return empty
    # Keep unknown historical identifiers intact until resolved by an editor.
    return next((str(v) for v in combo['values'] if str(v).startswith(f'{identifier}: ')), str(identifier))


def _asset_type_to_code(value):
    if not value or value == 'All':
        return value
    upper = value.upper()
    if upper in ASSET_TYPE_DISPLAY:
        return upper
    return ASSET_TYPE_CODE.get(value, value)


def _asset_type_to_display(code):
    if not code or code == 'All':
        return code
    return ASSET_TYPE_DISPLAY.get(code.upper(), code)


class KnowledgeAssetsSectionMixin:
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
            actor, role = get_current_user(self)
            process_rows = [p for p in get_process_catalog() if can_view_process(p, actor, role)[0]]
            choices = [f"{p['id']}: {p['name']}" for p in process_rows]
            self.ka_process_filter_cb['values'] = [self.tr('model.ka.filter.all', default='All'), *choices]
            self.ka_process_cb['values'] = ['', *choices]
            self._ka_selectors_dirty['processes'] = False
            if self.ka_process_filter_var.get() not in ['All', *choices]:
                self.ka_process_filter_var.set('All')

        if force or self._ka_selectors_dirty['employees']:
            actor_values = [f"{eid}: {nm}" for eid, nm, *_ in get_all_employees()]
            self.ka_owner_cb['values'] = actor_values
            self.ka_validator_cb['values'] = actor_values
            self._ka_selectors_dirty['employees'] = False

        if force or self._ka_selectors_dirty['access_groups']:
            groups = get_access_groups()
            self.ka_access_group_cb['values'] = [self.tr('governance.option.none', default='None')] + [f'{gid}: {name}' for gid, name in groups]
            self._ka_selectors_dirty['access_groups'] = False


    def _build_knowledge_assets_tab(self, frm):
        # The cache flags describe the current widgets. New widgets have no options,
        # even when the previous set was fully populated before a language or role switch.
        self._mark_ka_selectors_dirty(all_items=True)
        self.current_asset_id = None
        self.ka_search_var = tk.StringVar()
        self.ka_status_var = tk.StringVar(value='All')
        self.ka_class_var = tk.StringVar(value='All')
        self.ka_type_filter_var = tk.StringVar(value='All')
        self.ka_asset_type_var = tk.StringVar(value='Decision Record')
        self.ka_process_filter_var = tk.StringVar(value='All')
        self.ka_preset_var = tk.StringVar(value='all')
        self.ka_badge_var = tk.StringVar(value=self.tr('model.ka.badge.initial', default='DRAFT — editable'))
        self.ka_guidance_var = tk.StringVar(value=self.tr('model.ka.guidance.initial', default='Click New Decision Record to start a draft session.'))
        self.ka_publish_ready_var = tk.StringVar(value='')
        self.ka_feedback_var = tk.StringVar(value=self.tr('model.ka.feedback.initial', default='Knowledge Article feedback: —'))
        self.ka_next_step_var = tk.StringVar(value='')
        self.ka_linked_process_var = tk.StringVar(value=self.tr('knowledge_assets.v2.linked_process.none', default='No linked process.'))
        self.ka_linked_process_id = None
        self._ka_field_help_buttons = {}
        self._ka_lifecycle_stage_labels = []
        self._ka_chip_buttons = []
        self._ka_preset_buttons = {}
        self._ka_type_counts = {code: 0 for code in ASSET_TYPE_DISPLAY}
        self._ka_type_counts['ALL'] = 0

        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)
        split = ttk.Panedwindow(frm, orient=tk.HORIZONTAL)
        split.grid(row=0, column=0, sticky='nsew')

        # ── LEFT: list with filter presets, type chips, search, treeview ──
        left = ttk.Frame(split, style='Card.TFrame', width=520)
        left.grid_rowconfigure(8, weight=1)
        left.grid_columnconfigure(0, weight=1)
        split.add(left, weight=0)

        # PART 9: filter presets (scope chips) — horizontally scrollable so the
        # last chip never gets clipped on a narrow panel. The "?" types-help
        # icon lives at the right end of the same row, replacing the redundant
        # "Knowledge Assets" header (the page title already says that).
        preset_row = ttk.Frame(left)
        preset_row.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 0))
        preset_row.grid_columnconfigure(0, weight=1)
        self._ka_preset_scroller = self._build_horizontal_chip_scroller(preset_row, height=30)
        self._ka_preset_scroller['outer'].grid(row=0, column=0, sticky='ew')
        preset_inner = self._ka_preset_scroller['inner']
        for code, key, default in [
            ('all', 'knowledge_assets.v2.preset.all', 'All assets'),
            ('my_drafts', 'knowledge_assets.v2.preset.my_drafts', 'My drafts'),
            ('published', 'knowledge_assets.v2.preset.published', 'Published only'),
            ('needs_review', 'knowledge_assets.v2.preset.needs_review', 'Needs my review'),
            ('overdue', 'knowledge_assets.v2.preset.overdue', 'Overdue review'),
        ]:
            btn = tk.Button(
                preset_inner,
                text=self.tr(key, default=default),
                relief='flat',
                padx=8,
                pady=3,
                font=('Segoe UI', 9),
                bd=0,
                cursor='hand2',
                command=lambda c=code: self._set_ka_filter_preset(c),
            )
            btn.pack(side=tk.LEFT, padx=(0, 4))
            self._ka_preset_buttons[code] = btn
        # Apply theme-aware idle/active colors so the chip row is readable
        # in both light and dark mode from first paint.
        self._refresh_ka_preset_chips()
        # PART 2: help icon — opens "Asset Types Explained" popup.
        self.ka_btn_types_help = ttk.Button(
            preset_row,
            text=self.tr('knowledge_assets.v2.icon.help', default='?'),
            width=2,
            style='Secondary.TButton',
            command=self._show_asset_types_help,
        )
        self.ka_btn_types_help.grid(row=0, column=1, sticky='e', padx=(6, 0))
        Tooltip(self.ka_btn_types_help, self.tr('knowledge_assets.v2.title_help_tooltip', default='Click to learn about each asset type.'))

        # Search bar.
        f1 = ttk.Frame(left)
        f1.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(8, 0))
        f1.grid_columnconfigure(1, weight=1)
        ttk.Label(f1, text=self.tr('model.ka.filter.search', default='Search:')).grid(row=0, column=0, padx=(0, 8))
        ttk.Entry(f1, textvariable=self.ka_search_var).grid(row=0, column=1, sticky='ew')
        self.ka_search_var.trace_add('write', lambda *_: self.debounce('ka_search', 300, self.refresh_knowledge_assets_list))

        # PART 12: type chip filters with counts (clickable). All 7 chips
        # always render inside a horizontally scrollable strip so none are
        # truncated.
        chip_outer = ttk.Frame(left)
        chip_outer.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(6, 0))
        chip_outer.grid_columnconfigure(0, weight=1)
        self._ka_chip_scroller = self._build_horizontal_chip_scroller(chip_outer, height=30)
        self._ka_chip_scroller['outer'].grid(row=0, column=0, sticky='ew')
        self.ka_chip_bar = self._ka_chip_scroller['inner']
        self._build_type_chip_filters()

        # Advanced filters (Status / Class / Linked Process) are now hidden
        # behind a collapsible toggle. The toggle text shows a "Filters (N)"
        # badge counting how many secondary filters are active.
        self._ka_advanced_visible = False
        self.ka_advanced_toggle_var = tk.StringVar(value=self._compose_advanced_filter_label())
        adv_header = ttk.Frame(left)
        adv_header.grid(row=3, column=0, sticky='ew', padx=PADX, pady=(8, 0))
        adv_header.grid_columnconfigure(0, weight=1)
        self.ka_btn_advanced_toggle = tk.Button(
            adv_header,
            textvariable=self.ka_advanced_toggle_var,
            relief='flat',
            bd=0,
            cursor='hand2',
            anchor='w',
            font=('Segoe UI', 9, 'underline'),
            fg='#0d8f6f',
            activeforeground='#0a6e57',
            command=self._toggle_ka_advanced_filters,
        )
        self.ka_btn_advanced_toggle.grid(row=0, column=0, sticky='w')
        self.ka_advanced_panel = ttk.Frame(left)
        self.ka_advanced_panel.grid(row=4, column=0, sticky='ew', padx=PADX, pady=(4, 0))
        self.ka_advanced_panel.grid_remove()
        f2 = ttk.Frame(self.ka_advanced_panel)
        f2.grid(row=0, column=0, sticky='ew')
        ttk.Label(f2, text=self.tr('model.ka.filter.status', default='Status')).grid(row=0, column=0, sticky='w')
        choice_combo(f2, self.ka_status_var, governance_labels(['All', *self.process_statuses], self.tr),
                     width=14).grid(row=0, column=1, padx=(8, 12))
        ttk.Label(f2, text=self.tr('model.ka.filter.class', default='Class')).grid(row=0, column=2, sticky='w')
        choice_combo(f2, self.ka_class_var, governance_labels(['All', *CLASSIFICATIONS], self.tr),
                     width=14).grid(row=0, column=3, padx=(8, 0))
        f3 = ttk.Frame(self.ka_advanced_panel)
        f3.grid(row=1, column=0, sticky='ew', pady=(6, 0))
        ttk.Label(f3, text=self.tr('model.ka.filter.linked_process', default='Linked Process')).grid(row=0, column=0, sticky='w')
        self.ka_process_filter_cb = choice_combo(f3, self.ka_process_filter_var, governance_labels(['All'], self.tr), width=28)
        self.ka_process_filter_cb.grid(row=0, column=1, padx=(8, 0))
        self.ka_process_filter_cb.bind('<<ComboboxSelected>>', lambda _e: self.refresh_knowledge_assets_list())
        # Keep the type filter wired to the chip bar (no visible combo).
        self.ka_type_filter_var.trace_add('write', lambda *_: self.refresh_knowledge_assets_list())
        self.ka_status_var.trace_add('write', lambda *_: self._on_ka_advanced_filter_changed())
        self.ka_class_var.trace_add('write', lambda *_: self._on_ka_advanced_filter_changed())
        self.ka_process_filter_var.trace_add('write', lambda *_: self._on_ka_advanced_filter_changed())

        # PART 1: card-style treeview with proper columns.
        wrap = ttk.Frame(left, style='Card.TFrame')
        wrap.grid(row=8, column=0, sticky='nsew', padx=PADX, pady=(8, PADY))
        wrap.grid_rowconfigure(0, weight=1)
        wrap.grid_columnconfigure(0, weight=1)
        cols = ('icon', 'title', 'status', 'version', 'updated')
        self.ka_tv = ttk.Treeview(wrap, columns=cols, show='headings', selectmode='browse', height=18)
        for col, text_key, default_text, width, anchor, stretch in [
            ('icon', 'knowledge_assets.v2.col.type', '', 32, 'center', False),
            ('title', 'knowledge_assets.v2.col.title', 'Title', 240, 'w', True),
            ('status', 'knowledge_assets.v2.col.status', 'Status', 110, 'center', False),
            ('version', 'knowledge_assets.v2.col.version', 'Version', 70, 'center', False),
            ('updated', 'knowledge_assets.v2.col.updated', 'Updated', 90, 'w', False),
        ]:
            self.ka_tv.heading(col, text=self.tr(text_key, default=default_text))
            self.ka_tv.column(col, width=width, minwidth=width, anchor=anchor, stretch=stretch)
        # Status row tags carry the locked styling only; the row background
        # itself is left to the active theme so dark mode renders correctly.
        # Locked rows still use a tinted background that adapts to the theme.
        try:
            from ui_components.design_system import is_dark_theme as _is_dark
            locked_bg = '#3a1f23' if _is_dark() else '#fef2f2'
            locked_fg = '#fca5a5' if _is_dark() else '#7f1d1d'
        except Exception:
            locked_bg, locked_fg = '#fef2f2', '#7f1d1d'
        for status, _colors in KA_STATUS_COLORS.items():
            tag = f"status_{status.lower().replace(' ', '_')}"
            self.ka_tv.tag_configure(tag)
            self.ka_tv.tag_configure(tag + '_locked', background=locked_bg, foreground=locked_fg)
        self.ka_tv.tag_configure('row_locked', foreground=locked_fg)
        self.ka_tv.grid(row=0, column=0, sticky='nsew')
        ka_sb = ttk.Scrollbar(wrap, orient='vertical', command=self.ka_tv.yview)
        ka_sb.grid(row=0, column=1, sticky='ns')
        self.ka_tv.configure(yscrollcommand=ka_sb.set)
        self.ka_tv.bind('<<TreeviewSelect>>', self.on_asset_selected)
        self.ka_tv.bind('<Button-1>', lambda _e: setattr(self, '_ka_select_user_intent', True), add='+')

        # ── RIGHT: detail panel (lifecycle + next-step + tabs + actions) ──
        right = ttk.Frame(split)
        right.grid_rowconfigure(2, weight=1)
        right.grid_rowconfigure(3, weight=0)
        right.grid_columnconfigure(0, weight=1)
        split.add(right, weight=1)

        # Keep the editor usable at normal laptop widths, even with long
        # translated filter labels. Leave room for the user to move the sash.
        def limit_list(event):
            if event.width >= 400:
                limit = max(200, event.width - 430)
                if split.sashpos(0) > limit:
                    split.sashpos(0, limit)
        split.bind('<Configure>', limit_list, add='+')

        # PART 10: restricted-asset overlay (hidden by default).
        self.ka_restricted_overlay = ttk.Frame(right, style='Card.TFrame', padding=24)
        self.ka_restricted_overlay_title_var = tk.StringVar(value=self.tr('knowledge_assets.v2.restricted.title', default='Access Required'))
        self.ka_restricted_overlay_body_var = tk.StringVar(value='')
        tk.Label(self.ka_restricted_overlay, text='🔒', font=('Segoe UI', 48), fg='#9ca3af').pack(pady=(20, 8))
        ttk.Label(self.ka_restricted_overlay, textvariable=self.ka_restricted_overlay_title_var, font=('Segoe UI', 16, 'bold'), anchor='center').pack(pady=(0, 8))
        ttk.Label(self.ka_restricted_overlay, textvariable=self.ka_restricted_overlay_body_var, wraplength=480, justify='center', anchor='center').pack(pady=(0, 16))
        self.btn_ka_restricted_request = ttk.Button(
            self.ka_restricted_overlay,
            text=self.tr('knowledge_assets.v2.restricted.request_button', default='Request Access'),
            style='Action.TButton',
            command=lambda: self._open_request_access_dialog(get_knowledge_asset(self.current_asset_id) if self.current_asset_id else {}),
        )
        self.btn_ka_restricted_request.pack(pady=(0, 12))

        # PART 3: Lifecycle indicator + PART 4: next-step banner above the form.
        lifecycle_wrap = ttk.Frame(right)
        lifecycle_wrap.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 4))
        lifecycle_wrap.grid_columnconfigure(0, weight=1)
        self._build_ka_lifecycle_indicator(lifecycle_wrap).grid(row=0, column=0, sticky='ew')
        self.ka_next_step_lbl = tk.Label(
            lifecycle_wrap,
            textvariable=self.ka_next_step_var,
            anchor='w',
            justify='left',
            wraplength=820,
            padx=10,
            pady=8,
            font=('Segoe UI', 9),
            bg='#eff6ff',
            fg='#1e3a8a',
        )
        self.ka_next_step_lbl.grid(row=1, column=0, sticky='ew', pady=(6, 0))

        # PART 11: linked-process indicator (subtle caption, clickable when linked).
        self.ka_linked_process_wrap = ttk.Frame(right)
        self.ka_linked_process_wrap.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, 2))
        self.ka_linked_process_lbl = tk.Label(
            self.ka_linked_process_wrap,
            textvariable=self.ka_linked_process_var,
            anchor='w',
            justify='left',
            font=('Segoe UI', 8),
            fg='#9ca3af',
            cursor='arrow',
            padx=0,
            pady=0,
        )
        self.ka_linked_process_lbl.pack(side=tk.LEFT, anchor='w')
        self.ka_linked_process_lbl.bind('<Button-1>', lambda _e: self._open_linked_process_from_asset())
        self.ka_linked_process_help = ttk.Button(
            self.ka_linked_process_wrap,
            text=self.tr('knowledge_assets.v2.icon.help', default='?'),
            width=2,
            style='Secondary.TButton',
            command=lambda: self._show_help_popup(
                self.tr('knowledge_assets.v2.help.linked_process.title', default='Linked Process'),
                self.tr('knowledge_assets.v2.help.linked_process.body', default=''),
            ),
        )
        self.ka_linked_process_help.pack(side=tk.LEFT, padx=(4, 0))
        # Hidden by default — surfaced by refresh helpers when an asset is linked.
        self.ka_linked_process_wrap.grid_remove()

        # PART 5: Notebook with Content / Metadata / Governance / History / Feedback tabs.
        self.ka_notebook = ttk.Notebook(right)
        self.ka_notebook.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=(2, 6))

        # Initialize all StringVars used across tabs.
        self.ka_title_var = tk.StringVar()
        self.ka_tags_var = tk.StringVar()
        self.ka_acronyms_var = tk.StringVar()
        self.ka_synonyms_var = tk.StringVar()
        self.ka_ar_var = tk.StringVar()
        self.ka_fr_var = tk.StringVar()
        self.ka_process_var = tk.StringVar(value='')
        self.ka_owner_var = tk.StringVar()
        self.ka_validator_var = tk.StringVar()
        self.ka_effective_var = tk.StringVar()
        self.ka_review_freq_var = tk.StringVar()
        self.ka_next_review_var = tk.StringVar()
        self.ka_classification_var = tk.StringVar(value='Internal')
        self.ka_access_group_var = tk.StringVar(value='None')
        self.ka_retention_category_var = tk.StringVar()
        self.ka_retention_period_var = tk.StringVar()
        self._ka_retention_codes = ['', 'operational', 'decision_record', 'audit_evidence', 'access_log', 'personal_data', 'superseded_version']
        self.ka_retention_display_var = tk.StringVar()
        self.ka_retention_display_var.trace_add('write', lambda *_: self.ka_retention_category_var.set(
            self._ka_retention_code_from_display(self.ka_retention_display_var.get())
        ))
        self.ka_bookmark_var = tk.StringVar(value=self.tr('model.ka.btn.bookmark', default='☆ Bookmark'))

        # Tab "Content" — type-specific fields (PART 5).
        self.ka_tab_content = ScrollableFrame(self.ka_notebook)
        self.ka_notebook.add(self.ka_tab_content, text=self.tr('knowledge_assets.v2.tab.content', default='Content'))
        content_inner = self.ka_tab_content.content
        content_inner.grid_columnconfigure(0, weight=1)

        type_picker = ttk.Frame(content_inner)
        type_picker.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 4))
        ttk.Label(type_picker, text=self.tr('model.ka.field.asset_type', default='Asset Type')).grid(row=0, column=0, sticky='w', padx=(0, 8))
        self.ka_type_create_cb = choice_combo(type_picker, self.ka_asset_type_var, {
            name: self.tr('model.ka.type.' + code, default=name) for code, name in ASSET_TYPE_DISPLAY.items()
        }, width=22)
        self.ka_type_create_cb.grid(row=0, column=1, sticky='w')
        self.ka_type_create_cb.bind('<<ComboboxSelected>>', lambda _e: self._render_asset_content_editor())
        self.ka_btn_bookmark = ttk.Button(type_picker, textvariable=self.ka_bookmark_var, style='Secondary.TButton', command=self._toggle_asset_bookmark)
        self.ka_btn_bookmark.grid(row=0, column=2, sticky='e', padx=(12, 0))
        type_picker.grid_columnconfigure(2, weight=1)

        title_row2 = ttk.Frame(content_inner)
        title_row2.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(2, 6))
        title_row2.grid_columnconfigure(1, weight=1)
        ttk.Label(title_row2, text=self.tr('model.ka.field.title', default='Title')).grid(row=0, column=0, sticky='e', padx=(0, 8))
        ttk.Entry(title_row2, textvariable=self.ka_title_var).grid(row=0, column=1, sticky='ew')

        self.ka_content_frame = ttk.LabelFrame(content_inner, text=self.tr('model.ka.content.default', default='Asset Content'))
        self.ka_content_frame.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=6)
        self.ka_content_frame.columnconfigure(0, weight=1)
        self.ka_text_widgets = {}
        self._render_asset_content_editor()

        # Tab "Metadata".
        self.ka_tab_metadata = ScrollableFrame(self.ka_notebook)
        self.ka_notebook.add(self.ka_tab_metadata, text=self.tr('knowledge_assets.v2.tab.metadata', default='Metadata'))
        meta_inner = self.ka_tab_metadata.content
        meta_inner.grid_columnconfigure(1, weight=1)
        meta_pad = dict(padx=(10, 10), pady=6)
        meta_rows = [
            ('linked_process', self.tr('model.ka.field.linked_process', default='Linked Process'), None),
            ('tags', self.tr('model.ka.field.tags', default='Tags'), self.ka_tags_var),
            ('acronyms', self.tr('model.ka.field.acronyms', default='Acronyms'), self.ka_acronyms_var),
            ('synonyms', self.tr('model.ka.field.synonyms', default='Synonyms'), self.ka_synonyms_var),
            ('preferred_ar', self.tr('term.preferred_ar', default='Preferred AR'), self.ka_ar_var),
            ('preferred_fr', self.tr('term.preferred_fr', default='Preferred FR'), self.ka_fr_var),
        ]
        for r, (key, label, var) in enumerate(meta_rows):
            ttk.Label(meta_inner, text=label).grid(row=r, column=0, sticky='e', **meta_pad)
            if key == 'linked_process':
                self.ka_process_cb = ttk.Combobox(meta_inner, textvariable=self.ka_process_var, state='readonly')
                self.ka_process_cb.grid(row=r, column=1, sticky='ew', **meta_pad)
            else:
                ttk.Entry(meta_inner, textvariable=var).grid(row=r, column=1, sticky='ew', **meta_pad)

        # Tab "Governance".
        self.ka_tab_gov = ScrollableFrame(self.ka_notebook)
        self.ka_notebook.add(self.ka_tab_gov, text=self.tr('knowledge_assets.v2.tab.governance', default='Governance'))
        gov_inner = self.ka_tab_gov.content
        gov_inner.grid_columnconfigure(1, weight=1)

        # Status badge + guidance + consolidated prerequisites checklist (PART 6).
        badge_wrap = ttk.Frame(gov_inner)
        badge_wrap.grid(row=0, column=0, columnspan=3, sticky='ew', padx=10, pady=(10, 4))
        self.ka_badge_label = tk.Label(badge_wrap, textvariable=self.ka_badge_var, padx=8, pady=2, font=('Segoe UI', 9, 'bold'))
        self.ka_badge_label.pack(side=tk.LEFT)
        self.ka_feedback_banner_lbl = ttk.Label(badge_wrap, textvariable=self.ka_feedback_banner_var, style='warning.Inverse.TLabel')
        self.ka_feedback_banner_lbl.pack(side=tk.RIGHT)
        ttk.Label(gov_inner, textvariable=self.ka_guidance_var, style='Muted.TLabel').grid(row=1, column=0, columnspan=3, sticky='w', padx=10, pady=(0, 6))

        self.ka_prereq_card = ttk.LabelFrame(gov_inner, text=self.tr('knowledge_assets.v2.prereq.heading', default='To publish this asset, you need:'))
        self.ka_prereq_card.grid(row=2, column=0, columnspan=3, sticky='ew', padx=10, pady=(0, 8))
        self.ka_prereq_card.grid_columnconfigure(0, weight=1)
        self.ka_prereq_lines = {}
        for idx, code in enumerate(('owner', 'validator', 'effective_date')):
            lbl = tk.Label(
                self.ka_prereq_card,
                text='',
                anchor='w',
                justify='left',
                font=('Segoe UI', 9),
                cursor='hand2',
                bg='#f8fafc',
                padx=8,
                pady=4,
            )
            lbl.grid(row=idx, column=0, sticky='ew', padx=2, pady=1)
            lbl.bind('<Button-1>', lambda _e, c=code: self._jump_to_prereq_field(c))
            self.ka_prereq_lines[code] = lbl

        # Owner / Validator / Effective Date / Review / Classification / Access Group.
        gov_pad = dict(padx=(10, 10), pady=6)
        ttk.Label(gov_inner, text=self.tr('model.ka.field.owner', default='Owner')).grid(row=3, column=0, sticky='e', **gov_pad)
        self.ka_owner_cb = ttk.Combobox(gov_inner, textvariable=self.ka_owner_var, state='readonly')
        self.ka_owner_cb.grid(row=3, column=1, sticky='ew', **gov_pad)
        ttk.Label(gov_inner, text=self.tr('model.ka.field.validator', default='Validator')).grid(row=4, column=0, sticky='e', **gov_pad)
        self.ka_validator_cb = ttk.Combobox(gov_inner, textvariable=self.ka_validator_var, state='readonly')
        self.ka_validator_cb.grid(row=4, column=1, sticky='ew', **gov_pad)
        ttk.Label(gov_inner, text=self.tr('model.ka.field.effective_date', default='Effective Date')).grid(row=5, column=0, sticky='e', **gov_pad)
        ka_eff_wrap = ttk.Frame(gov_inner)
        ka_eff_wrap.grid(row=5, column=1, sticky='ew', **gov_pad)
        ka_eff_wrap.grid_columnconfigure(0, weight=1)
        ttk.Entry(ka_eff_wrap, textvariable=self.ka_effective_var).grid(row=0, column=0, sticky='ew')
        self.ka_btn_date_picker = ttk.Button(ka_eff_wrap, text='📅', width=3, style='Secondary.TButton', command=self.open_adr_effective_date_picker)
        self.ka_btn_date_picker.grid(row=0, column=1, padx=(6, 0))
        ttk.Label(gov_inner, text=self.tr('model.ka.field.review_frequency', default='Review Frequency (months)')).grid(row=6, column=0, sticky='e', **gov_pad)
        ttk.Entry(gov_inner, textvariable=self.ka_review_freq_var).grid(row=6, column=1, sticky='ew', **gov_pad)
        ttk.Label(gov_inner, text=self.tr('model.ka.field.next_review_date', default='Next Review Date')).grid(row=7, column=0, sticky='e', **gov_pad)
        ttk.Entry(gov_inner, textvariable=self.ka_next_review_var).grid(row=7, column=1, sticky='ew', **gov_pad)
        ttk.Label(gov_inner, text=self.tr('model.ka.field.classification', default='Classification')).grid(row=8, column=0, sticky='e', **gov_pad)
        self.ka_classification_cb = choice_combo(
            gov_inner, self.ka_classification_var, governance_labels(CLASSIFICATIONS, self.tr))
        self.ka_classification_cb.grid(row=8, column=1, sticky='ew', **gov_pad)
        ttk.Label(gov_inner, text=self.tr('model.ka.field.access_group', default='Access Group')).grid(row=9, column=0, sticky='e', **gov_pad)
        self.ka_access_group_cb = choice_combo(gov_inner, self.ka_access_group_var, governance_labels(['None'], self.tr))
        self.ka_access_group_cb.grid(row=9, column=1, sticky='ew', **gov_pad)
        self.ka_btn_sensitive_check = ttk.Button(
            gov_inner, text=self.tr('model.ka.btn.sensitive_check', default='Sensitive Data Check'),
            style='Secondary.TButton',
            command=self.open_sensitive_data_check_dialog,
        )
        self.ka_btn_sensitive_check.grid(row=10, column=0, columnspan=2, sticky='w', padx=(10, 10), pady=4)
        self.ka_btn_sensitive_check.grid_remove()
        self.ka_retention_lbl = ttk.Label(gov_inner, text=self.tr('model.ka.field.retention_category', default='Retention Category'))
        self.ka_retention_lbl.grid(row=11, column=0, sticky='e', **gov_pad)
        self.ka_retention_cb = ttk.Combobox(gov_inner, textvariable=self.ka_retention_display_var,
                                             state='readonly',
                                             values=[self._ka_retention_display(c) for c in self._ka_retention_codes])
        self.ka_retention_cb.grid(row=11, column=1, sticky='ew', **gov_pad)
        self.ka_retention_period_lbl = ttk.Label(gov_inner, text=self.tr('model.ka.field.retention_period', default='Retention Period (years)'))
        self.ka_retention_period_lbl.grid(row=12, column=0, sticky='e', **gov_pad)
        self.ka_retention_period_sb = ttk.Spinbox(gov_inner, textvariable=self.ka_retention_period_var,
                                                   from_=0, to=99, width=8)
        self.ka_retention_period_sb.grid(row=12, column=1, sticky='w', **gov_pad)
        # No-op publish_ready label retained for back-compat with refresh helpers.
        self.ka_publish_ready_lbl = ttk.Label(gov_inner, textvariable=self.ka_publish_ready_var)
        # Not gridded — replaced by self.ka_prereq_lines.
        self.ka_owner_validation_lbl = tk.Label(gov_inner, text='', font=('Segoe UI', 9, 'bold'))
        self.ka_validator_validation_lbl = tk.Label(gov_inner, text='', font=('Segoe UI', 9, 'bold'))
        self.ka_effective_validation_lbl = tk.Label(gov_inner, text='', font=('Segoe UI', 9, 'bold'))

        # Tab "History".
        self.ka_tab_history = ttk.Frame(self.ka_notebook)
        self.ka_notebook.add(self.ka_tab_history, text=self.tr('knowledge_assets.v2.tab.history', default='History'))
        self.ka_tab_history.grid_rowconfigure(0, weight=1)
        self.ka_tab_history.grid_columnconfigure(0, weight=1)
        timeline_panel = self._build_timeline_panel(self.ka_tab_history)
        timeline_panel.grid(row=0, column=0, sticky='nsew', padx=PADX, pady=PADY)

        # Tab "Feedback" (PART 14).
        self.ka_tab_feedback = ttk.Frame(self.ka_notebook)
        self.ka_notebook.add(self.ka_tab_feedback, text=self.tr('knowledge_assets.v2.tab.feedback', default='Feedback'))
        self._build_feedback_tab(self.ka_tab_feedback)

        # PART 13: role/state-aware action bar split into grouped rows so the
        # 11 buttons cannot overflow the panel width. Each role-group sits on
        # its own row with a small label and a separator below.
        action_wrap = ttk.Frame(right)
        action_wrap.grid(row=3, column=0, sticky='ew', padx=PADX, pady=(4, PADY))
        action_wrap.grid_columnconfigure(0, weight=1)

        new_row = ttk.Frame(action_wrap)
        new_row.grid(row=0, column=0, sticky='ew', pady=(0, 4))
        new_buttons = build_shared_action_bar(new_row, self._form_palette(), [
            {'name': 'new', 'text': self.tr('model.ka.btn.new_asset', default='New Asset'), 'command': self._open_new_asset_dialog, 'kind': 'primary'},
        ], dark_mode=self.dark_mode)

        ttk.Separator(action_wrap, orient='horizontal').grid(row=1, column=0, sticky='ew', pady=(2, 4))

        editor_row = ttk.Frame(action_wrap)
        editor_row.grid(row=2, column=0, sticky='ew', pady=(0, 2))
        ttk.Label(
            editor_row,
            text=self.tr('knowledge_assets.v2.actions.editor_label', default='Editor actions'),
            style='Muted.TLabel',
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 2))
        editor_buttons_frame = ttk.Frame(editor_row)
        editor_buttons_frame.pack(anchor='w')
        editor_buttons = build_shared_action_bar(editor_buttons_frame, self._form_palette(), [
            {'name': 'save', 'text': self.tr('model.ka.btn.save', default='Save'), 'command': self.save_adr, 'kind': 'primary'},
            {'name': 'submit', 'text': self.tr('model.ka.btn.submit_review', default='Submit for Review'), 'command': self.submit_adr_for_review, 'kind': 'primary'},
            {'name': 'discard', 'text': self.tr('model.ka.btn.discard_draft', default='Discard Draft'), 'command': self.discard_adr_draft, 'kind': 'secondary'},
        ], dark_mode=self.dark_mode)

        reviewer_row = ttk.Frame(action_wrap)
        reviewer_row.grid(row=3, column=0, sticky='ew', pady=(4, 2))
        ttk.Label(
            reviewer_row,
            text=self.tr('knowledge_assets.v2.actions.reviewer_label', default='Reviewer actions'),
            style='Muted.TLabel',
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 2))
        reviewer_buttons_frame = ttk.Frame(reviewer_row)
        reviewer_buttons_frame.pack(anchor='w')
        reviewer_buttons = build_shared_action_bar(reviewer_buttons_frame, self._form_palette(), [
            {'name': 'publish', 'text': self.tr('model.ka.btn.approve_publish', default='Approve Publish'), 'command': self.publish_adr, 'kind': 'primary'},
            {'name': 'request_changes', 'text': self.tr('knowledge_assets.v2.actions.request_changes', default='Request Changes'), 'command': self.request_asset_changes, 'kind': 'secondary'},
            {'name': 'reviewed', 'text': self.tr('model.ka.btn.mark_reviewed', default='Mark Reviewed'), 'command': self.mark_adr_reviewed, 'kind': 'secondary'},
        ], dark_mode=self.dark_mode)

        lifecycle_row = ttk.Frame(action_wrap)
        lifecycle_row.grid(row=4, column=0, sticky='ew', pady=(4, 0))
        ttk.Label(
            lifecycle_row,
            text=self.tr('knowledge_assets.v2.actions.lifecycle_label', default='Lifecycle actions'),
            style='Muted.TLabel',
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 2))
        lifecycle_buttons_frame = ttk.Frame(lifecycle_row)
        lifecycle_buttons_frame.pack(anchor='w')
        lifecycle_buttons = build_shared_action_bar(lifecycle_buttons_frame, self._form_palette(), [
            {'name': 'version', 'text': self.tr('model.ka.btn.new_version', default='Create New Version'), 'command': self.create_new_adr_version, 'kind': 'primary'},
            {'name': 'retire', 'text': self.tr('model.ka.btn.retire', default='Retire'), 'command': self.retire_adr, 'kind': 'primary'},
            {'name': 'dispose', 'text': self.tr('model.ka.btn.record_disposal', default='Record Disposal'), 'command': self.record_disposal, 'kind': 'danger'},
            {'name': 'delete', 'text': self.tr('model.ka.btn.delete', default='🗑️ Delete'), 'command': self.delete_adr, 'kind': 'danger'},
        ], dark_mode=self.dark_mode)

        # Track group rows so empty groups can be hidden in _apply_action_visibility.
        self._ka_action_group_rows = [editor_row, reviewer_row, lifecycle_row]

        # Keep a single reference for legacy theme-refresh code paths.
        self.ka_action_bar = editor_buttons['_action_bar']
        self.ka_btn_new = new_buttons['new']
        # Backward compatibility alias for code that still references the
        # standalone wizard button (the wizard now opens from the New Asset dialog).
        self.ka_btn_new_wizard = self.ka_btn_new
        self.ka_btn_save = editor_buttons['save']
        self.ka_btn_submit = editor_buttons['submit']
        self.ka_btn_discard = editor_buttons['discard']
        self.ka_btn_publish = reviewer_buttons['publish']
        self.ka_btn_request_changes = reviewer_buttons['request_changes']
        self.ka_btn_reviewed = reviewer_buttons['reviewed']
        self.ka_btn_version = lifecycle_buttons['version']
        self.ka_btn_retire = lifecycle_buttons['retire']
        self.ka_btn_dispose = lifecycle_buttons['dispose']
        self.ka_btn_delete = lifecycle_buttons['delete']

        for btn, cmd, kind in [
            (self.ka_btn_new, self._open_new_asset_dialog, 'primary'),
            (self.ka_btn_save, self.save_adr, 'primary'),
            (self.ka_btn_submit, self.submit_adr_for_review, 'primary'),
            (self.ka_btn_publish, self.publish_adr, 'primary'),
            (self.ka_btn_request_changes, self.request_asset_changes, 'secondary'),
            (self.ka_btn_version, self.create_new_adr_version, 'primary'),
            (self.ka_btn_retire, self.retire_adr, 'primary'),
            (self.ka_btn_dispose, self.record_disposal, 'danger'),
            (self.ka_btn_reviewed, self.mark_adr_reviewed, 'secondary'),
            (self.ka_btn_delete, self.delete_adr, 'danger'),
            (self.ka_btn_discard, self.discard_adr_draft, 'secondary'),
        ]:
            self._register_guarded_button(btn, cmd, kind=kind)

        self._register_guarded_button(self.ka_btn_date_picker, self.open_adr_effective_date_picker, kind='secondary')

        self._action_tooltips.update({
            self.ka_btn_new: Tooltip(self.ka_btn_new, self.tr('model.ka.tooltip.new', default='Start unsaved Decision Record draft')),
            self.ka_btn_save: Tooltip(self.ka_btn_save, self.tr('model.ka.tooltip.save', default='Save Decision Record draft')),
            self.ka_btn_submit: Tooltip(self.ka_btn_submit, self.tr('model.ka.tooltip.submit', default='Submit Decision Record for review')),
            self.ka_btn_publish: Tooltip(self.ka_btn_publish, self.tr('model.ka.tooltip.publish', default='Approve and publish Decision Record')),
            self.ka_btn_version: Tooltip(self.ka_btn_version, self.tr('model.ka.tooltip.version', default='Create Decision Record new version')),
            self.ka_btn_retire: Tooltip(self.ka_btn_retire, self.tr('model.ka.tooltip.retire', default='Retire Decision Record')),
            self.ka_btn_dispose: Tooltip(self.ka_btn_dispose, self.tr('model.ka.tooltip.dispose', default='Record disposal (Admin, Retired assets only)')),
            self.ka_btn_reviewed: Tooltip(self.ka_btn_reviewed, self.tr('model.ka.tooltip.reviewed', default='Mark Decision Record reviewed')),
            self.ka_btn_delete: Tooltip(self.ka_btn_delete, self.tr('model.ka.tooltip.delete', default='Delete Decision Record draft (Admin only)')),
            self.ka_btn_discard: Tooltip(self.ka_btn_discard, self.tr('model.ka.tooltip.discard', default='Discard unsaved Decision Record draft')),
            self.ka_btn_date_picker: Tooltip(self.ka_btn_date_picker, self.tr('model.ka.tooltip.date_picker', default='Pick Decision Record effective date')),
            self.ka_btn_bookmark: Tooltip(self.ka_btn_bookmark, self.tr('model.ka.tooltip.bookmark', default='Save this item to My Work.')),
        })
        # Backward-compat: the legacy "request access" button is replaced by the
        # restricted-overlay button. Keep an attribute around so other refresh
        # helpers can still reference it without crashing.
        self.btn_request_asset_access = self.btn_ka_restricted_request

        self.ka_effective_var.trace_add('write', lambda *_: self._recompute_adr_next_review())
        self.ka_review_freq_var.trace_add('write', lambda *_: self._recompute_adr_next_review())
        self.refresh_knowledge_assets_list()
        self.refresh_adr_permissions_ui()

    def _active_asset_type(self):
        if self.current_asset_id:
            asset = get_knowledge_asset(self.current_asset_id) or {}
            return (asset.get('asset_type') or 'ADR').upper()
        return _asset_type_to_code(self.ka_asset_type_var.get() or 'Decision Record').upper()

    def _render_asset_content_editor(self):
        if not hasattr(self, 'ka_content_frame'):
            return
        for child in self.ka_content_frame.winfo_children():
            child.destroy()
        self.ka_content_frame.columnconfigure(0, weight=1)
        self.ka_text_widgets = {}
        asset_type = _asset_type_to_code(self.ka_asset_type_var.get() or 'Decision Record').upper()
        if asset_type == 'KA':
            self.ka_content_frame.configure(text=self.tr('model.ka.content.ka', default='Knowledge Article Content'))
            fields = [
                ('problem', self.tr('model.ka.field.ka.problem', default='Problem')),
                ('symptoms', self.tr('model.ka.field.ka.symptoms', default='Symptoms')),
                ('environment', self.tr('model.ka.field.ka.environment', default='Environment')),
                ('root_cause', self.tr('model.ka.field.ka.root_cause', default='Root Cause')),
                ('resolution_steps', self.tr('model.ka.field.ka.resolution_steps', default='Resolution Steps')),
                ('workarounds', self.tr('model.ka.field.ka.workarounds', default='Workarounds')),
                ('verification', self.tr('model.ka.field.ka.verification', default='Verification')),
                ('references', self.tr('model.ka.field.references', default='References')),
            ]
        elif asset_type == 'SOP':
            self.ka_content_frame.configure(text=self.tr('model.ka.content.sop', default='Standard Procedure Content'))
            fields = [
                ('purpose', self.tr('model.ka.field.sop.purpose', default='Purpose')),
                ('scope', self.tr('model.ka.field.sop.scope', default='Scope')),
                ('responsibilities', self.tr('model.ka.field.sop.responsibilities', default='Responsibilities')),
                ('procedure_steps', self.tr('model.ka.field.sop.procedure_steps', default='Procedure Steps')),
                ('references', self.tr('model.ka.field.references', default='References'))
            ]
        elif asset_type == 'FAQ':
            self.ka_content_frame.configure(text=self.tr('model.ka.content.faq', default='FAQ Content'))
            fields = [
                ('question', self.tr('model.ka.field.faq.question', default='Question')),
                ('answer', self.tr('model.ka.field.faq.answer', default='Answer')),
                ('category', self.tr('model.ka.field.faq.category', default='Category')),
                ('related_assets', self.tr('model.ka.field.faq.related_assets', default='Related assets'))
            ]
        elif asset_type == 'CHECKLIST':
            self.ka_content_frame.configure(text=self.tr('model.ka.content.checklist', default='Checklist Content'))
            fields = [
                ('checklist_title', self.tr('model.ka.field.checklist.title', default='Title')),
                ('checklist_items', self.tr('model.ka.field.checklist.items', default='Checklist items (one per line or JSON array)')),
                ('checklist_context', self.tr('model.ka.field.checklist.context', default='Context')),
                ('references', self.tr('model.ka.field.references', default='References'))
            ]
        elif asset_type == 'AAR':
            self.ka_content_frame.configure(text=self.tr('model.ka.content.aar', default='Lessons Learned Content'))
            fields = [
                ('event_description', self.tr('model.ka.field.aar.event_description', default='Event description')),
                ('what_was_planned', self.tr('model.ka.field.aar.what_was_planned', default='What was planned')),
                ('what_happened', self.tr('model.ka.field.aar.what_happened', default='What happened')),
                ('lessons_learned', self.tr('model.ka.field.aar.lessons_learned', default='Lessons learned')),
                ('recommendations', self.tr('model.ka.field.aar.recommendations', default='Recommendations')),
                ('references', self.tr('model.ka.field.references', default='References'))
            ]
        else:
            self.ka_content_frame.configure(text=self.tr('model.ka.content.adr', default='Decision Record Content'))
            fields = [
                ('context', self.tr('model.ka.field.adr.context', default='Context')),
                ('decision', self.tr('model.ka.field.adr.decision', default='Decision')),
                ('rationale', self.tr('model.ka.field.adr.rationale', default='Rationale')),
                ('options_considered', self.tr('model.ka.field.adr.options_considered', default='Options considered')),
                ('consequences', self.tr('model.ka.field.adr.consequences', default='Consequences')),
                ('references', self.tr('model.ka.field.references', default='References')),
            ]
        # Help-popup catalog for the active asset type (PART 7).
        help_keys = KA_FIELD_HELP.get(asset_type, {})
        self._ka_field_help_buttons = {}
        for idx, (key, lbl) in enumerate(fields):
            label_wrap = ttk.Frame(self.ka_content_frame)
            label_wrap.grid(row=2*idx, column=0, sticky='w', padx=10, pady=(5, 1))
            ttk.Label(label_wrap, text=lbl, wraplength=250).pack(side=tk.LEFT)
            help_key = help_keys.get(key)
            if help_key:
                title = self.tr(f'{help_key}.title', default=lbl)
                body = self.tr(f'{help_key}.body', default='')
                help_btn = ttk.Button(
                    label_wrap,
                    text=self.tr('knowledge_assets.v2.icon.help', default='?'),
                    width=2,
                    style='Secondary.TButton',
                    command=lambda t=title, b=body: self._show_help_popup(t, b),
                )
                help_btn.pack(side=tk.LEFT, padx=(4, 0))
                self._ka_field_help_buttons[key] = help_btn
            txt = tk.Text(self.ka_content_frame, height=4, width=20, relief='solid', borderwidth=1, wrap='word')
            txt.grid(row=2*idx+1, column=0, sticky='ew', padx=10, pady=(0, 5))
            self.ka_text_widgets[key] = txt

    def _auto_select_asset_row(self):
        if not hasattr(self, 'ka_tv'):
            return None
        locked = getattr(self, '_asset_restricted_reasons', {})
        rows = [r for r in self.ka_tv.get_children() if int(r) not in locked]
        if not rows:
            return None
        preferred = str(self.current_asset_id)
        target = preferred if preferred in rows else rows[0]
        if self.ka_tv.selection() != (target,):
            self.ka_tv.selection_set(target)
        self.ka_tv.focus(target)
        self.ka_tv.see(target)
        try:
            aid = int(target)
        except (TypeError, ValueError):
            return None
        return aid

    def refresh_knowledge_assets_list(self):
        if getattr(self, '_ka_resetting_filters', False) or not hasattr(self, 'ka_tv'):
            return
        self._refresh_knowledge_asset_selectors()
        rows = get_knowledge_assets_catalog()
        rows.sort(key=self._asset_row_sort_key)

        actor_id, role = get_current_user(self)
        self._asset_restricted_reasons = {}

        # Refresh type-chip counts (only items the user can view at all).
        type_counts = {code: 0 for code in ASSET_TYPE_DISPLAY}
        type_counts['ALL'] = 0
        for r in rows:
            allowed_for_count, _r = can_view_asset(r, actor_id, role)
            if not allowed_for_count:
                continue
            type_counts['ALL'] += 1
            code = (r.get('asset_type') or 'ADR').upper()
            if code in type_counts:
                type_counts[code] += 1
        self._ka_type_counts = type_counts
        self._refresh_type_chip_labels()

        self.ka_tv.delete(*self.ka_tv.get_children())
        q = self.ka_search_var.get().strip().lower()
        preset = self.ka_preset_var.get() or 'all'
        today_str = utc_now().date().isoformat()
        unrestricted_list = (not q and preset == 'all' and all(
            var.get() == 'All' for var in (self.ka_type_filter_var, self.ka_status_var,
                                         self.ka_class_var, self.ka_process_filter_var)))
        for item in rows:
            # Mask before applying filters. A search or a type filter must
            # not establish whether a hidden title, link or status matches.
            allowed, reason = can_view_asset(item, actor_id, role)
            if not allowed:
                if unrestricted_list:
                    self._asset_restricted_reasons[item['id']] = reason
                    self.ka_tv.insert('', 'end', iid=str(item['id']), tags=('row_locked',),
                        values=('🔒', self.tr('knowledge_assets.v2.row.restricted_title',
                                              default='Access required'), '', '', ''))
                continue
            if q and q not in (item.get('title') or '').lower():
                continue
            if self.ka_type_filter_var.get() != 'All' and item.get('asset_type') != _asset_type_to_code(self.ka_type_filter_var.get()):
                continue
            if self.ka_status_var.get() != 'All' and item.get('status') != self.ka_status_var.get():
                continue
            if self.ka_class_var.get() != 'All' and item.get('classification') != self.ka_class_var.get():
                continue
            pf = self.ka_process_filter_var.get()
            if pf != 'All':
                pid = int(pf.split(':', 1)[0])
                if (item.get('process_id') or 0) != pid:
                    continue
            # PART 9: filter presets.
            if preset == 'my_drafts':
                if (item.get('status') or '') != 'Draft':
                    continue
                if (item.get('owner_actor_id') or 0) != (actor_id or 0):
                    continue
            elif preset == 'published':
                if (item.get('status') or '') != 'Published':
                    continue
            elif preset == 'needs_review':
                if (item.get('status') or '') != 'Under Review':
                    continue
                if (item.get('validator_actor_id') or 0) != (actor_id or 0):
                    continue
            elif preset == 'overdue':
                nrd = (item.get('next_review_date') or '').strip()
                if not nrd or nrd >= today_str:
                    continue
                if (item.get('status') or '') != 'Published':
                    continue
            iid = str(item['id'])
            asset_type = (item.get('asset_type') or 'ADR').upper()
            icon = ASSET_TYPE_ICON.get(asset_type, '📄')
            classification = (item.get('classification') or 'Internal').strip()
            lock_glyph = ' 🔒' if classification in ('Confidential', 'Restricted') else ''
            title_text = (item.get('title') or '').strip() or self.tr('model.ka.untitled', default='Untitled {type}', type=asset_type)
            linked_pid = item.get('process_id')
            if linked_pid and self._ka_visible_process(linked_pid):
                title_text += f"  {self.tr('knowledge_assets.v2.linked_process.row', default='🔗 P{id}', id=linked_pid)}"
            display_icon = f"{icon}{lock_glyph}"
            status = _normalize_status(item.get('status'))
            raw_version = str(item.get('version') or '1.0').strip()
            version = raw_version if raw_version.lower().startswith('v') else f'v{raw_version}'
            updated = _humanize_relative_time(item.get('updated_at'), self.tr) or self.tr('knowledge_assets.v2.row.no_updated', default='—')
            self.ka_tv.insert('', 'end', iid=iid,
                              values=(display_icon, title_text, self.tr_status(status), version, updated),
                              tags=(f"status_{status.lower().replace(' ', '_')}",))
        if not self.ka_tv.get_children():
            self.ka_badge_var.set(self.tr('model.ka.badge.no_assets', default='No assets. Click New Decision Record'))
            if not rows and not self.ka_is_draft_session:
                self.new_adr()
                return

        if self.ka_is_draft_session and hasattr(self, 'ka_tv'):
            self.ka_tv.selection_remove(self.ka_tv.selection())
            self.ka_tv.focus('')
            self.refresh_adr_permissions_ui()
            return

        auto_asset_id = self._auto_select_asset_row()
        if auto_asset_id is not None and auto_asset_id != self.current_asset_id:
            self.open_knowledge_asset(auto_asset_id)
            return

        self.refresh_adr_permissions_ui()

    def on_asset_selected(self, _event=None):
        sel = self.ka_tv.selection() if hasattr(self, 'ka_tv') else []
        if not sel:
            self._ka_select_user_intent = False
            return
        if self.ka_is_draft_session and not self._ka_select_user_intent:
            # Prevent implicit reselection from replacing unsaved ADR draft context.
            self.ka_tv.selection_remove(sel)
            return
        self._ka_select_user_intent = False
        try:
            aid = int(sel[0])
        except (TypeError, ValueError):
            return
        if aid == self.current_asset_id:
            return
        reason = getattr(self, '_asset_restricted_reasons', {}).get(aid)
        if reason:
            messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
            return
        self.open_knowledge_asset(aid)

    def _ka_visible_process(self, pid):
        if not pid:
            return None
        proc = get_process_by_id(pid)
        return proc if proc and can_view_process(proc, *get_current_user(self))[0] else None

    def _align_asset_selection(self, aid):
        # Treeview delivers selection events asynchronously. Keep its current
        # item and the form in agreement before any queued events can run.
        tree = getattr(self, 'ka_tv', None)
        if tree is None:
            return
        key = str(aid)
        if not tree.exists(key):
            self._ka_resetting_filters = True
            try:
                for var in (self.ka_type_filter_var, self.ka_class_var,
                            self.ka_status_var, self.ka_process_filter_var):
                    var.set('All')
                self.ka_search_var.set('')
                self.ka_preset_var.set('all')
            finally:
                self._ka_resetting_filters = False
            self.refresh_knowledge_assets_list()
            self._refresh_ka_preset_chips()
        if tree.exists(key):
            if tree.selection() != (key,):
                tree.selection_set(key)
            tree.focus(key)
            tree.see(key)

    def open_knowledge_asset(self, aid):
        asset = get_knowledge_asset(aid)
        if not asset:
            return
        self.current_asset_id = aid
        self.ka_is_draft_session = False
        # PART 10: show restricted overlay when the user can't view the content.
        actor_id, role = get_current_user(self)
        allowed_view, view_reason = can_view_asset(asset, actor_id, role)
        if not allowed_view:
            self._show_ka_restricted_overlay(asset)
            self.ka_linked_process_var.set('')
            self._update_ka_lifecycle_indicator(asset.get('status'))
            self._update_ka_next_step_banner(asset)
            self.refresh_adr_permissions_ui()
            return
        self._align_asset_selection(aid)
        self._hide_ka_restricted_overlay()
        self.ka_asset_type_var.set(_asset_type_to_display((asset.get('asset_type') or 'ADR').upper()))
        self._render_asset_content_editor()
        self.ka_type_create_cb.configure(state='disabled')
        self.ka_title_var.set(asset.get('title') or '')
        proc = self._ka_visible_process(asset.get('process_id'))
        self._ka_hidden_link = None if proc else asset.get('process_id')
        self.ka_process_var.set(f"{proc['id']}: {proc['name']}" if proc else '')
        self.ka_tags_var.set(asset.get('tags') or '')
        self.ka_acronyms_var.set(asset.get('acronyms') or '')
        self.ka_synonyms_var.set(asset.get('synonyms') or '')
        self.ka_ar_var.set(asset.get('preferred_term_ar') or '')
        self.ka_fr_var.set(asset.get('preferred_term_fr') or '')
        self.ka_owner_var.set(_selected_label(self.ka_owner_cb, asset.get('owner_actor_id')))
        self.ka_validator_var.set(_selected_label(self.ka_validator_cb, asset.get('validator_actor_id')))
        self.ka_effective_var.set(asset.get('effective_date') or '')
        self.ka_review_freq_var.set(str(asset.get('review_frequency_months') or ''))
        self.ka_next_review_var.set(asset.get('next_review_date') or '')
        self.ka_classification_var.set(asset.get('classification') or 'Internal')
        self.ka_access_group_var.set(_selected_label(
            self.ka_access_group_cb, asset.get('access_group_id'), 'None'))
        _retention_code = asset.get('retention_category') or ''
        self.ka_retention_display_var.set(self._ka_retention_display(_retention_code))
        self.ka_retention_category_var.set(_retention_code)
        self.ka_retention_period_var.set(str(asset.get('retention_period_years') or ''))
        for key, w in self.ka_text_widgets.items():
            w.delete('1.0', 'end')
            w.insert('1.0', asset.get(key) or '')
        self._refresh_ka_feedback_summary()
        missing = []
        if not asset.get('owner_actor_id'):
            missing.append('Owner')
        if not asset.get('validator_actor_id'):
            missing.append('Validator')
        if not asset.get('effective_date'):
            missing.append('Effective Date')
        if missing:
            translated_missing = [self._tr_prereq_label(m) for m in missing]
            self.ka_publish_ready_var.set(
                self.tr('model.ka.publish.missing', default='Missing for publish: {list}', list=', '.join(translated_missing))
            )
        else:
            self.ka_publish_ready_var.set(self.tr('model.ka.publish.ready', default='Publish prerequisites met.'))
        _status = (asset.get('status') or 'Draft')
        _mode = self.tr('model.ka.badge.editable', default='editable') if _status == 'Draft' else self.tr('model.ka.badge.readonly', default='read-only')
        self.ka_badge_var.set(self.tr('model.ka.badge.format', default='{status} — {mode}', status=self.tr_status(_status).upper(), mode=_mode))
        self._render_feedback_banner('asset', asset)
        kind = (asset.get('asset_type') or 'ADR').upper()
        self._render_timeline(kind, aid, asset)
        # PART 3 & 4 & 11: lifecycle, next-step, linked-process indicator.
        self._update_ka_lifecycle_indicator(_status)
        self._update_ka_next_step_banner(asset)
        self._update_linked_process_indicator(proc['id'] if proc else None)
        self.refresh_adr_permissions_ui()
        self._refresh_asset_bookmark_ui()
        # Refresh feedback tab whenever an asset is opened.
        self._refresh_feedback_tab(asset)
        if asset.get('classification') in ('Confidential', 'Restricted'):
            actor_id = getattr(self, 'current_user_actor_id', None)
            insert_access_log_entry(actor_id, 'knowledge_asset', aid,
                                    asset.get('classification'), 'view')

    def _asset_payload_from_form(self):
        process_id = int(self.ka_process_var.get().split(':', 1)[0]) if self.ka_process_var.get() else getattr(self, '_ka_hidden_link', None)
        owner_actor_id = int(self.ka_owner_var.get().split(':', 1)[0]) if self.ka_owner_var.get() else None
        validator_actor_id = int(self.ka_validator_var.get().split(':', 1)[0]) if self.ka_validator_var.get() else None
        group = self.ka_access_group_var.get()
        access_group_id = None if group in ('', 'None') else int(group.split(':', 1)[0])
        freq = self.ka_review_freq_var.get().strip()
        review_freq = int(freq) if freq.isdigit() else None
        return {
            'title': self.ka_title_var.get().strip() or self.tr('model.ka.untitled', default='Untitled {type}', type=self._active_asset_type()),
            'asset_type': self._active_asset_type(),
            'process_id': process_id,
            'owner_actor_id': owner_actor_id,
            'validator_actor_id': validator_actor_id,
            'effective_date': self.ka_effective_var.get().strip() or None,
            'review_frequency_months': review_freq,
            'next_review_date': self.ka_next_review_var.get().strip() or None,
            'classification': self.ka_classification_var.get() or 'Internal',
            'access_group_id': access_group_id,
            'tags': self.ka_tags_var.get().strip() or None,
            'preferred_term_ar': self.ka_ar_var.get().strip() or None,
            'preferred_term_fr': self.ka_fr_var.get().strip() or None,
            'synonyms': self.ka_synonyms_var.get().strip() or None,
            'acronyms': self.ka_acronyms_var.get().strip() or None,
        }

    def new_adr(self):
        self.current_asset_id = None
        self.ka_is_draft_session = True
        self.ka_asset_type_var.set('Decision Record')
        self._render_asset_content_editor()
        self.ka_type_create_cb.configure(state='readonly')
        self.ka_draft_content = {}
        self._ka_select_user_intent = False
        self._clear_adr_form()
        self.refresh_knowledge_assets_list()
        self._refresh_asset_bookmark_ui()
        if hasattr(self, 'ka_tv'):
            self.ka_tv.selection_remove(self.ka_tv.selection())
            self.ka_tv.focus('')
        self.refresh_adr_permissions_ui()
        self._refresh_asset_bookmark_ui()

    def _clear_adr_form(self):
        self.ka_title_var.set(self.tr('model.ka.untitled', default='Untitled {type}', type=self._active_asset_type()))
        self._ka_hidden_link = None
        self.ka_process_var.set('')
        self.ka_tags_var.set('')
        self.ka_acronyms_var.set('')
        self.ka_synonyms_var.set('')
        self.ka_ar_var.set('')
        self.ka_fr_var.set('')
        self.ka_owner_var.set('')
        self.ka_validator_var.set('')
        self.ka_effective_var.set('')
        self.ka_review_freq_var.set('')
        self.ka_next_review_var.set('')
        self.ka_classification_var.set('Internal')
        self._render_feedback_banner('asset', {})
        self.ka_access_group_var.set('None')
        self.ka_retention_display_var.set('')
        self.ka_retention_category_var.set('')
        self.ka_retention_period_var.set('')
        for w in self.ka_text_widgets.values():
            w.delete('1.0', 'end')
        self.ka_feedback_var.set(self.tr('model.ka.feedback.initial', default='Knowledge Article feedback: —'))
        if hasattr(self, 'ka_badge_var'):
            self.ka_badge_var.set(self.tr('model.ka.badge.initial', default='DRAFT — editable'))
        self._render_timeline('ADR', None, None)
        self._update_ka_lifecycle_indicator('Draft')
        self._update_ka_next_step_banner({'status': 'Draft'})
        self._update_linked_process_indicator(None)
        self._hide_ka_restricted_overlay()
        self._refresh_asset_bookmark_ui()
        self._refresh_feedback_tab({})

    def _adr_missing_prereqs(self):
        return compute_missing_prereqs(self.ka_owner_var.get().strip(), self.ka_validator_var.get().strip(), self.ka_effective_var.get().strip())

    def _tr_prereq_label(self, code):
        mapping = {
            'Owner': 'model.ka.field.owner',
            'Validator': 'model.ka.field.validator',
            'Effective Date': 'model.ka.field.effective_date',
        }
        key = mapping.get(code)
        return self.tr(key, default=code) if key else code

    def _ka_retention_display(self, code):
        if not code:
            return ''
        return self.tr(f'model.ka.retention.{code}', default=code)

    def _ka_retention_code_from_display(self, display):
        if not display:
            return ''
        for code in ('operational', 'decision_record', 'audit_evidence', 'access_log', 'personal_data', 'superseded_version'):
            if self._ka_retention_display(code) == display:
                return code
        return display

    def _refresh_adr_governance_markers(self):
        if not all(hasattr(self, n) for n in ('ka_owner_validation_lbl', 'ka_validator_validation_lbl', 'ka_effective_validation_lbl')):
            return
        palette = self._form_palette()
        missing = set(self._adr_missing_prereqs())
        set_prereq_indicator(self.ka_owner_validation_lbl, ok='Owner' not in missing, theme=palette)
        set_prereq_indicator(self.ka_validator_validation_lbl, ok='Validator' not in missing, theme=palette)
        set_prereq_indicator(self.ka_effective_validation_lbl, ok='Effective Date' not in missing, theme=palette)
        if missing:
            translated = [self._tr_prereq_label(m) for m in sorted(missing)]
            self.ka_publish_ready_var.set(
                self.tr('model.ka.publish.prereqs_missing', default='Publish prerequisites: missing {list}', list=', '.join(translated))
            )
        else:
            self.ka_publish_ready_var.set(self.tr('model.ka.publish.prereqs_ready', default='Publish prerequisites: ready'))

    def refresh_adr_permissions_ui(self):
        if not hasattr(self, 'ka_btn_save'):
            return
        role = self._current_user_role()
        actor_id = self.current_user_actor_id
        asset = get_knowledge_asset(self.current_asset_id) if self.current_asset_id else {'status': 'Draft', 'classification': self.ka_classification_var.get() or 'Internal', 'access_group_id': None}
        if self.current_asset_id and not asset:
            return
        can_view, view_reason = can_view_asset(asset, actor_id, role)
        can_edit, edit_reason = can_edit_asset(asset, actor_id, role)
        if self.ka_is_draft_session:
            can_edit = role in (ROLES['ADMIN'], ROLES['EDITOR'])
            edit_reason = self.tr('model.ka.reason.draft_enabled', default='Enabled in unsaved Decision Record draft session.') if can_edit else self.tr('model.ka.reason.draft_disabled', default='Disabled: Admin/Editor required.')
        submit_ok, submit_reason = can_submit_asset_for_review(asset, actor_id, role)
        publish_ok, publish_reason = can_publish_asset(asset, actor_id, role)
        new_ver_ok, new_ver_reason = can_create_new_asset_version(asset, actor_id, role)
        status = (asset.get('status') or 'Draft') if not self.ka_is_draft_session else 'Draft'
        missing = self._adr_missing_prereqs()
        editable = can_view and can_edit and status == 'Draft'

        for w in (self.ka_owner_cb, self.ka_validator_cb, self.ka_process_cb, self.ka_access_group_cb, self.ka_classification_cb):
            w.configure(state='readonly' if editable else 'disabled')
        if getattr(self, '_ka_hidden_link', None):
            self.ka_process_cb.configure(state='disabled')
        for w in (self.ka_btn_date_picker,):
            self._set_button_state(w, editable, edit_reason)
        for key in ('ka_title_var','ka_tags_var','ka_acronyms_var','ka_synonyms_var','ka_ar_var','ka_fr_var','ka_effective_var','ka_review_freq_var','ka_next_review_var'):
            pass
        for txt in self.ka_text_widgets.values():
            txt.configure(state='normal' if editable else 'disabled')

        self._set_button_state(self.ka_btn_save, editable, edit_reason)
        self._set_button_state(self.ka_btn_submit, submit_ok and not self.ka_is_draft_session, submit_reason)
        self._set_button_state(self.ka_btn_publish, publish_ok, publish_reason)
        self._set_button_state(self.ka_btn_version, new_ver_ok, new_ver_reason)
        kind = asset.get('asset_type') or 'ADR'
        request_ok, request_reason = can_request_changes_entity(kind, asset, actor_id, role)
        self._set_button_state(self.ka_btn_request_changes, request_ok, request_reason)
        retire_ok, retire_reason = can_retire_entity(kind, asset, actor_id, role)
        self._set_button_state(
            self.ka_btn_retire,
            retire_ok,
            retire_reason,
        )
        dispose_ok = (status == 'Retired' and role == ROLES['ADMIN'] and not self.ka_is_draft_session and self.current_asset_id is not None)
        self._set_button_state(
            self.ka_btn_dispose,
            dispose_ok,
            self.tr('model.ka.reason.dispose_enabled', default='Record disposal (Admin + Retired required).') if dispose_ok else self.tr('model.ka.reason.dispose_disabled', default='Disabled: Admin + Retired asset required.'),
        )
        show_retention = status in ('Published', 'Retired') and not self.ka_is_draft_session
        for w in (self.ka_retention_lbl, self.ka_retention_cb,
                  self.ka_retention_period_lbl, self.ka_retention_period_sb):
            if show_retention:
                w.grid()
            else:
                w.grid_remove()
        _active_type = self._active_asset_type()
        reviewed_ok, reviewed_reason, _reviewed_code = self._mark_reviewed_permission(_active_type, asset)
        self._set_button_state(self.ka_btn_reviewed, reviewed_ok, reviewed_reason)
        delete_ok, delete_reason = can_delete_entity(kind, asset, actor_id, role)
        if self.ka_is_draft_session:
            delete_ok = role in (ROLES['ADMIN'], ROLES['EDITOR'])
        self._set_button_state(self.ka_btn_delete, delete_ok, delete_reason)
        # Visibility of the Discard button is driven by _set_action_visible above.
        self._set_button_state(
            self.ka_btn_discard,
            self.ka_is_draft_session,
            self.tr('model.ka.reason.discard_enabled', default='Enabled for unsaved draft.') if self.ka_is_draft_session else self.tr('model.ka.reason.discard_disabled', default='Disabled: only unsaved draft.'),
        )
        # Legacy alias btn_request_asset_access points to the restricted-overlay
        # button — only enable it when the asset is not viewable.
        if self.btn_request_asset_access is not None and self.btn_request_asset_access != getattr(self, 'btn_ka_restricted_request', None):
            self._set_button_state(self.btn_request_asset_access, not can_view, view_reason)

        # Sensitive Data Check button – show only for Confidential/Restricted assets
        # and only for Reviewer/Admin roles
        if hasattr(self, 'ka_btn_sensitive_check'):
            classification = self.ka_classification_var.get() if not self.ka_is_draft_session else (
                asset.get('classification') or 'Internal')
            sensitive_visible = (
                classification in ('Confidential', 'Restricted')
                and role in (ROLES['ADMIN'], ROLES['REVIEWER'])
                and self.current_asset_id is not None
            )
            if sensitive_visible:
                self.ka_btn_sensitive_check.grid()
            else:
                self.ka_btn_sensitive_check.grid_remove()

        # PART 13: hide buttons that don't apply to current role/state.
        is_admin = role == ROLES['ADMIN']
        is_reviewer = role == ROLES['REVIEWER']
        is_editor = role == ROLES['EDITOR']
        # Editor actions: visible only to Editor/Admin.
        self._set_action_visible(self.ka_btn_save, is_admin or is_editor)
        self._set_action_visible(self.ka_btn_submit, is_admin or is_editor)
        self._set_action_visible(self.ka_btn_discard, (is_admin or is_editor) and self.ka_is_draft_session)
        # Reviewer actions: only when an item is Under Review.
        self._set_action_visible(self.ka_btn_publish, (is_admin or is_reviewer) and status == 'Under Review')
        self._set_action_visible(self.ka_btn_request_changes, (is_admin or is_reviewer) and status == 'Under Review')
        self._set_action_visible(self.ka_btn_reviewed, (is_admin or is_reviewer) and status == 'Published')
        # Admin / lifecycle actions.
        self._set_action_visible(self.ka_btn_version, new_ver_ok)
        self._set_action_visible(self.ka_btn_retire, retire_ok)
        self._set_action_visible(self.ka_btn_dispose, is_admin and status == 'Retired')
        self._set_action_visible(self.ka_btn_delete, delete_ok and not self.ka_is_draft_session)
        # The shared guard mutes disallowed buttons but leaves their native
        # state normal. Keep keyboard activation aligned with the same policy.
        for button, enabled in (
            (self.ka_btn_new, is_editor or is_admin),
            (self.ka_btn_save, editable),
            (self.ka_btn_submit, submit_ok and not self.ka_is_draft_session),
            (self.ka_btn_discard, self.ka_is_draft_session and (is_admin or is_editor)),
            (self.ka_btn_publish, publish_ok),
            (self.ka_btn_request_changes, request_ok),
            (self.ka_btn_reviewed, reviewed_ok),
            (self.ka_btn_version, new_ver_ok),
            (self.ka_btn_retire, retire_ok),
            (self.ka_btn_dispose, dispose_ok),
            (self.ka_btn_delete, delete_ok),
        ):
            button.configure(state='normal' if enabled else 'disabled')
        # Update consolidated prerequisites checklist.
        self._update_prereq_checklist(asset)
        # Update lifecycle indicator + next-step banner.
        self._update_ka_lifecycle_indicator(status)
        self._update_ka_next_step_banner({**asset, 'status': status})
        # Apply role/state action visibility once.
        self._apply_action_visibility()
        update_badge_and_guidance(self.ka_badge_label if hasattr(self, 'ka_badge_label') else self.badge_label, self.ka_guidance_var, 'adr', status, role, missing, editable, self.ka_is_draft_session, self._form_palette())
        _draft_type_guidance = {
            'KA': self.tr('model.ka.guidance.draft.ka', default='Next: write resolution steps, then Submit for Review.'),
            'SOP': self.tr('model.ka.guidance.draft.sop', default='Next: fill in procedure steps, then Submit for Review.'),
            'FAQ': self.tr('model.ka.guidance.draft.faq', default='Next: fill in question and answer, then Submit for Review.'),
            'CHECKLIST': self.tr('model.ka.guidance.draft.checklist', default='Next: fill in checklist items, then Submit for Review.'),
            'AAR': self.tr('model.ka.guidance.draft.aar', default='Next: fill in what happened and lessons learned, then Submit for Review.'),
        }
        if _active_type in _draft_type_guidance:
            if status == 'Draft':
                self.ka_guidance_var.set(_draft_type_guidance[_active_type])
            elif status == 'Under Review':
                self.ka_guidance_var.set(self.tr('model.ka.guidance.under_review', default='Next: Approve Publish (Owner/Validator/Effective Date required).'))
            elif status == 'Published':
                self.ka_guidance_var.set(self.tr('model.ka.guidance.published', default='Read-only. Create New Version to propose changes.'))
        # keep StringVar in sync for existing bindings
        self.ka_badge_var.set((self.ka_badge_label if hasattr(self, 'ka_badge_label') else self.badge_label).cget('text'))
        self._refresh_adr_governance_markers()

    def open_sensitive_data_check_dialog(self):
        """Open a dialog to record the sensitive data checklist for the current asset."""
        if not self.current_asset_id:
            return
        role = self._current_user_role()
        if role not in (ROLES['ADMIN'], ROLES['REVIEWER']):
            messagebox.showwarning(
                self.tr('model.ka.sensitive.dialog.access_denied_title', default='Access Denied'),
                self.tr('model.ka.sensitive.dialog.access_denied_msg', default='Reviewer or Admin role required.'))
            return
        actor_id = getattr(self, 'current_user_actor_id', None)
        existing = get_sensitive_data_check(self.current_asset_id) or {}

        dlg = tk.Toplevel(self)
        dlg.title(self.tr('model.ka.sensitive.dialog.title', default='Sensitive Data Check'))
        dlg.geometry('420x380')
        dlg.grab_set()

        frm = ttk.Frame(dlg)
        frm.pack(fill='both', expand=True, padx=16, pady=12)

        check_fields = [
            ('contains_personal_data', self.tr('model.ka.sensitive.field.contains_personal_data', default='Contains Personal Data')),
            ('contains_security_details', self.tr('model.ka.sensitive.field.contains_security_details', default='Contains Security Details')),
            ('contains_procurement_sensitive', self.tr('model.ka.sensitive.field.contains_procurement_sensitive', default='Contains Procurement-Sensitive Information')),
            ('classification_correct', self.tr('model.ka.sensitive.field.classification_correct', default='Classification is Correct')),
            ('access_group_correct', self.tr('model.ka.sensitive.field.access_group_correct', default='Access Group is Correct')),
            ('audit_trail_enabled', self.tr('model.ka.sensitive.field.audit_trail_enabled', default='Audit Trail Enabled')),
        ]
        bvars = {}
        for key, label in check_fields:
            v = tk.BooleanVar(value=bool(existing.get(key, 0)))
            ttk.Checkbutton(frm, text=label, variable=v).pack(anchor='w', pady=3)
            bvars[key] = v

        ttk.Label(frm, text=self.tr('model.ka.sensitive.field.notes', default='Notes')).pack(anchor='w', pady=(8, 2))
        notes_var = tk.StringVar(value=existing.get('notes') or '')
        ttk.Entry(frm, textvariable=notes_var).pack(fill='x')

        def _save():
            data = {k: int(v.get()) for k, v in bvars.items()}
            data['notes'] = notes_var.get().strip()
            data['checked_by_actor_id'] = actor_id
            upsert_sensitive_data_check(self.current_asset_id, data)
            dlg.destroy()

        btn_row = ttk.Frame(dlg)
        btn_row.pack(fill='x', padx=16, pady=(0, 12))
        ttk.Button(btn_row, text=self.tr('model.ka.sensitive.btn.save', default='Save'), style='Primary.TButton', command=_save).pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(btn_row, text=self.tr('model.ka.sensitive.btn.cancel', default='Cancel'), style='Secondary.TButton', command=dlg.destroy).pack(side=tk.LEFT)

    def _save_asset_content(self, asset_id):
        """Route content widget values to the correct content table based on active asset type."""
        content = {k: self.ka_text_widgets[k].get('1.0', 'end').strip() for k in self.ka_text_widgets}
        atype = self._active_asset_type()
        if atype == 'KA':
            update_ka_content(asset_id, content, actor_id=self.current_user_actor_id)
        elif atype == 'SOP':
            update_sop_content(asset_id, content, actor_id=self.current_user_actor_id)
        elif atype == 'FAQ':
            update_faq_content(asset_id, content, actor_id=self.current_user_actor_id)
        elif atype == 'CHECKLIST':
            update_checklist_content(asset_id, content, actor_id=self.current_user_actor_id)
        elif atype == 'AAR':
            update_aar_content(asset_id, content, actor_id=self.current_user_actor_id)
        else:
            update_adr_content(asset_id, content, actor_id=self.current_user_actor_id)

    def save_adr(self):
        payload = self._asset_payload_from_form()
        if self.ka_is_draft_session and not self.current_asset_id:
            if self._current_user_role() not in (ROLES['ADMIN'], ROLES['EDITOR']):
                return messagebox.showwarning(
                    self.tr('common.dialog.warning_title', default='Warning'),
                    self.tr('model.ka.dialog.admin_editor_required', default='Admin/Editor required to save Decision Record draft.'),
                )
            save_payload = dict(payload)
            title = save_payload.pop('title', None) or self.tr('model.ka.untitled', default='Untitled {type}', type=self._active_asset_type())
            self.current_asset_id = insert_knowledge_asset(title, actor_id=self.current_user_actor_id, **save_payload)
            self._save_asset_content(self.current_asset_id)
            self.ka_is_draft_session = False
            self.refresh_knowledge_assets_list()
            self.open_knowledge_asset(self.current_asset_id)
            return
        if not self.current_asset_id:
            return self.new_adr()
        asset = get_knowledge_asset(self.current_asset_id)
        allowed, reason = can_edit_asset(asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
        update_knowledge_asset(self.current_asset_id, actor_id=self.current_user_actor_id, **payload)
        self._save_asset_content(self.current_asset_id)
        asset_status = (get_knowledge_asset(self.current_asset_id) or {}).get('status', '')
        if asset_status in ('Published', 'Retired'):
            update_knowledge_asset_retention(
                self.current_asset_id,
                self.ka_retention_category_var.get() or None,
                self.ka_retention_period_var.get().strip() or None,
                actor_id=self.current_user_actor_id,
            )
        self.refresh_knowledge_assets_list()
        self.refresh_adr_permissions_ui()

    def _submit_ka_feedback(self, helpful):
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id) or {}
        if (asset.get('asset_type') or 'ADR').upper() != 'KA':
            return
        insert_ka_feedback(self.current_user_actor_id, self.current_asset_id, self.last_search_query, 1 if helpful else 0)
        self._refresh_ka_feedback_summary()

    def _refresh_ka_feedback_summary(self):
        if not self.current_asset_id:
            self.ka_feedback_var.set(self.tr('model.ka.feedback.initial', default='Knowledge Article feedback: —'))
            return
        asset = get_knowledge_asset(self.current_asset_id) or {}
        if (asset.get('asset_type') or 'ADR').upper() != 'KA':
            self.ka_feedback_var.set(self.tr('model.ka.feedback.na', default='Knowledge Article feedback: N/A for this asset type'))
            return
        summary = get_ka_feedback_summary(self.current_asset_id)
        self.ka_feedback_var.set(self.tr(
            'model.ka.feedback.summary',
            default='Knowledge Article feedback: Helpful {helpful} | Not helpful {not_helpful}',
            helpful=summary['helpful'],
            not_helpful=summary['not_helpful'],
        ))

    def submit_adr_for_review(self):
        if self.ka_is_draft_session:
            self.save_adr()
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id)
        allowed, reason = can_submit_asset_for_review(asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
        update_knowledge_asset_status(self.current_asset_id, 'Under Review', actor_id=self.current_user_actor_id)
        self.refresh_knowledge_assets_list()
        self.open_knowledge_asset(self.current_asset_id)

    def publish_adr(self):
        if self.ka_is_draft_session:
            self.save_adr()
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id)
        allowed, reason = can_publish_asset(asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
        try:
            update_knowledge_asset_status(self.current_asset_id, 'Published', actor_id=self.current_user_actor_id)
        except AssetVersionConflict:
            return messagebox.showwarning(
                self.tr('common.dialog.warning_title', default='Warning'),
                self.tr('model.ka.dialog.version_conflict', default='This version cannot be published because its predecessor is no longer current.'),
            )
        self.refresh_knowledge_assets_list()
        self.open_knowledge_asset(self.current_asset_id)

    def create_new_adr_version(self):
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id)
        allowed, reason = can_create_new_asset_version(asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
        try:
            new_id = clone_adr_asset_version(self.current_asset_id, actor_id=self.current_user_actor_id)
        except AssetVersionConflict:
            return messagebox.showwarning(
                self.tr('common.dialog.warning_title', default='Warning'),
                self.tr('model.ka.dialog.successor_exists', default='This asset already has a successor. Open that version to continue.'),
            )
        self.refresh_knowledge_assets_list()
        if new_id:
            self.open_knowledge_asset(new_id)

    def retire_adr(self):
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id) or {}
        allowed, reason = can_retire_entity(
            asset.get('asset_type') or 'ADR', asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
        update_knowledge_asset_status(self.current_asset_id, 'Retired', actor_id=self.current_user_actor_id)
        self.refresh_knowledge_assets_list()
        self.open_knowledge_asset(self.current_asset_id)

    def mark_adr_reviewed(self):
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id)
        if not asset:
            return
        entity_kind = (asset.get('asset_type') or 'ADR').upper()
        allowed, reason, reason_code = self._mark_reviewed_permission(entity_kind, asset)
        self._log_review_action_execute(self.current_user_actor_id, entity_kind, self.current_asset_id, allowed, reason_code)
        if not allowed:
            return messagebox.showwarning(self.tr('model.process.dialog.review_title', default='Review'), reason)
        mark_knowledge_asset_reviewed(self.current_asset_id, actor_id=self.current_user_actor_id)
        self.open_knowledge_asset(self.current_asset_id)

    def delete_adr(self):
        if self.ka_is_draft_session and not self.current_asset_id:
            return self.discard_adr_draft()
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id) or {}
        allowed, reason = can_delete_entity(
            asset.get('asset_type') or 'ADR', asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
        if asset_has_open_impact(self.current_asset_id):
            return messagebox.showwarning(
                self.tr('common.dialog.warning_title', default='Warning'),
                self.tr('model.ka.dialog.linked_impact', default='Resolve the linked impact review before deleting this asset.'),
            )
        delete_knowledge_asset(self.current_asset_id, actor_id=self.current_user_actor_id)
        self.current_asset_id = None
        self.refresh_knowledge_assets_list()
        self.new_adr()

    def discard_adr_draft(self):
        if not self.ka_is_draft_session:
            return
        self.ka_is_draft_session = False
        self.current_asset_id = None
        self._clear_adr_form()
        self.refresh_knowledge_assets_list()
        self.refresh_adr_permissions_ui()

    def record_disposal(self):
        if not self.current_asset_id:
            return
        role = self._current_user_role()
        asset = get_knowledge_asset(self.current_asset_id)
        if not asset:
            return
        if role != ROLES['ADMIN']:
            return messagebox.showwarning(
                self.tr('common.dialog.warning_title', default='Warning'),
                self.tr('model.ka.disposal.admin_only', default='Record Disposal is restricted to Admin role.'))
        if (asset.get('status') or '') != 'Retired':
            return messagebox.showwarning(
                self.tr('common.dialog.warning_title', default='Warning'),
                self.tr('model.ka.disposal.retired_only', default='Disposal can only be recorded for Retired assets.'))

        from tkinter import simpledialog
        reason = simpledialog.askstring(
            self.tr('model.ka.disposal.dialog.title', default='Record Disposal'),
            self.tr('model.ka.disposal.prompt.reason', default='Enter disposal reason:'),
            parent=self)
        if not reason:
            return
        evidence = simpledialog.askstring(
            self.tr('model.ka.disposal.dialog.title', default='Record Disposal'),
            self.tr('model.ka.disposal.prompt.evidence', default='Evidence notes (optional):'),
            parent=self) or ''

        import datetime as _dt
        disposal_date = _dt.date.today().isoformat()
        insert_disposal_record(
            asset_id=self.current_asset_id,
            asset_title=asset.get('title') or '',
            version=asset.get('version') or '',
            reason=reason,
            disposal_date=disposal_date,
            approver_actor_id=self.current_user_actor_id,
            evidence_notes=evidence,
            actor_id=self.current_user_actor_id,
        )
        messagebox.showinfo(
            self.tr('model.ka.disposal.recorded_title', default='Disposal Recorded'),
            self.tr('model.ka.disposal.recorded_msg',
                    default="Disposal recorded for '{title}' on {date}.",
                    title=asset.get('title') or '', date=disposal_date))
        self.open_knowledge_asset(self.current_asset_id)

    def request_adr_access(self):
        payload = get_knowledge_asset(self.current_asset_id) if self.current_asset_id else {'title': self.ka_title_var.get().strip()}
        self._open_request_access_dialog(payload)

    # ── v2 helpers ────────────────────────────────────────────────────────
    def _show_help_popup(self, title, body):
        """Render a small modal dialog with title + body — used by all KA help icons."""
        dlg = tk.Toplevel(self)
        dlg.title(self.tr('process.help.dialog_title', default='Help'))
        dlg.transient(self)
        dlg.resizable(False, False)
        try:
            dlg.grab_set()
        except tk.TclError:
            pass
        outer = ttk.Frame(dlg, padding=14)
        outer.grid(row=0, column=0, sticky='nsew')
        ttk.Label(outer, text=title, font=('Segoe UI', 12, 'bold')).grid(row=0, column=0, sticky='w', pady=(0, 8))
        ttk.Label(outer, text=body, wraplength=480, justify='left').grid(row=1, column=0, sticky='w', pady=(0, 12))
        ttk.Button(outer, text=self.tr('process.help.close', default='Close'), command=dlg.destroy, style='Secondary.TButton').grid(row=2, column=0, sticky='e')
        try:
            dlg.update_idletasks()
            x = self.winfo_rootx() + max(20, (self.winfo_width() - dlg.winfo_width()) // 2)
            y = self.winfo_rooty() + max(20, (self.winfo_height() - dlg.winfo_height()) // 3)
            dlg.geometry(f'+{x}+{y}')
        except tk.TclError:
            pass

    def _show_asset_types_help(self):
        """PART 2: Asset Types Explained popup."""
        self._show_help_popup(
            self.tr('knowledge_assets.v2.types.help_title', default='Asset Types Explained'),
            self.tr('knowledge_assets.v2.types.help_body', default=''),
        )

    def _show_lifecycle_help(self):
        """PART 3: Lifecycle help popup."""
        self._show_help_popup(
            self.tr('knowledge_assets.v2.lifecycle.help_title', default='Asset Lifecycle'),
            self.tr('knowledge_assets.v2.lifecycle.help_body', default=''),
        )

    def _build_ka_lifecycle_indicator(self, parent):
        """PART 3: Show withdrawal and replacement as distinct outcomes."""
        wrap = ttk.Frame(parent, style='Card.TFrame', padding=(8, 6))
        wrap.grid_columnconfigure(2, weight=1)
        ttk.Label(
            wrap,
            text=self.tr('knowledge_assets.v2.lifecycle.title', default='Lifecycle'),
            font=('Segoe UI', 9, 'bold'),
        ).grid(row=0, column=0, sticky='w', padx=(2, 8))
        help_btn = ttk.Button(
            wrap,
            text=self.tr('knowledge_assets.v2.icon.help', default='?'),
            width=2,
            style='Secondary.TButton',
            command=self._show_lifecycle_help,
        )
        help_btn.grid(row=0, column=1, sticky='w', padx=(0, 12))
        stages_frame = ttk.Frame(wrap)
        stages_frame.grid(row=0, column=2, sticky='ew')
        self._ka_lifecycle_stage_labels = []
        for idx, (stage_id, stage_key, _color) in enumerate(KA_LIFECYCLE_STAGES):
            stage_text = self.tr(stage_key, default=stage_id)
            lbl = tk.Label(
                stages_frame,
                text=f'  {stage_text}  ',
                padx=10,
                pady=4,
                font=('Segoe UI', 9),
                bg='#e5e7eb',
                fg='#6b7280',
                relief='flat',
                bd=0,
            )
            lbl.pack(side=tk.LEFT)
            self._ka_lifecycle_stage_labels.append((stage_id, lbl))
            if idx < len(KA_LIFECYCLE_STAGES) - 1:
                ttk.Label(stages_frame, text=' / ' if stage_id == 'Superseded' else ' → ', style='Muted.TLabel').pack(side=tk.LEFT, padx=2)
        return wrap

    def _update_ka_lifecycle_indicator(self, status):
        """Highlight the active lifecycle stage."""
        if not getattr(self, '_ka_lifecycle_stage_labels', None):
            return
        normalized = _normalize_status(status or 'Draft')
        for stage_id, lbl in self._ka_lifecycle_stage_labels:
            try:
                if not bool(lbl.winfo_exists()):
                    continue
            except (tk.TclError, RuntimeError):
                continue
            if stage_id == normalized:
                color = next((c for sid, _k, c in KA_LIFECYCLE_STAGES if sid == stage_id), '#3b82f6')
                try:
                    lbl.configure(bg=color, fg='#ffffff', font=('Segoe UI', 9, 'bold'))
                except tk.TclError:
                    pass
            else:
                try:
                    lbl.configure(bg='#e5e7eb', fg='#6b7280', font=('Segoe UI', 9))
                except tk.TclError:
                    pass

    def _update_ka_next_step_banner(self, asset):
        """PART 4: Render the next-step guidance banner."""
        if not hasattr(self, 'ka_next_step_var'):
            return
        status = _normalize_status((asset or {}).get('status') or 'Draft')
        if status == 'Draft':
            text = self.tr('knowledge_assets.v2.next_step.draft', default="Fill required fields, then click Submit for Review when ready.")
        elif status == 'Under Review':
            validator_name = self._actor_label_for_id((asset or {}).get('validator_actor_id'))
            if validator_name:
                text = self.tr('knowledge_assets.v2.next_step.under_review', default='Awaiting validation by {validator}. You cannot edit during review.', validator=validator_name)
            else:
                text = self.tr('knowledge_assets.v2.next_step.under_review_no_validator', default='Awaiting validation. You cannot edit during review.')
        elif status == 'Published':
            text = self.tr('knowledge_assets.v2.next_step.published', default='This asset is officially active. Click Create New Version to make changes.')
        elif status in ('Retired', 'Superseded'):
            text = self.tr('knowledge_assets.v2.next_step.retired', default='This asset is archived for audit. Read-only.')
        else:
            text = ''
        try:
            self.ka_next_step_var.set(text)
        except tk.TclError:
            pass

    def _actor_label_for_id(self, actor_id):
        if not actor_id:
            return ''
        try:
            for eid, nm, *_ in get_all_employees():
                if eid == actor_id:
                    return nm
        except Exception:
            pass
        return ''

    def _update_prereq_checklist(self, asset):
        """PART 6: Consolidated publish-prerequisite checklist (✓ / ✗ rows, clickable)."""
        if not getattr(self, 'ka_prereq_lines', None):
            return
        owner_id = (asset or {}).get('owner_actor_id')
        validator_id = (asset or {}).get('validator_actor_id')
        effective = (asset or {}).get('effective_date') or self.ka_effective_var.get().strip()
        owner_name = self._actor_label_for_id(owner_id)
        validator_name = self._actor_label_for_id(validator_id)

        ok_color = '#047857'
        miss_color = '#b91c1c'
        ok_bg = '#ecfdf5'
        miss_bg = '#fef2f2'

        def _set_line(code, ok, ok_text, miss_text):
            lbl = self.ka_prereq_lines.get(code)
            if not lbl:
                return
            if ok:
                lbl.configure(text=f'✓ {ok_text}', fg=ok_color, bg=ok_bg)
            else:
                lbl.configure(text=f'✗ {miss_text}', fg=miss_color, bg=miss_bg)

        _set_line(
            'owner', bool(owner_id),
            self.tr('knowledge_assets.v2.prereq.owner_ok', default='Owner assigned ({name})', name=owner_name or '—'),
            self.tr('knowledge_assets.v2.prereq.owner_missing', default='Owner — click here to set'),
        )
        _set_line(
            'validator', bool(validator_id),
            self.tr('knowledge_assets.v2.prereq.validator_ok', default='Validator assigned ({name})', name=validator_name or '—'),
            self.tr('knowledge_assets.v2.prereq.validator_missing', default='Validator — click here to set'),
        )
        _set_line(
            'effective_date', bool(effective),
            self.tr('knowledge_assets.v2.prereq.effective_date_ok', default='Effective Date set ({date})', date=effective or '—'),
            self.tr('knowledge_assets.v2.prereq.effective_date_missing', default='Effective Date — click here to set'),
        )

    def _jump_to_prereq_field(self, code):
        """Navigate to the Governance tab and focus the missing prerequisite field."""
        if not hasattr(self, 'ka_notebook'):
            return
        try:
            self.ka_notebook.select(self.ka_tab_gov)
        except tk.TclError:
            return
        focus_target = {
            'owner': self.ka_owner_cb,
            'validator': self.ka_validator_cb,
            'effective_date': self.ka_btn_date_picker,
        }.get(code)
        if focus_target is not None:
            try:
                focus_target.focus_set()
            except tk.TclError:
                pass

    def _show_ka_restricted_overlay(self, asset):
        """PART 10: Show the 'Access Required' overlay in place of the form."""
        if not hasattr(self, 'ka_restricted_overlay'):
            return
        groups = {gid: name for gid, name in get_access_groups()}
        group_name = groups.get((asset or {}).get('access_group_id'))
        if group_name:
            body = self.tr(
                'knowledge_assets.v2.restricted.body',
                default='Members of the {group} access group can view its content.',
                group=group_name,
            )
        else:
            body = self.tr(
                'knowledge_assets.v2.restricted.body_no_group',
                default='Request access from your administrator to view its content.',
            )
        try:
            self.ka_restricted_overlay_body_var.set(body)
            self.ka_restricted_overlay_title_var.set(self.tr('knowledge_assets.v2.restricted.title', default='Access Required'))
            if hasattr(self, 'ka_notebook'):
                self.ka_notebook.grid_remove()
            self.ka_restricted_overlay.grid(row=2, column=0, sticky='nsew', padx=PADX, pady=PADY)
        except tk.TclError:
            pass

    def _hide_ka_restricted_overlay(self):
        if not hasattr(self, 'ka_restricted_overlay'):
            return
        try:
            self.ka_restricted_overlay.grid_remove()
            if hasattr(self, 'ka_notebook'):
                self.ka_notebook.grid()
        except tk.TclError:
            pass

    def _build_type_chip_filters(self):
        """PART 12: visual chip filters with type counts."""
        if not hasattr(self, 'ka_chip_bar'):
            return
        for child in self.ka_chip_bar.winfo_children():
            child.destroy()
        self._ka_chip_buttons = []
        chip_specs = [('ALL', '', self.tr('knowledge_assets.v2.chip.all', default='All'))]
        for code, icon in (('KA', '📖'), ('ADR', '🎯'), ('SOP', '📋'),
                           ('FAQ', '❓'), ('CHECKLIST', '✅'), ('AAR', '💡')):
            chip_specs.append((code, icon, self.tr(f'model.ka.type.{code}', default=ASSET_TYPE_DISPLAY.get(code, code))))
        for code, icon, label in chip_specs:
            btn = tk.Button(
                self.ka_chip_bar,
                text='',
                relief='flat',
                bd=0,
                padx=8,
                pady=3,
                font=('Segoe UI', 9),
                cursor='hand2',
                command=lambda c=code: self._set_type_chip(c),
            )
            btn._chip_code = code
            btn._chip_icon = icon
            btn._chip_label = label
            btn.pack(side=tk.LEFT, padx=(0, 4), pady=(0, 2))
            self._ka_chip_buttons.append(btn)
        self._refresh_type_chip_labels()

    def _refresh_type_chip_labels(self):
        active_code = _asset_type_to_code(self.ka_type_filter_var.get() or 'All')
        if active_code == 'All':
            active_code = 'ALL'
        for btn in getattr(self, '_ka_chip_buttons', []) or []:
            try:
                if not bool(btn.winfo_exists()):
                    continue
            except (tk.TclError, RuntimeError):
                continue
            count = self._ka_type_counts.get(btn._chip_code, 0)
            text = btn._chip_label if not btn._chip_icon else f'{btn._chip_icon} {btn._chip_label}'
            text = self.tr('knowledge_assets.v2.chip.count', default='{label} ({count})', label=text, count=count)
            try:
                btn.configure(text=text)
            except tk.TclError:
                pass
            style_chip_button(btn, active=(btn._chip_code == active_code))

    def _set_type_chip(self, code):
        if code == 'ALL':
            self.ka_type_filter_var.set('All')
        else:
            self.ka_type_filter_var.set(_asset_type_to_display(code))
        self._refresh_type_chip_labels()

    def _set_ka_filter_preset(self, code):
        """PART 9: Switch the active filter preset."""
        self.ka_preset_var.set(code or 'all')
        self._refresh_ka_preset_chips()
        self.refresh_knowledge_assets_list()

    def _refresh_ka_preset_chips(self):
        """Repaint the preset chip row using the active theme palette."""
        active = self.ka_preset_var.get() if hasattr(self, 'ka_preset_var') else None
        for c, btn in (getattr(self, '_ka_preset_buttons', None) or {}).items():
            try:
                if not bool(btn.winfo_exists()):
                    continue
            except (tk.TclError, RuntimeError):
                continue
            style_chip_button(btn, active=(c == active))

    def _build_horizontal_chip_scroller(self, parent, height=30):
        """A canvas-based row that scrolls horizontally so chips never clip."""
        outer = ttk.Frame(parent)
        outer.grid_columnconfigure(0, weight=1)
        canvas = tk.Canvas(outer, height=height, highlightthickness=0, bd=0)
        canvas.grid(row=0, column=0, sticky='ew')
        sb = ttk.Scrollbar(outer, orient='horizontal', command=canvas.xview)
        canvas.configure(xscrollcommand=sb.set)
        try:
            canvas.configure(bg=parent.winfo_toplevel().cget('bg'))
        except tk.TclError:
            pass
        inner = ttk.Frame(canvas)
        window_id = canvas.create_window((0, 0), window=inner, anchor='nw')

        def _on_inner_configure(_event):
            bbox = canvas.bbox('all')
            if bbox:
                canvas.configure(scrollregion=bbox)
                content_w = bbox[2] - bbox[0]
                visible_w = canvas.winfo_width()
                if content_w <= visible_w:
                    sb.grid_remove()
                else:
                    sb.grid(row=1, column=0, sticky='ew')

        def _on_canvas_configure(event):
            canvas.itemconfigure(window_id, height=event.height)

        def _on_mousewheel(event):
            try:
                canvas.xview_scroll(int(-1 * (event.delta / 120)), 'units')
            except tk.TclError:
                pass

        inner.bind('<Configure>', _on_inner_configure)
        canvas.bind('<Configure>', _on_canvas_configure)
        canvas.bind('<Shift-MouseWheel>', _on_mousewheel)
        return {'outer': outer, 'inner': inner, 'canvas': canvas, 'scrollbar': sb}

    def _compose_advanced_filter_label(self):
        """Format the 'Advanced filters (N)' toggle text based on active filters."""
        active = 0
        if getattr(self, 'ka_status_var', None) and self.ka_status_var.get() not in ('', 'All'):
            active += 1
        if getattr(self, 'ka_class_var', None) and self.ka_class_var.get() not in ('', 'All'):
            active += 1
        if getattr(self, 'ka_process_filter_var', None) and self.ka_process_filter_var.get() not in ('', 'All'):
            active += 1
        chevron = '▾' if getattr(self, '_ka_advanced_visible', False) else '▸'
        if active:
            return self.tr(
                'knowledge_assets.v2.advanced_filters.with_count',
                default='{chev} Advanced filters ({n})',
                chev=chevron, n=active,
            )
        return self.tr(
            'knowledge_assets.v2.advanced_filters.label',
            default='{chev} Advanced filters',
            chev=chevron,
        )

    def _toggle_ka_advanced_filters(self):
        if not hasattr(self, 'ka_advanced_panel'):
            return
        self._ka_advanced_visible = not getattr(self, '_ka_advanced_visible', False)
        if self._ka_advanced_visible:
            self.ka_advanced_panel.grid()
        else:
            self.ka_advanced_panel.grid_remove()
        if hasattr(self, 'ka_advanced_toggle_var'):
            self.ka_advanced_toggle_var.set(self._compose_advanced_filter_label())

    def _on_ka_advanced_filter_changed(self):
        if hasattr(self, 'ka_advanced_toggle_var'):
            self.ka_advanced_toggle_var.set(self._compose_advanced_filter_label())
        self.refresh_knowledge_assets_list()

    def _update_linked_process_indicator(self, process_id):
        """PART 11: Display a clickable 'Linked to: <name>' caption; hide when not linked."""
        if not hasattr(self, 'ka_linked_process_var'):
            return
        wrap = getattr(self, 'ka_linked_process_wrap', None)
        if not process_id:
            self.ka_linked_process_id = None
            try:
                self.ka_linked_process_var.set(self.tr('knowledge_assets.v2.linked_process.none', default='Not linked to any process'))
                self.ka_linked_process_lbl.configure(fg='#9ca3af', cursor='arrow')
                if wrap is not None:
                    wrap.grid_remove()
            except tk.TclError:
                pass
            return
        self.ka_linked_process_id = process_id
        name = get_process_name(process_id) or f'#{process_id}'
        try:
            self.ka_linked_process_var.set(self.tr('knowledge_assets.v2.linked_process.label', default='🔗 Linked to: {name}', name=name))
            self.ka_linked_process_lbl.configure(fg='#0d8f6f', cursor='hand2')
            if wrap is not None:
                wrap.grid()
        except tk.TclError:
            pass

    def _open_linked_process_from_asset(self):
        if not getattr(self, 'ka_linked_process_id', None):
            return
        try:
            self.show_model('Process Form')
        except Exception:
            pass
        loader = getattr(self, 'open_process', None) or getattr(self, 'select_process_in_tree', None)
        if callable(loader):
            try:
                loader(self.ka_linked_process_id)
            except Exception:
                pass

    def _set_action_visible(self, button, visible):
        """PART 13: record desired visibility; call _apply_action_visibility once after."""
        if button is None:
            return
        if not hasattr(self, '_ka_action_visibility'):
            self._ka_action_visibility = {}
        self._ka_action_visibility[button] = bool(visible)

    def _apply_action_visibility(self):
        """Re-pack visible action buttons in canonical order within each grouped row.

        Groups whose buttons are all hidden have their entire row (including the
        section label) collapsed so the user does not see an empty 'Reviewer
        actions' header.
        """
        groups = [
            [getattr(self, 'ka_btn_new', None)],
            [
                getattr(self, 'ka_btn_save', None),
                getattr(self, 'ka_btn_submit', None),
                getattr(self, 'ka_btn_discard', None),
            ],
            [
                getattr(self, 'ka_btn_publish', None),
                getattr(self, 'ka_btn_request_changes', None),
                getattr(self, 'ka_btn_reviewed', None),
            ],
            [
                getattr(self, 'ka_btn_version', None),
                getattr(self, 'ka_btn_retire', None),
                getattr(self, 'ka_btn_dispose', None),
                getattr(self, 'ka_btn_delete', None),
            ],
        ]
        # The first group ("New Asset") has no group-row label; the next three
        # map 1:1 to self._ka_action_group_rows.
        labelled_groups = groups[1:]
        group_rows = getattr(self, '_ka_action_group_rows', [])
        vis = getattr(self, '_ka_action_visibility', {})
        try:
            for group in groups:
                buttons = [b for b in group if b is not None]
                for b in buttons:
                    b.pack_forget()
                first = True
                for b in buttons:
                    if not vis.get(b, True):
                        continue
                    b.pack(side=tk.LEFT, padx=(0 if first else 8, 0), pady=0)
                    first = False
            for row, group in zip(group_rows, labelled_groups):
                buttons = [b for b in group if b is not None]
                any_visible = any(vis.get(b, True) for b in buttons)
                if any_visible:
                    row.grid()
                else:
                    row.grid_remove()
        except tk.TclError:
            pass

    def _open_new_asset_dialog(self):
        """PART 8: Quick vs Wizard chooser dialog."""
        dlg = tk.Toplevel(self)
        dlg.title(self.tr('knowledge_assets.v2.create.dialog_title', default='New Asset'))
        dlg.transient(self)
        dlg.resizable(False, False)
        try:
            dlg.grab_set()
        except tk.TclError:
            pass
        outer = ttk.Frame(dlg, padding=18)
        outer.grid(row=0, column=0)
        ttk.Label(
            outer,
            text=self.tr('knowledge_assets.v2.create.heading', default='How would you like to create this asset?'),
            font=('Segoe UI', 12, 'bold'),
            wraplength=440,
            justify='left',
        ).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 12))

        def _quick():
            dlg.destroy()
            self.new_adr()

        def _wizard():
            dlg.destroy()
            try:
                self.show_model('Capture Wizard')
            except Exception:
                pass

        # Card 1 — Quick.
        card1 = ttk.LabelFrame(outer, text=self.tr('knowledge_assets.v2.create.quick_title', default='Quick New'), padding=12)
        card1.grid(row=1, column=0, sticky='nsew', padx=(0, 8), pady=(0, 8))
        ttk.Label(card1, text=self.tr('knowledge_assets.v2.create.quick_subtitle', default='(for experienced users)'), style='Muted.TLabel').grid(row=0, column=0, sticky='w')
        ttk.Label(card1, text=self.tr('knowledge_assets.v2.create.quick_body', default='Just pick a type and fill in fields directly.'), wraplength=200, justify='left').grid(row=1, column=0, sticky='w', pady=(4, 8))
        ttk.Button(card1, text=self.tr('model.ka.btn.new_asset', default='New Asset'), style='Action.TButton', command=_quick).grid(row=2, column=0, sticky='ew')

        # Card 2 — Wizard.
        card2 = ttk.LabelFrame(outer, text=self.tr('knowledge_assets.v2.create.wizard_title', default='Guided Wizard'), padding=12)
        card2.grid(row=1, column=1, sticky='nsew', padx=(8, 0), pady=(0, 8))
        ttk.Label(card2, text=self.tr('knowledge_assets.v2.create.wizard_subtitle', default='(recommended for first-time users)'), style='Muted.TLabel').grid(row=0, column=0, sticky='w')
        ttk.Label(card2, text=self.tr('knowledge_assets.v2.create.wizard_body', default='Step-by-step prompts walk you through each field with examples and explanations.'), wraplength=220, justify='left').grid(row=1, column=0, sticky='w', pady=(4, 8))
        ttk.Button(card2, text=self.tr('model.ka.btn.new_wizard', default='New (Wizard)'), style='Action.TButton', command=_wizard).grid(row=2, column=0, sticky='ew')

        ttk.Button(outer, text=self.tr('knowledge_assets.v2.create.cancel', default='Cancel'), style='Secondary.TButton', command=dlg.destroy).grid(row=2, column=0, columnspan=2, sticky='e', pady=(8, 0))
        try:
            dlg.update_idletasks()
            x = self.winfo_rootx() + max(20, (self.winfo_width() - dlg.winfo_width()) // 2)
            y = self.winfo_rooty() + max(20, (self.winfo_height() - dlg.winfo_height()) // 3)
            dlg.geometry(f'+{x}+{y}')
        except tk.TclError:
            pass

    def request_asset_changes(self):
        """Reviewer 'Request Changes' action — sends asset back to Draft with a note."""
        if not self.current_asset_id:
            return
        asset = get_knowledge_asset(self.current_asset_id) or {}
        kind = (asset.get('asset_type') or 'ADR').upper()
        allowed, reason = can_request_changes_entity(kind, asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), policy_reason_text(reason, self.tr))
        note = self._prompt_request_changes_note()
        if note is None:
            return
        update_knowledge_asset_status(
            self.current_asset_id, 'Draft', actor_id=self.current_user_actor_id, feedback=note)
        self.refresh_knowledge_assets_list()
        self.open_knowledge_asset(self.current_asset_id)

    def _build_feedback_tab(self, parent):
        """PART 14: improved feedback UX — heading, comment field, summary."""
        for child in parent.winfo_children():
            child.destroy()
        parent.grid_rowconfigure(99, weight=1)
        parent.grid_columnconfigure(0, weight=1)
        self.ka_feedback_heading_var = tk.StringVar(value=self.tr('knowledge_assets.v2.feedback.heading', default='Was this article helpful?'))
        self.ka_feedback_comment_var = tk.StringVar()
        self.ka_feedback_choice_var = tk.StringVar(value='')
        self.ka_feedback_summary_var = tk.StringVar(value='')
        self.ka_feedback_toast_var = tk.StringVar(value='')

        self.ka_feedback_heading_lbl = ttk.Label(parent, textvariable=self.ka_feedback_heading_var, font=('Segoe UI', 11, 'bold'))
        self.ka_feedback_heading_lbl.grid(row=0, column=0, sticky='w', padx=PADX, pady=(PADY, 4))
        btn_row = ttk.Frame(parent)
        btn_row.grid(row=1, column=0, sticky='w', padx=PADX)
        self.ka_btn_helpful = ttk.Button(btn_row, text=self.tr('knowledge_assets.v2.feedback.helpful', default='👍 Yes'), style='Action.TButton', command=lambda: self._select_ka_feedback_choice(True))
        self.ka_btn_not_helpful = ttk.Button(btn_row, text=self.tr('knowledge_assets.v2.feedback.not_helpful', default='👎 No'), style='Secondary.TButton', command=lambda: self._select_ka_feedback_choice(False))
        self.ka_btn_helpful.pack(side=tk.LEFT)
        self.ka_btn_not_helpful.pack(side=tk.LEFT, padx=(8, 0))
        ttk.Label(parent, text=self.tr('knowledge_assets.v2.feedback.comment_label', default='Tell us why (optional):')).grid(row=2, column=0, sticky='w', padx=PADX, pady=(10, 2))
        self.ka_feedback_comment = tk.Text(parent, height=3, wrap='word', relief='solid', borderwidth=1)
        self.ka_feedback_comment.grid(row=3, column=0, sticky='ew', padx=PADX)
        self.ka_btn_submit_feedback = ttk.Button(parent, text=self.tr('knowledge_assets.v2.feedback.submit', default='Submit'), style='Action.TButton', command=self._submit_ka_feedback_v2)
        self.ka_btn_submit_feedback.grid(row=4, column=0, sticky='w', padx=PADX, pady=(8, 0))
        ttk.Label(parent, textvariable=self.ka_feedback_toast_var, foreground='#047857').grid(row=5, column=0, sticky='w', padx=PADX, pady=(8, 4))
        ttk.Separator(parent, orient='horizontal').grid(row=6, column=0, sticky='ew', padx=PADX, pady=(8, 4))
        ttk.Label(parent, textvariable=self.ka_feedback_summary_var, style='Muted.TLabel').grid(row=7, column=0, sticky='w', padx=PADX, pady=(0, PADY))
        self._refresh_feedback_tab({})

    def _refresh_feedback_tab(self, asset):
        """Hide feedback widgets for asset types that don't accept it (PART 14)."""
        if not hasattr(self, 'ka_feedback_heading_lbl'):
            return
        atype = (asset or {}).get('asset_type', 'ADR').upper() if asset else 'ADR'
        applicable = atype == 'KA'
        widgets = (
            self.ka_feedback_heading_lbl,
            self.ka_btn_helpful, self.ka_btn_not_helpful,
            self.ka_feedback_comment,
            self.ka_btn_submit_feedback,
        )
        for w in widgets:
            try:
                if applicable:
                    w.grid() if not isinstance(w, ttk.Button) else None
                    w.pack_info() if hasattr(w, 'pack_info') else None
                # Show by gridding/packing; if not applicable, remove.
            except (tk.TclError, AttributeError):
                pass
        # Grid/un-grid through master since gridded children remain.
        try:
            if applicable:
                self.ka_feedback_heading_lbl.grid()
                self.ka_feedback_comment.grid()
                self.ka_btn_submit_feedback.grid()
            else:
                self.ka_feedback_heading_lbl.grid_remove()
                self.ka_feedback_comment.grid_remove()
                self.ka_btn_submit_feedback.grid_remove()
        except tk.TclError:
            pass
        try:
            if applicable:
                self.ka_btn_helpful.pack(side=tk.LEFT)
                self.ka_btn_not_helpful.pack(side=tk.LEFT, padx=(8, 0))
            else:
                self.ka_btn_helpful.pack_forget()
                self.ka_btn_not_helpful.pack_forget()
        except tk.TclError:
            pass
        # Render summary line.
        if applicable and (asset or {}).get('id'):
            try:
                summary = get_ka_feedback_summary(asset.get('id'))
                self.ka_feedback_summary_var.set(self.tr(
                    'knowledge_assets.v2.feedback.summary',
                    default='👍 {helpful}   👎 {not_helpful}',
                    helpful=summary['helpful'],
                    not_helpful=summary['not_helpful'],
                ))
            except Exception:
                self.ka_feedback_summary_var.set('')
        else:
            self.ka_feedback_summary_var.set('')

    def _select_ka_feedback_choice(self, helpful):
        self.ka_feedback_choice_var.set('1' if helpful else '0')

    def _submit_ka_feedback_v2(self):
        if not self.current_asset_id:
            return
        choice = self.ka_feedback_choice_var.get()
        if choice not in ('0', '1'):
            return messagebox.showinfo(
                self.tr('common.dialog.info_title', default='Info'),
                self.tr('knowledge_assets.v2.feedback.heading', default='Was this article helpful?'),
            )
        notes = ''
        try:
            notes = (self.ka_feedback_comment.get('1.0', 'end') or '').strip()
        except tk.TclError:
            notes = ''
        try:
            insert_ka_feedback(self.current_user_actor_id, self.current_asset_id, getattr(self, 'last_search_query', '') or '', int(choice), notes)
        except TypeError:
            insert_ka_feedback(self.current_user_actor_id, self.current_asset_id, getattr(self, 'last_search_query', '') or '', int(choice))
        try:
            self.ka_feedback_comment.delete('1.0', 'end')
        except tk.TclError:
            pass
        self.ka_feedback_choice_var.set('')
        self.ka_feedback_toast_var.set(self.tr('knowledge_assets.v2.feedback.toast', default='Thanks for your feedback!'))
        self.after(2400, lambda: self.ka_feedback_toast_var.set(''))
        asset = get_knowledge_asset(self.current_asset_id) or {}
        self._refresh_feedback_tab(asset)
