import datetime
import os
import tkinter as tk
import webbrowser
from html import escape as html_escape
from tkinter import filedialog, ttk

import ttkbootstrap as tb

from rendering.widgets import bind_mousewheel
from ui_components.design_system import (
    create_card,
    create_help_button,
    create_info_banner,
    create_page_header,
    create_section_header,
    create_status_badge,
    get_muted_foreground,
    get_theme_color,
)
from ui_components.scrollable_frame import ScrollableFrame
from ui_infra.ui_safe import widget_exists
from ui_shared.tokens import SECTION_GAP, SPACING


LIFECYCLE_STEP_COUNT = 6
ICON_FONT = ('Segoe UI Emoji', 22)
TASK_ICON_FONT = ('Segoe UI Emoji', 18)
CARD_TITLE_FONT = ('Segoe UI', 12, 'bold')
ROLE_BANNER_FONT = ('Segoe UI', 12, 'bold')
ROLE_SUB_HEADING_FONT = ('Segoe UI', 11, 'bold')
ROLE_LINK_FONT = ('Segoe UI', 10, 'underline')
GLOSSARY_TERM_FONT = ('Segoe UI', 10, 'bold')
GLOSSARY_SEE_ALSO_FONT = ('Segoe UI', 9, 'italic')
GLOSSARY_SEE_ALSO_LINK_FONT = ('Segoe UI', 9, 'underline')
GLOSSARY_CATEGORY_FONT = ('Segoe UI', 11, 'bold')
TOC_HEADING_FONT = ('Segoe UI', 10, 'bold')
TOC_LINK_FONT = ('Segoe UI', 10, 'underline')
LAST_UPDATED_FONT = ('Segoe UI', 9, 'italic')
WHATS_NEW_DATE_FONT = ('Segoe UI', 9, 'bold')
WHATS_NEW_HEADING_FONT = ('Segoe UI', 11, 'bold')
COPY_LINK_FONT = ('Segoe UI Emoji', 10)
TOAST_FONT = ('Segoe UI', 9, 'italic')
BODY_WRAPLENGTH = 980
CARD_BODY_WRAPLENGTH = 880
ROLE_BODY_WRAPLENGTH = 860
TASK_BODY_WRAPLENGTH = 820
STATUS_DESC_WRAPLENGTH = 880
GLOSSARY_DEF_WRAPLENGTH = 410
GLOSSARY_CARD_MIN_HEIGHT = 130

SEARCH_HIGHLIGHT_STYLE = 'UserGuideSearchHighlight.TLabel'
SEARCH_HIGHLIGHT_BG = '#fff3a0'
SEARCH_HIGHLIGHT_FG = '#1a1a1a'
SEARCH_CURRENT_BG = '#ffb347'

ROLE_KEYS = {
    'Viewer': 'viewer',
    'Editor': 'editor',
    'Reviewer': 'reviewer',
    'Admin': 'admin',
}

ROLE_BULLET_COUNTS = {
    'viewer': {'can': 4, 'cannot': 3},
    'editor': {'can': 6, 'cannot': 3},
    'reviewer': {'can': 6, 'cannot': 2},
    'admin': {'can': 6, 'cannot': 0},
}

# Number of "Your responsibilities" bullets per role.
ROLE_RESPONSIBILITY_COUNTS = {
    'viewer': 3,
    'editor': 3,
    'reviewer': 3,
    'admin': 4,
}

# Common-task links per role.
# Each entry: (link_key, target_page, target_tab_or_None, optional preset_code)
# ``preset_code`` is consumed only by the Knowledge Assets navigation to
# pre-select a filter preset (e.g. "my_drafts").
ROLE_COMMON_TASKS = {
    'viewer': [
        {'key': 'search', 'page': 'Search', 'tab': None},
        {'key': 'dashboard', 'page': 'Dashboard', 'tab': None},
    ],
    'editor': [
        {'key': 'capture', 'page': 'Capture Wizard', 'tab': None},
        {'key': 'process', 'page': 'Process Wizard', 'tab': None},
        {
            'key': 'drafts',
            'page': 'Knowledge Assets',
            'tab': None,
            'preset': 'my_drafts',
        },
    ],
    'reviewer': [
        {
            'key': 'queue',
            'page': 'Review & Approve',
            'tab': 'Validation Queue',
        },
        {
            'key': 'overdue',
            'page': 'Review & Approve',
            'tab': 'Review Calendar',
        },
    ],
    'admin': [
        {'key': 'team', 'page': 'Administration', 'tab': 'Employees'},
        {
            'key': 'access_groups',
            'page': 'Administration',
            'tab': 'Employees',
        },
        {'key': 'audit', 'page': 'Administration', 'tab': 'Audit Log'},
        {
            'key': 'maturity',
            'page': 'Deployment',
            'tab': 'Maturity Assessment',
        },
        {'key': 'settings', 'page': 'Administration', 'tab': 'Settings'},
    ],
}

# Recent change-log entries for the "What's new" section.
# Each entry is keyed by a stable id used in localization keys.
WHATS_NEW_ENTRIES = [
    {'id': 'maturity_unified', 'date': '2026-05'},
    {'id': 'audit_health', 'date': '2026-05'},
    {'id': 'sharing_feedback', 'date': '2026-05'},
    {'id': 'strategy_redesign', 'date': '2026-05'},
    {'id': 'visualizations_help', 'date': '2026-05'},
    {'id': 'reports_help', 'date': '2026-05'},
    {'id': 'framework_health', 'date': '2026-05'},
    {'id': 'dashboard_role', 'date': '2026-05'},
    {'id': 'fr_localization', 'date': '2026-04'},
    {'id': 'design_system', 'date': '2026-04'},
    {'id': 'sidebar_groups', 'date': '2026-04'},
]

# Glossary cross-references — each term lists 1-3 related term keys.
GLOSSARY_SEE_ALSO = {
    'knowledge_article': ['decision_record', 'standard_procedure', 'lessons_learned'],
    'decision_record': ['knowledge_article', 'decision_governance'],
    'standard_procedure': ['knowledge_article', 'checklist'],
    'faq': ['knowledge_article', 'feedback_entry'],
    'checklist': ['standard_procedure', 'deployment_checklist'],
    'lessons_learned': ['knowledge_article', 'recognition_entry'],
    'owner': ['validator', 'process_owner', 'raci'],
    'validator': ['owner', 'reviewer', 'validation_queue'],
    'reviewer': ['validator', 'editor', 'validation_queue'],
    'editor': ['reviewer', 'owner'],
    'sponsor': ['km_lead', 'process_owner'],
    'km_lead': ['sponsor', 'process_owner', 'repo_admin'],
    'process_owner': ['owner', 'km_lead', 'raci'],
    'repo_admin': ['km_lead', 'audit_log', 'governance_integrity'],
    'public': ['internal', 'confidential', 'restricted'],
    'internal': ['public', 'confidential', 'restricted'],
    'confidential': ['public', 'internal', 'restricted'],
    'restricted': ['public', 'internal', 'confidential'],
    'access_group': ['confidential', 'restricted', 'audit_log'],
    'raci': ['owner', 'process_owner', 'validator'],
    'evidence_pack': ['audit_log', 'kpi', 'maturity_assessment'],
    'kpi': ['evidence_pack', 'maturity_level', 'maturity_assessment'],
    'maturity_level': ['maturity_assessment', 'audit_questionnaire', 'deployment_phase'],
    'validation_queue': ['review_calendar', 'validator', 'periodic_review'],
    'review_calendar': ['validation_queue', 'periodic_review'],
    'periodic_review': ['review_calendar', 'validation_queue'],
    'decision_governance': ['decision_record', 'meeting_governance', 'audit_log'],
    'meeting_governance': ['decision_governance', 'audit_log'],
    'disposal_register': ['audit_log', 'evidence_pack'],
    'audit_log': ['disposal_register', 'evidence_pack', 'governance_integrity'],
    'bookmark': ['acting_as'],
    'acting_as': ['bookmark', 'audit_log'],
    'community_of_practice': ['contribution_routine', 'recognition_entry'],
    'contribution_routine': ['community_of_practice', 'onboarding_item'],
    'onboarding_item': ['contribution_routine', 'community_of_practice'],
    'recognition_entry': ['community_of_practice', 'lessons_learned'],
    'feedback_entry': ['feedback_candidate', 'promoted_feedback'],
    'feedback_candidate': ['feedback_entry', 'promoted_feedback'],
    'promoted_feedback': ['feedback_entry', 'feedback_candidate'],
    'knowledge_audit': [
        'knowledge_health_score',
        'knowledge_map',
        'risk_register',
        'audit_questionnaire',
    ],
    'knowledge_health_score': ['knowledge_audit', 'coverage_gap', 'governance_integrity'],
    'coverage_gap': ['knowledge_audit', 'dependency_risk'],
    'dependency_risk': ['coverage_gap', 'knowledge_map', 'risk_register'],
    'search_supply_gap': ['knowledge_audit', 'coverage_gap'],
    'governance_integrity': ['knowledge_audit', 'audit_log'],
    'knowledge_map': ['knowledge_audit', 'risk_register'],
    'risk_register': ['knowledge_audit', 'knowledge_map', 'dependency_risk'],
    'audit_questionnaire': ['maturity_level', 'maturity_assessment'],
    'deployment_phase': ['deployment_checklist', 'maturity_assessment'],
    'deployment_checklist': ['deployment_phase', 'evidence_pack'],
    'maturity_assessment': [
        'maturity_level',
        'audit_questionnaire',
        'deployment_phase',
    ],
}

TASKS = [
    {
        'key': 'find',
        'icon': '\U0001F50D',
        'steps': 4,
        'roles': {'Viewer', 'Editor', 'Reviewer', 'Admin'},
    },
    {
        'key': 'process',
        'icon': '⚙️',
        'steps': 6,
        'roles': {'Editor', 'Admin'},
    },
    {
        'key': 'capture',
        'icon': '\U0001F4DD',
        'steps': 5,
        'roles': {'Editor', 'Admin'},
        'bullets': {2: 6},
    },
    {
        'key': 'review',
        'icon': '✅',
        'steps': 4,
        'roles': {'Reviewer', 'Admin'},
    },
    {
        'key': 'track',
        'icon': '\U0001F4CA',
        'steps': 4,
        'roles': {'Viewer', 'Editor', 'Reviewer', 'Admin'},
    },
]

STATUS_DEFINITIONS = [
    {'key': 'draft', 'code': 'Draft'},
    {'key': 'under_review', 'code': 'Under Review'},
    {'key': 'published', 'code': 'Published'},
    {'key': 'retired', 'code': 'Retired'},
]

GLOSSARY_CATEGORIES = [
    {
        'key': 'asset_types',
        'items': [
            'knowledge_article',
            'decision_record',
            'standard_procedure',
            'faq',
            'checklist',
            'lessons_learned',
        ],
    },
    {
        'key': 'roles',
        'items': [
            'owner',
            'validator',
            'reviewer',
            'editor',
            'sponsor',
            'km_lead',
            'process_owner',
            'repo_admin',
        ],
    },
    {
        'key': 'classification',
        'items': ['public', 'internal', 'confidential', 'restricted'],
    },
    {
        'key': 'governance',
        'items': [
            'access_group',
            'raci',
            'evidence_pack',
            'kpi',
            'maturity_level',
            'validation_queue',
            'review_calendar',
            'periodic_review',
            'decision_governance',
            'meeting_governance',
            'disposal_register',
            'audit_log',
            'bookmark',
            'acting_as',
        ],
    },
    {
        'key': 'culture',
        'items': [
            'community_of_practice',
            'contribution_routine',
            'onboarding_item',
            'recognition_entry',
            'feedback_entry',
            'feedback_candidate',
            'promoted_feedback',
        ],
    },
    {
        'key': 'audit',
        'items': [
            'knowledge_audit',
            'knowledge_health_score',
            'coverage_gap',
            'dependency_risk',
            'search_supply_gap',
            'governance_integrity',
            'knowledge_map',
            'risk_register',
            'audit_questionnaire',
        ],
    },
    {
        'key': 'deployment',
        'items': [
            'deployment_phase',
            'deployment_checklist',
            'maturity_assessment',
        ],
    },
]

# Order matches the page sections built by refresh_user_guide.
TOC_ENTRIES = [
    'welcome',
    'whats_new',
    'lifecycle',
    'role',
    'quickstart',
    'status',
    'glossary',
    'next',
]

# Stable section ids used in the deep-link clipboard format.
# Format: "processkms://user-guide#<section-id>".
SECTION_LINK_IDS = {
    'welcome': 'welcome',
    'whats_new': 'whats-new',
    'lifecycle': 'knowledge-lifecycle',
    'role': 'your-role',
    'quickstart': 'quick-start',
    'status': 'status-and-lifecycle',
    'glossary': 'glossary',
    'next': 'where-to-go-next',
}


class UserGuidePageMixin:
    def _guide(self, key, default=None, **kwargs):
        return self.tr(f'user_guide.v2.{key}', default=default, **kwargs)

    def _build_user_guide_page(self, frm):
        # Layout rows:
        #   0 — page header + page-level "?" help button
        #   1 — search bar
        #   2 — Table of Contents (sticky: outside the scrollable area)
        #   3 — scrollable content (sections + last updated footer)
        frm.grid_rowconfigure(3, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        self._ensure_user_guide_styles()

        # ---- page header + Export PDF button + page-level "?" ----
        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        page_header = create_page_header(
            header_row,
            title_key='user_guide.v2.title',
            subtitle_key='user_guide.v2.subtitle',
            tr_func=self.tr,
        )
        page_header.grid(row=0, column=0, sticky='ew')

        export_btn = ttk.Button(
            header_row,
            text=self._guide('export.button', default='Export PDF'),
            command=self._user_guide_export,
        )
        export_btn.grid(row=0, column=1, sticky='ne', padx=(0, 6), pady=8)

        create_help_button(
            header_row,
            on_click=self._show_user_guide_page_help,
        ).grid(row=0, column=2, sticky='ne', padx=(0, 12), pady=8)

        # ---- search bar (sticky above scroll) ----
        search_bar = self._build_user_guide_search_bar(frm)
        search_bar.grid(
            row=1,
            column=0,
            sticky='ew',
            padx=SPACING['lg'],
            pady=(SPACING['md'], 0),
        )

        # ---- Table of Contents (sticky above scroll) ----
        toc = self._build_user_guide_toc(frm)
        toc.grid(
            row=2,
            column=0,
            sticky='ew',
            padx=SPACING['lg'],
            pady=(SPACING['xs'], SPACING['sm']),
        )

        # ---- scrollable content ----
        scroll = ScrollableFrame(frm)
        scroll.grid(row=3, column=0, sticky='nsew')
        scroll.content.grid_columnconfigure(0, weight=1)
        bind_mousewheel(scroll, scroll.canvas)
        bind_mousewheel(scroll.content, scroll.canvas)

        self.user_guide_scroll = scroll
        body = ttk.Frame(
            scroll.content,
            padding=(SPACING['lg'], SPACING['lg'], SPACING['lg'], SPACING['xl']),
        )
        body.grid(row=0, column=0, sticky='nsew')
        body.grid_columnconfigure(0, weight=1)
        self.user_guide_body = body

        self.user_guide_sections = ttk.Frame(body)
        self.user_guide_sections.grid(row=0, column=0, sticky='nsew')
        self.user_guide_sections.grid_columnconfigure(0, weight=1)

        self.refresh_user_guide()

    # ------------------------------------------------------------------
    # Search bar + Table of Contents (sticky elements)
    # ------------------------------------------------------------------
    def _ensure_user_guide_styles(self):
        try:
            style = ttk.Style()
            style.configure(
                SEARCH_HIGHLIGHT_STYLE,
                background=SEARCH_HIGHLIGHT_BG,
                foreground=SEARCH_HIGHLIGHT_FG,
            )
            style.configure(
                'UserGuideSearchCurrent.TLabel',
                background=SEARCH_CURRENT_BG,
                foreground=SEARCH_HIGHLIGHT_FG,
            )
        except Exception:
            pass

    def _build_user_guide_search_bar(self, parent):
        bar = ttk.Frame(parent)
        bar.grid_columnconfigure(1, weight=1)

        if not hasattr(self, '_user_guide_search_query'):
            self._user_guide_search_query = tk.StringVar()
        self._user_guide_search_query.set('')

        ttk.Label(
            bar,
            text='\U0001F50D',
            font=('Segoe UI Emoji', 11),
        ).grid(row=0, column=0, sticky='w', padx=(0, SPACING['xs']))

        entry = ttk.Entry(
            bar,
            textvariable=self._user_guide_search_query,
            width=40,
        )
        entry.grid(row=0, column=1, sticky='ew', padx=(0, SPACING['xs']))
        self._user_guide_search_entry = entry
        self._install_user_guide_search_placeholder(entry)

        clear_btn = ttk.Button(
            bar,
            text='✕',
            width=2,
            command=self._user_guide_search_clear,
        )
        clear_btn.grid(row=0, column=2, sticky='w', padx=(0, SPACING['sm']))

        prev_btn = ttk.Button(
            bar,
            text='▲',
            width=3,
            command=self._user_guide_search_prev,
        )
        prev_btn.grid(row=0, column=3, sticky='w', padx=(0, 2))
        self._user_guide_search_prev_btn = prev_btn

        next_btn = ttk.Button(
            bar,
            text='▼',
            width=3,
            command=self._user_guide_search_next,
        )
        next_btn.grid(row=0, column=4, sticky='w', padx=(0, SPACING['sm']))
        self._user_guide_search_next_btn = next_btn

        count_label = ttk.Label(
            bar,
            text='',
            foreground=get_muted_foreground(),
        )
        count_label.grid(row=0, column=5, sticky='w')
        self._user_guide_search_count_label = count_label

        self._user_guide_search_query.trace_add(
            'write', self._on_user_guide_search_change
        )
        self._update_user_guide_match_buttons()
        return bar

    def _install_user_guide_search_placeholder(self, entry):
        placeholder = self._guide(
            'search.placeholder', default='Search the User Guide...'
        )
        muted = get_muted_foreground()
        try:
            default_fg = ttk.Style().lookup('TEntry', 'foreground') or get_theme_color('fg')
        except Exception:
            default_fg = get_theme_color('fg')

        entry._placeholder_text = placeholder
        entry._placeholder_active = False
        entry._default_fg = default_fg
        entry._muted_fg = muted

        def show_placeholder():
            if self._user_guide_search_query.get():
                return
            entry._placeholder_active = True
            try:
                entry.configure(foreground=muted)
            except Exception:
                pass
            entry.delete(0, 'end')
            entry.insert(0, placeholder)

        def clear_placeholder():
            if not entry._placeholder_active:
                return
            entry._placeholder_active = False
            entry.delete(0, 'end')
            try:
                entry.configure(foreground=default_fg)
            except Exception:
                pass

        def on_focus_in(_event=None):
            clear_placeholder()

        def on_focus_out(_event=None):
            if not self._user_guide_search_query.get():
                show_placeholder()

        entry.bind('<FocusIn>', on_focus_in, add='+')
        entry.bind('<FocusOut>', on_focus_out, add='+')
        show_placeholder()

    def _build_user_guide_toc(self, parent):
        wrap = ttk.Frame(parent)
        wrap.grid_columnconfigure(0, weight=1)

        ttk.Label(
            wrap,
            text=self._guide('toc.heading', default='On this page'),
            font=TOC_HEADING_FONT,
        ).grid(row=0, column=0, sticky='w', pady=(0, 2))

        links_row = ttk.Frame(wrap)
        links_row.grid(row=1, column=0, sticky='ew')

        accent = get_theme_color('primary', '#0d6efd')
        for idx, key in enumerate(TOC_ENTRIES):
            if idx > 0:
                ttk.Label(
                    links_row,
                    text=' • ',
                    foreground=get_muted_foreground(),
                ).grid(row=0, column=idx * 2 - 1, sticky='w')
            label = tk.Label(
                links_row,
                text=self._guide(f'toc.{key}', default=key.title()),
                font=TOC_LINK_FONT,
                fg=accent,
                cursor='hand2',
                bd=0,
                highlightthickness=0,
            )
            try:
                label.configure(bg=get_theme_color('bg'))
            except Exception:
                pass
            label.grid(row=0, column=idx * 2, sticky='w')
            label.bind('<Button-1>', lambda _e, k=key: self._scroll_to_user_guide_section(k))
        return wrap

    # ------------------------------------------------------------------
    # Section build helpers
    # ------------------------------------------------------------------
    def refresh_user_guide(self):
        sections = getattr(self, 'user_guide_sections', None)
        if not widget_exists(sections):
            return
        for child in sections.winfo_children():
            child.destroy()

        # Reset registries and search state.
        self._user_guide_section_anchors = {}
        self._user_guide_search_index = []
        self._user_guide_search_matches = []
        self._user_guide_search_match_index = -1
        self._ensure_user_guide_styles()

        row = 0
        row = self._build_welcome_section(row)
        row = self._build_whats_new_section(row)
        row = self._build_lifecycle_section(row)
        row = self._build_role_section(row)
        row = self._build_quickstart_section(row)
        row = self._build_status_section(row)
        row = self._build_glossary_section(row)
        row = self._build_next_section(row)
        row = self._build_last_updated_footer(row)

        # Re-apply the active query so highlighting survives a refresh.
        if hasattr(self, '_user_guide_search_query'):
            query = self._user_guide_search_query.get()
            placeholder = getattr(
                self._user_guide_search_entry, '_placeholder_text', None
            ) if hasattr(self, '_user_guide_search_entry') else None
            if query and query != placeholder:
                self._on_user_guide_search_change()
            else:
                self._update_user_guide_match_count(0, 0)
                self._update_user_guide_match_buttons()

    def _register_user_guide_section(self, key, section_frame):
        self._user_guide_section_anchors[key] = section_frame
        for widget in self._iter_user_guide_labels(section_frame):
            try:
                text = widget.cget('text')
            except Exception:
                text = ''
            if text:
                self._user_guide_search_index.append(
                    {
                        'section': key,
                        'widget': widget,
                        'text': text,
                    }
                )

    def _iter_user_guide_labels(self, parent):
        try:
            children = parent.winfo_children()
        except Exception:
            return
        for child in children:
            if isinstance(child, (ttk.Label, tk.Label)):
                yield child
            yield from self._iter_user_guide_labels(child)

    def _build_section_header_row(self, parent, section_key, title_key):
        """Section header + small "Copy link" 🔗 button (right-aligned)."""
        wrap = ttk.Frame(parent)
        wrap.grid_columnconfigure(0, weight=1)

        header = create_section_header(
            wrap,
            title_key=title_key,
            tr_func=self.tr,
        )
        header.grid(row=0, column=0, sticky='ew')

        copy_btn = tk.Label(
            wrap,
            text='\U0001F517',
            font=COPY_LINK_FONT,
            cursor='hand2',
            bd=0,
            highlightthickness=0,
        )
        try:
            copy_btn.configure(bg=get_theme_color('bg'))
            copy_btn.configure(fg=get_muted_foreground())
        except Exception:
            pass
        copy_btn.grid(row=0, column=1, sticky='ne', padx=(SPACING['sm'], 0))
        copy_btn.bind(
            '<Button-1>',
            lambda _e, k=section_key: self._copy_user_guide_section_link(k),
        )
        try:
            tooltip_text = self._guide(
                'copy_link.button', default='Copy section link'
            )
            self._attach_user_guide_tooltip(copy_btn, tooltip_text)
        except Exception:
            pass
        return wrap

    def _attach_user_guide_tooltip(self, widget, text):
        """Lightweight hover tooltip for a single widget."""
        tooltip_state = {'window': None}

        def show(_event=None):
            if tooltip_state['window'] is not None:
                return
            try:
                x = widget.winfo_rootx() + 16
                y = widget.winfo_rooty() + widget.winfo_height() + 4
                tw = tk.Toplevel(widget)
                tw.wm_overrideredirect(True)
                tw.wm_geometry(f'+{x}+{y}')
                tk.Label(
                    tw,
                    text=text,
                    background='#333333',
                    foreground='#ffffff',
                    font=('Segoe UI', 9),
                    padx=6,
                    pady=2,
                ).pack()
                tooltip_state['window'] = tw
            except Exception:
                tooltip_state['window'] = None

        def hide(_event=None):
            tw = tooltip_state['window']
            if tw is not None:
                try:
                    tw.destroy()
                except Exception:
                    pass
                tooltip_state['window'] = None

        widget.bind('<Enter>', show, add='+')
        widget.bind('<Leave>', hide, add='+')

    def _build_why_matter_callout(self, parent, key_prefix):
        """Render a small info-banner-style "Why does this matter?" callout.

        ``key_prefix`` is the localization key prefix, e.g. ``"why_matter.welcome"``.
        Looks up ``user_guide.v2.<prefix>.title`` and ``...body``.
        """
        title = self._guide(
            f'{key_prefix}.title', default='Why does this matter?'
        )
        body = self._guide(f'{key_prefix}.body', default='')

        frame = tb.Frame(parent, bootstyle='info', padding=(12, 8))
        frame.grid_columnconfigure(0, weight=1)

        tb.Label(
            frame,
            text=f'ℹ  {title}',
            bootstyle='inverse-info',
            font=('Segoe UI', 10, 'bold'),
        ).grid(row=0, column=0, sticky='w')
        body_lbl = tb.Label(
            frame,
            text=body,
            bootstyle='inverse-info',
            font=('Segoe UI', 10),
            wraplength=BODY_WRAPLENGTH,
            justify='left',
        )
        body_lbl.grid(row=1, column=0, sticky='w', pady=(2, 0))
        return frame

    def _build_welcome_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        header = self._build_section_header_row(
            section, 'welcome', 'user_guide.v2.welcome.title'
        )
        header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['md']))

        card = ttk.Frame(
            section,
            style='Card.TFrame',
            padding=(SPACING['lg'], SPACING['lg']),
        )
        card.grid(row=1, column=0, sticky='ew', pady=(0, SPACING['sm']))
        card.grid_columnconfigure(0, weight=1)
        for idx in range(1, 4):
            text = self._guide(f'welcome.p{idx}', default='')
            ttk.Label(
                card,
                text=text,
                wraplength=BODY_WRAPLENGTH,
                justify='left',
            ).grid(
                row=idx - 1,
                column=0,
                sticky='w',
                pady=(0, SPACING['sm'] if idx < 3 else 0),
            )

        callout = self._build_why_matter_callout(section, 'why_matter.welcome')
        callout.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))

        self._register_user_guide_section('welcome', section)
        return row + 1

    def _build_lifecycle_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        header = self._build_section_header_row(
            section, 'lifecycle', 'user_guide.v2.lifecycle.title'
        )
        header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['md']))

        ttk.Label(
            section,
            text=self._guide('lifecycle.intro', default=''),
            wraplength=BODY_WRAPLENGTH,
            justify='left',
        ).grid(row=1, column=0, sticky='w', pady=(0, SPACING['md']))

        cards = ttk.Frame(section)
        cards.grid(row=2, column=0, sticky='ew', pady=(0, SPACING['sm']))
        cards.grid_columnconfigure(0, weight=1)
        for step in range(1, LIFECYCLE_STEP_COUNT + 1):
            self._build_lifecycle_card(cards, step)

        callout = self._build_why_matter_callout(section, 'why_matter.lifecycle')
        callout.grid(row=3, column=0, sticky='ew', pady=(0, SECTION_GAP))

        self._register_user_guide_section('lifecycle', section)
        return row + 1

    def _build_lifecycle_card(self, parent, step):
        card = ttk.Frame(
            parent,
            style='Card.TFrame',
            padding=(SPACING['md'], SPACING['md']),
        )
        card.grid(row=step - 1, column=0, sticky='ew', pady=(0, SPACING['sm']))
        card.grid_columnconfigure(1, weight=1)

        icon = self._guide(f'lifecycle.step.{step}.icon', default='')
        name = self._guide(f'lifecycle.step.{step}.name', default='')
        desc = self._guide(f'lifecycle.step.{step}.desc', default='')

        ttk.Label(card, text=icon, font=ICON_FONT).grid(
            row=0,
            column=0,
            rowspan=2,
            sticky='nw',
            padx=(0, SPACING['md']),
        )
        ttk.Label(card, text=name, style='CardTitle.TLabel').grid(
            row=0, column=1, sticky='w'
        )
        ttk.Label(
            card,
            text=desc,
            wraplength=CARD_BODY_WRAPLENGTH,
            justify='left',
        ).grid(row=1, column=1, sticky='w', pady=(SPACING['xs'], 0))

    def _resolve_current_role(self):
        getter = getattr(self, '_current_user_role', None)
        if callable(getter):
            try:
                role = getter()
            except Exception:
                role = None
        else:
            role = getattr(self, 'current_user_role', None)
        if role in ROLE_KEYS:
            return role
        return 'Viewer'

    def _build_role_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        header = self._build_section_header_row(
            section, 'role', 'user_guide.v2.role.title'
        )
        header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['md']))

        role = self._resolve_current_role()
        role_key = ROLE_KEYS[role]

        banner = create_info_banner(
            section,
            message_key=f'user_guide.v2.role.{role_key}.banner',
            level='info',
            tr_func=self.tr,
        )
        banner.grid(row=1, column=0, sticky='ew', pady=(0, SPACING['sm']))

        card = ttk.Frame(
            section,
            style='Card.TFrame',
            padding=(SPACING['lg'], SPACING['lg']),
        )
        card.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))
        card.grid_columnconfigure(0, weight=1)

        inner_row = 0

        # ---- Your access ----
        ttk.Label(
            card,
            text=self._guide('role.your_access', default='Your access'),
            font=ROLE_SUB_HEADING_FONT,
        ).grid(row=inner_row, column=0, sticky='w', pady=(0, SPACING['xs']))
        inner_row += 1

        ttk.Label(
            card,
            text=self._guide(f'role.{role_key}.can_title', default=''),
            font=CARD_TITLE_FONT,
        ).grid(row=inner_row, column=0, sticky='w', pady=(0, SPACING['xs']))
        inner_row += 1

        counts = ROLE_BULLET_COUNTS[role_key]
        for idx in range(1, counts['can'] + 1):
            ttk.Label(
                card,
                text=self._guide(f'role.{role_key}.can.{idx}', default=''),
                wraplength=ROLE_BODY_WRAPLENGTH,
                justify='left',
            ).grid(row=inner_row, column=0, sticky='w', pady=(0, SPACING['xs']))
            inner_row += 1

        if counts['cannot'] > 0:
            ttk.Label(
                card,
                text=self._guide(f'role.{role_key}.cannot_title', default=''),
                font=CARD_TITLE_FONT,
            ).grid(
                row=inner_row,
                column=0,
                sticky='w',
                pady=(SPACING['md'], SPACING['xs']),
            )
            inner_row += 1
            for idx in range(1, counts['cannot'] + 1):
                ttk.Label(
                    card,
                    text=self._guide(f'role.{role_key}.cannot.{idx}', default=''),
                    wraplength=ROLE_BODY_WRAPLENGTH,
                    justify='left',
                ).grid(
                    row=inner_row,
                    column=0,
                    sticky='w',
                    pady=(0, SPACING['xs']),
                )
                inner_row += 1

        # ---- Your responsibilities ----
        ttk.Label(
            card,
            text=self._guide(
                'role.your_responsibilities', default='Your responsibilities'
            ),
            font=ROLE_SUB_HEADING_FONT,
        ).grid(
            row=inner_row,
            column=0,
            sticky='w',
            pady=(SPACING['md'], SPACING['xs']),
        )
        inner_row += 1
        resp_count = ROLE_RESPONSIBILITY_COUNTS.get(role_key, 0)
        for idx in range(1, resp_count + 1):
            ttk.Label(
                card,
                text=self._guide(
                    f'role.{role_key}.responsibility.{idx}', default=''
                ),
                wraplength=ROLE_BODY_WRAPLENGTH,
                justify='left',
            ).grid(row=inner_row, column=0, sticky='w', pady=(0, SPACING['xs']))
            inner_row += 1

        # ---- Common tasks ----
        ttk.Label(
            card,
            text=self._guide('role.common_tasks', default='Common tasks'),
            font=ROLE_SUB_HEADING_FONT,
        ).grid(
            row=inner_row,
            column=0,
            sticky='w',
            pady=(SPACING['md'], SPACING['xs']),
        )
        inner_row += 1
        for task in ROLE_COMMON_TASKS.get(role_key, []):
            link = self._make_role_task_link(card, role_key, task)
            link.grid(row=inner_row, column=0, sticky='w', pady=(0, SPACING['xs']))
            inner_row += 1

        # ---- Best place to start (legacy "start" hint) ----
        ttk.Label(
            card,
            text=self._guide(f'role.{role_key}.start', default=''),
            wraplength=ROLE_BODY_WRAPLENGTH,
            justify='left',
            font=('Segoe UI', 10, 'italic'),
        ).grid(
            row=inner_row,
            column=0,
            sticky='w',
            pady=(SPACING['md'], 0),
        )

        self._register_user_guide_section('role', section)
        return row + 1

    def _make_role_task_link(self, parent, role_key, task):
        """Render a single common-task link with arrow icon → label."""
        accent = get_theme_color('primary', '#0d6efd')
        label_text = '→  ' + self._guide(
            f'role.{role_key}.task.{task["key"]}', default=''
        )
        link = tk.Label(
            parent,
            text=label_text,
            font=ROLE_LINK_FONT,
            fg=accent,
            cursor='hand2',
            bd=0,
            highlightthickness=0,
        )
        try:
            link.configure(bg=get_theme_color('bg'))
        except Exception:
            pass

        def _navigate(_event=None, t=task):
            self._navigate_user_guide_task(t)

        link.bind('<Button-1>', _navigate)
        return link

    def _navigate_user_guide_task(self, task):
        """Navigate to the page (and optional tab/preset) for a role task link."""
        page = task.get('page')
        tab = task.get('tab')
        preset = task.get('preset')
        if not page:
            return
        navigated = False
        navigator = getattr(self, '_navigate_to_target', None)
        if callable(navigator):
            try:
                navigator(page, tab)
                navigated = True
            except Exception:
                navigated = False
        if not navigated:
            show = getattr(self, 'show_page', None)
            if callable(show):
                try:
                    show(page)
                    navigated = True
                except Exception:
                    pass
        if not navigated:
            return
        if preset == 'my_drafts':
            setter = getattr(self, '_set_ka_filter_preset', None)
            if callable(setter):
                try:
                    self.after(120, lambda: setter('my_drafts'))
                except Exception:
                    try:
                        setter('my_drafts')
                    except Exception:
                        pass

    def _build_quickstart_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        header = self._build_section_header_row(
            section, 'quickstart', 'user_guide.v2.quickstart.title'
        )
        header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['md']))

        cards = ttk.Frame(section)
        cards.grid(row=1, column=0, sticky='ew', pady=(0, SPACING['sm']))
        cards.grid_columnconfigure(0, weight=1)

        role = self._resolve_current_role()
        position = 0
        for task in TASKS:
            if role not in task['roles']:
                continue
            self._build_task_card(cards, task, position)
            position += 1

        callout = self._build_why_matter_callout(
            section, 'why_matter.quick_start'
        )
        callout.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))

        self._register_user_guide_section('quickstart', section)
        return row + 1

    def _build_task_card(self, parent, task, position):
        card = create_card(parent)
        card.grid(row=position, column=0, sticky='ew', pady=(0, SPACING['sm']))
        card.grid_columnconfigure(1, weight=1)

        ttk.Label(card, text=task['icon'], font=TASK_ICON_FONT).grid(
            row=0,
            column=0,
            rowspan=2,
            sticky='nw',
            padx=(0, SPACING['md']),
        )
        ttk.Label(
            card,
            text=self._guide(f'quickstart.task.{task["key"]}.title', default=''),
            font=CARD_TITLE_FONT,
        ).grid(row=0, column=1, sticky='w', pady=(0, SPACING['xs']))

        steps_frame = ttk.Frame(card)
        steps_frame.grid(row=1, column=1, sticky='ew')
        steps_frame.grid_columnconfigure(0, weight=1)

        bullets = task.get('bullets', {})
        inner_row = 0
        for step in range(1, task['steps'] + 1):
            ttk.Label(
                steps_frame,
                text=self._guide(
                    f'quickstart.task.{task["key"]}.step.{step}',
                    default='',
                ),
                wraplength=TASK_BODY_WRAPLENGTH,
                justify='left',
            ).grid(row=inner_row, column=0, sticky='w', pady=(0, SPACING['xs']))
            inner_row += 1

            if step in bullets:
                for bullet_idx in range(1, bullets[step] + 1):
                    ttk.Label(
                        steps_frame,
                        text=self._guide(
                            f'quickstart.task.{task["key"]}.step.{step}.bullet.{bullet_idx}',
                            default='',
                        ),
                        wraplength=TASK_BODY_WRAPLENGTH - 30,
                        justify='left',
                    ).grid(
                        row=inner_row,
                        column=0,
                        sticky='w',
                        padx=(SPACING['lg'], 0),
                        pady=(0, SPACING['xs']),
                    )
                    inner_row += 1

    def _apply_banner_wrap(self, banner, wraplength=BODY_WRAPLENGTH):
        for child in banner.winfo_children():
            try:
                child.configure(wraplength=wraplength, justify='left')
            except Exception:
                pass

    def _build_status_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        header = self._build_section_header_row(
            section, 'status', 'user_guide.v2.status.title'
        )
        header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['md']))

        ttk.Label(
            section,
            text=self._guide('status.intro', default=''),
            wraplength=BODY_WRAPLENGTH,
            justify='left',
        ).grid(row=1, column=0, sticky='w', pady=(0, SPACING['md']))

        cards = ttk.Frame(section)
        cards.grid(row=2, column=0, sticky='ew', pady=(0, SPACING['md']))
        cards.grid_columnconfigure(0, weight=1)
        for idx, status in enumerate(STATUS_DEFINITIONS):
            self._build_status_card(cards, status, idx)

        banner = create_info_banner(
            section,
            message_key='user_guide.v2.status.banner',
            level='info',
            tr_func=self.tr,
        )
        banner.grid(row=3, column=0, sticky='ew', pady=(0, SECTION_GAP))
        self._apply_banner_wrap(banner)

        self._register_user_guide_section('status', section)
        return row + 1

    def _build_status_card(self, parent, status, position):
        card = ttk.Frame(
            parent,
            style='Card.TFrame',
            padding=(SPACING['md'], SPACING['md']),
        )
        card.grid(row=position, column=0, sticky='ew', pady=(0, SPACING['sm']))
        card.grid_columnconfigure(1, weight=1)

        badge_holder = ttk.Frame(card)
        badge_holder.grid(row=0, column=0, sticky='nw', padx=(0, SPACING['md']))
        badge = create_status_badge(badge_holder, status['code'], tr_func=self.tr_status)
        badge.pack(side='left')

        ttk.Label(
            card,
            text=self._guide(f'status.{status["key"]}.name', default=''),
            font=CARD_TITLE_FONT,
        ).grid(row=0, column=1, sticky='w')
        ttk.Label(
            card,
            text=self._guide(f'status.{status["key"]}.desc', default=''),
            wraplength=STATUS_DESC_WRAPLENGTH,
            justify='left',
        ).grid(row=1, column=1, sticky='w', pady=(SPACING['xs'], 0))

    def _build_glossary_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        header = self._build_section_header_row(
            section, 'glossary', 'user_guide.v2.glossary.title'
        )
        header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['md']))

        ttk.Label(
            section,
            text=self._guide('glossary.intro', default=''),
            wraplength=BODY_WRAPLENGTH,
            justify='left',
        ).grid(row=1, column=0, sticky='w', pady=(0, SPACING['md']))

        container = ttk.Frame(section)
        container.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))
        container.grid_columnconfigure(0, weight=1)

        # Reset the per-term anchor map so cross-references can scroll to
        # cards rebuilt by this refresh.
        self._user_guide_glossary_anchors = {}

        container_row = 0
        for category in GLOSSARY_CATEGORIES:
            ttk.Label(
                container,
                text=self._guide(
                    f'glossary.cat.{category["key"]}.title', default=''
                ),
                font=GLOSSARY_CATEGORY_FONT,
            ).grid(
                row=container_row,
                column=0,
                sticky='w',
                pady=(SPACING['sm'], SPACING['xs']),
            )
            container_row += 1

            grid = ttk.Frame(container)
            grid.grid(row=container_row, column=0, sticky='ew')
            grid.grid_columnconfigure(0, weight=1, uniform='glossary_col')
            grid.grid_columnconfigure(1, weight=1, uniform='glossary_col')
            for i, term_key in enumerate(category['items']):
                self._build_glossary_card(grid, term_key, i // 2, i % 2)
            container_row += 1

        self._register_user_guide_section('glossary', section)
        return row + 1

    def _build_glossary_card(self, parent, term_key, grid_row, grid_col):
        # Outer holder enforces a minimum card height so all cards in the
        # same row visually align even when definition text wraps to fewer
        # lines.
        holder = ttk.Frame(parent)
        pad_left = 0 if grid_col == 0 else SPACING['xs']
        pad_right = SPACING['xs'] if grid_col == 0 else 0
        holder.grid(
            row=grid_row,
            column=grid_col,
            sticky='nsew',
            padx=(pad_left, pad_right),
            pady=(0, SPACING['xs']),
        )
        holder.grid_columnconfigure(0, weight=1)
        holder.grid_rowconfigure(0, weight=1, minsize=GLOSSARY_CARD_MIN_HEIGHT)

        card = ttk.Frame(
            holder,
            style='Card.TFrame',
            padding=(SPACING['md'], SPACING['sm']),
        )
        card.grid(row=0, column=0, sticky='nsew')
        card.grid_columnconfigure(0, weight=1)

        ttk.Label(
            card,
            text=self._guide(f'glossary.term.{term_key}.name', default=''),
            font=GLOSSARY_TERM_FONT,
        ).grid(row=0, column=0, sticky='w')
        ttk.Label(
            card,
            text=self._guide(f'glossary.term.{term_key}.def', default=''),
            wraplength=GLOSSARY_DEF_WRAPLENGTH,
            justify='left',
        ).grid(row=1, column=0, sticky='w', pady=(SPACING['xs'], 0))

        # Track the card so "See also" links can scroll to it.
        if not hasattr(self, '_user_guide_glossary_anchors'):
            self._user_guide_glossary_anchors = {}
        self._user_guide_glossary_anchors[term_key] = card

        related = GLOSSARY_SEE_ALSO.get(term_key, [])
        if related:
            see_also_row = ttk.Frame(card)
            see_also_row.grid(
                row=2,
                column=0,
                sticky='w',
                pady=(SPACING['xs'], 0),
            )
            label_text = self._guide('glossary.see_also', default='See also:')
            ttk.Label(
                see_also_row,
                text=label_text,
                font=GLOSSARY_SEE_ALSO_FONT,
                foreground=get_muted_foreground(),
            ).grid(row=0, column=0, sticky='w', padx=(0, SPACING['xs']))

            accent = get_theme_color('primary', '#0d6efd')
            for col_idx, related_key in enumerate(related):
                if col_idx > 0:
                    ttk.Label(
                        see_also_row,
                        text=', ',
                        foreground=get_muted_foreground(),
                        font=GLOSSARY_SEE_ALSO_FONT,
                    ).grid(row=0, column=col_idx * 2, sticky='w')
                related_name = self._guide(
                    f'glossary.term.{related_key}.name',
                    default=related_key.replace('_', ' ').title(),
                )
                link = tk.Label(
                    see_also_row,
                    text=related_name,
                    font=GLOSSARY_SEE_ALSO_LINK_FONT,
                    fg=accent,
                    cursor='hand2',
                    bd=0,
                    highlightthickness=0,
                )
                try:
                    link.configure(bg=get_theme_color('bg'))
                except Exception:
                    pass
                link.grid(row=0, column=col_idx * 2 + 1, sticky='w')
                link.bind(
                    '<Button-1>',
                    lambda _e, k=related_key: self._scroll_to_glossary_term(k),
                )

    def _build_next_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        header = self._build_section_header_row(
            section, 'next', 'user_guide.v2.next.title'
        )
        header.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['md']))

        role = self._resolve_current_role()
        role_key = ROLE_KEYS[role]

        banner = create_info_banner(
            section,
            message_key=f'user_guide.v2.next.{role_key}.try',
            level='info',
            tr_func=self.tr,
        )
        banner.grid(row=1, column=0, sticky='ew', pady=(0, SPACING['md']))
        self._apply_banner_wrap(banner)

        card = ttk.Frame(
            section,
            style='Card.TFrame',
            padding=(SPACING['lg'], SPACING['lg']),
        )
        card.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))
        card.grid_columnconfigure(0, weight=1)
        ttk.Label(
            card,
            text=self._guide('next.advice', default=''),
            wraplength=BODY_WRAPLENGTH,
            justify='left',
        ).grid(row=0, column=0, sticky='w')

        self._register_user_guide_section('next', section)
        return row + 1

    def _build_last_updated_footer(self, row):
        date = self._guide('last_updated_date', default='')
        label_text = self._guide('last_updated', default='Last updated:')
        if date:
            text = f"{label_text} {date}"
        else:
            text = label_text
        ttk.Label(
            self.user_guide_sections,
            text=text,
            font=LAST_UPDATED_FONT,
            foreground=get_muted_foreground(),
        ).grid(row=row, column=0, sticky='w', pady=(SPACING['md'], 0))
        return row + 1

    # ------------------------------------------------------------------
    # "What's new" collapsible section
    # ------------------------------------------------------------------
    def _build_whats_new_section(self, row):
        section = ttk.Frame(self.user_guide_sections)
        section.grid(row=row, column=0, sticky='ew')
        section.grid_columnconfigure(0, weight=1)

        # Header row: collapse-toggle + heading + copy-link, all clickable
        # to expand/collapse.
        header_row = ttk.Frame(section)
        header_row.grid(row=0, column=0, sticky='ew', pady=(0, SPACING['xs']))
        header_row.grid_columnconfigure(1, weight=1)

        if not hasattr(self, '_user_guide_whats_new_open'):
            # Default collapsed so it doesn't dominate the User Guide.
            self._user_guide_whats_new_open = False

        toggle_label = tk.Label(
            header_row,
            text='▶' if not self._user_guide_whats_new_open else '▼',
            font=WHATS_NEW_HEADING_FONT,
            cursor='hand2',
            bd=0,
            highlightthickness=0,
        )
        try:
            toggle_label.configure(bg=get_theme_color('bg'))
        except Exception:
            pass
        toggle_label.grid(row=0, column=0, sticky='w', padx=(0, SPACING['xs']))
        self._user_guide_whats_new_toggle = toggle_label

        heading_label = tk.Label(
            header_row,
            text=self._guide('whats_new.heading', default="What's new"),
            font=WHATS_NEW_HEADING_FONT,
            cursor='hand2',
            bd=0,
            highlightthickness=0,
        )
        try:
            heading_label.configure(bg=get_theme_color('bg'))
        except Exception:
            pass
        heading_label.grid(row=0, column=1, sticky='w')

        copy_btn = tk.Label(
            header_row,
            text='\U0001F517',
            font=COPY_LINK_FONT,
            cursor='hand2',
            bd=0,
            highlightthickness=0,
        )
        try:
            copy_btn.configure(bg=get_theme_color('bg'))
            copy_btn.configure(fg=get_muted_foreground())
        except Exception:
            pass
        copy_btn.grid(row=0, column=2, sticky='ne', padx=(SPACING['sm'], 0))
        copy_btn.bind(
            '<Button-1>',
            lambda _e: self._copy_user_guide_section_link('whats_new'),
        )
        try:
            self._attach_user_guide_tooltip(
                copy_btn,
                self._guide('copy_link.button', default='Copy section link'),
            )
        except Exception:
            pass

        toggle_label.bind('<Button-1>', lambda _e: self._toggle_whats_new())
        heading_label.bind('<Button-1>', lambda _e: self._toggle_whats_new())

        # Sub-text (always visible).
        ttk.Label(
            section,
            text=self._guide(
                'whats_new.subtext',
                default='Recent improvements to ProcessKMS. Updated with each release.',
            ),
            wraplength=BODY_WRAPLENGTH,
            justify='left',
            foreground=get_muted_foreground(),
            font=('Segoe UI', 9, 'italic'),
        ).grid(row=1, column=0, sticky='w', pady=(0, SPACING['sm']))

        # Body — collapsible content.
        body = ttk.Frame(
            section,
            style='Card.TFrame',
            padding=(SPACING['lg'], SPACING['md']),
        )
        body.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))
        body.grid_columnconfigure(1, weight=1)
        for idx, entry in enumerate(WHATS_NEW_ENTRIES):
            tk.Label(
                body,
                text=entry['date'],
                font=WHATS_NEW_DATE_FONT,
                bg=get_theme_color('bg'),
                fg=get_muted_foreground(),
            ).grid(
                row=idx,
                column=0,
                sticky='nw',
                padx=(0, SPACING['md']),
                pady=(0, SPACING['xs']),
            )
            ttk.Label(
                body,
                text=self._guide(
                    f'whats_new.entry.{entry["id"]}', default=''
                ),
                wraplength=BODY_WRAPLENGTH - 100,
                justify='left',
            ).grid(
                row=idx,
                column=1,
                sticky='w',
                pady=(0, SPACING['xs']),
            )
        self._user_guide_whats_new_body = body

        # Apply the current open/closed state.
        if not self._user_guide_whats_new_open:
            try:
                body.grid_remove()
            except Exception:
                pass

        self._register_user_guide_section('whats_new', section)
        return row + 1

    def _toggle_whats_new(self):
        self._user_guide_whats_new_open = not getattr(
            self, '_user_guide_whats_new_open', False
        )
        toggle = getattr(self, '_user_guide_whats_new_toggle', None)
        body = getattr(self, '_user_guide_whats_new_body', None)
        if widget_exists(toggle):
            try:
                toggle.configure(text='▼' if self._user_guide_whats_new_open else '▶')
            except Exception:
                pass
        if widget_exists(body):
            try:
                if self._user_guide_whats_new_open:
                    body.grid()
                else:
                    body.grid_remove()
            except Exception:
                pass

    # ------------------------------------------------------------------
    # Deep-link "Copy section link" + transient toast
    # ------------------------------------------------------------------
    def _copy_user_guide_section_link(self, section_key):
        section_id = SECTION_LINK_IDS.get(section_key, section_key)
        # TODO(later release): register a custom URL scheme handler so this
        # link can be opened from external apps. For now the clipboard format
        # is documented and intra-app deep links are honored via the
        # "On this page" Table of Contents.
        link = f'processkms://user-guide#{section_id}'
        try:
            self.clipboard_clear()
            self.clipboard_append(link)
            self.update_idletasks()
        except Exception:
            return
        self._show_user_guide_toast(
            self._guide('copy_link.toast', default='Section link copied')
        )

    def _show_user_guide_toast(self, text, duration_ms=2000):
        """Brief floating label near the page title."""
        try:
            existing = getattr(self, '_user_guide_toast', None)
            if widget_exists(existing):
                try:
                    existing.destroy()
                except Exception:
                    pass
        except Exception:
            pass
        try:
            parent = self.winfo_toplevel()
        except Exception:
            parent = self
        try:
            toast = tk.Toplevel(parent)
            toast.wm_overrideredirect(True)
        except Exception:
            return
        try:
            x = parent.winfo_rootx() + 80
            y = parent.winfo_rooty() + 60
            toast.wm_geometry(f'+{x}+{y}')
        except Exception:
            pass
        tk.Label(
            toast,
            text=text,
            background='#333333',
            foreground='#ffffff',
            font=TOAST_FONT,
            padx=10,
            pady=4,
        ).pack()
        self._user_guide_toast = toast
        try:
            toast.after(duration_ms, lambda: self._destroy_user_guide_toast(toast))
        except Exception:
            pass

    def _destroy_user_guide_toast(self, toast):
        if not widget_exists(toast):
            return
        try:
            toast.destroy()
        except Exception:
            pass
        if getattr(self, '_user_guide_toast', None) is toast:
            self._user_guide_toast = None

    # ------------------------------------------------------------------
    # Glossary cross-reference scrolling
    # ------------------------------------------------------------------
    def _scroll_to_glossary_term(self, term_key):
        anchors = getattr(self, '_user_guide_glossary_anchors', {}) or {}
        target = anchors.get(term_key)
        if not widget_exists(target):
            # Term not present in the current rendering — fall back to the
            # whole Glossary section.
            self._scroll_to_user_guide_section('glossary')
            return
        self._scroll_to_user_guide_widget(target)

    # ------------------------------------------------------------------
    # Export to PDF / HTML
    # ------------------------------------------------------------------
    def _user_guide_export(self):
        """Render the User Guide to a standalone HTML file (Approach B).

        ``reportlab`` is not currently a project dependency, so the
        deliberately-simple HTML approach was chosen — the user can print
        to PDF from the browser if desired.
        """
        date_str = datetime.date.today().strftime('%Y-%m-%d')
        default_name = self._guide(
            'export.default_filename',
            default='ProcessKMS_User_Guide_{date}.html',
            date=date_str,
        )
        # Force the .html extension for clarity since we render HTML.
        if default_name.lower().endswith('.pdf'):
            default_name = default_name[:-4] + '.html'
        elif not default_name.lower().endswith('.html'):
            default_name = default_name + '.html'

        try:
            file_path = filedialog.asksaveasfilename(
                parent=self.winfo_toplevel(),
                title=self._guide('export.button', default='Export PDF'),
                defaultextension='.html',
                initialfile=default_name,
                filetypes=[('HTML', '*.html'), ('All files', '*.*')],
            )
        except Exception:
            file_path = ''
        if not file_path:
            return
        try:
            html = self._render_user_guide_html(date_str)
            with open(file_path, 'w', encoding='utf-8') as fh:
                fh.write(html)
        except Exception as exc:
            try:
                from tkinter import messagebox
                messagebox.showerror(
                    self._guide('export.button', default='Export PDF'),
                    str(exc),
                )
            except Exception:
                pass
            return
        # Open in default browser so the user can preview and print to PDF.
        try:
            webbrowser.open('file://' + os.path.abspath(file_path))
        except Exception:
            pass
        self._show_user_guide_toast(
            self._guide(
                'export.success_toast',
                default='Saved to {filepath}',
                filepath=file_path,
            ),
            duration_ms=3000,
        )

    def _render_user_guide_html(self, date_str):
        """Build a self-contained HTML rendering of the User Guide."""
        title = self._guide('title', default='User Guide')
        printed_header = self._guide(
            'export.printed_header',
            default='ProcessKMS User Guide — printed {date}',
            date=date_str,
        )
        last_updated_label = self._guide('last_updated', default='Last updated:')
        last_updated_date = self._guide('last_updated_date', default='')

        def h(value):
            return html_escape(str(value or ''))

        sections_html = []

        # ---- Welcome ----
        welcome_paragraphs = ''.join(
            f'<p>{h(self._guide(f"welcome.p{idx}", default=""))}</p>'
            for idx in range(1, 4)
        )
        why_welcome_title = self._guide(
            'why_matter.welcome.title', default='Why does this matter?'
        )
        why_welcome_body = self._guide(
            'why_matter.welcome.body', default=''
        )
        sections_html.append(
            f'<section><h2>{h(self._guide("welcome.title", default="Welcome"))}</h2>'
            f'{welcome_paragraphs}'
            f'<aside class="callout"><strong>{h(why_welcome_title)}</strong>'
            f'<p>{h(why_welcome_body)}</p></aside>'
            '</section>'
        )

        # ---- What's new ----
        whats_new_pieces = []
        for entry in WHATS_NEW_ENTRIES:
            entry_id = entry['id']
            entry_date = entry['date']
            entry_text = self._guide(
                'whats_new.entry.' + entry_id, default=''
            )
            whats_new_pieces.append(
                '<li><strong>' + h(entry_date) + '</strong> — '
                + h(entry_text) + '</li>'
            )
        whats_new_items = ''.join(whats_new_pieces)
        whats_new_heading = self._guide(
            'whats_new.heading', default="What's new"
        )
        whats_new_subtext = self._guide('whats_new.subtext', default='')
        sections_html.append(
            '<section><h2>' + h(whats_new_heading) + '</h2>'
            '<p class="muted">' + h(whats_new_subtext) + '</p>'
            '<ul class="changelog">' + whats_new_items + '</ul>'
            '</section>'
        )

        # ---- Knowledge Lifecycle ----
        lifecycle_pieces = []
        for step in range(1, LIFECYCLE_STEP_COUNT + 1):
            step_icon = self._guide(f'lifecycle.step.{step}.icon', default='')
            step_name = self._guide(f'lifecycle.step.{step}.name', default='')
            step_desc = self._guide(f'lifecycle.step.{step}.desc', default='')
            lifecycle_pieces.append(
                '<div class="step"><h3>'
                + h(step_icon) + ' ' + h(step_name)
                + '</h3><p>' + h(step_desc) + '</p></div>'
            )
        lifecycle_steps = ''.join(lifecycle_pieces)
        why_lifecycle_title = self._guide(
            'why_matter.lifecycle.title', default='Why does this matter?'
        )
        why_lifecycle_body = self._guide(
            'why_matter.lifecycle.body', default=''
        )
        sections_html.append(
            f'<section><h2>{h(self._guide("lifecycle.title", default=""))}</h2>'
            f'<p>{h(self._guide("lifecycle.intro", default=""))}</p>'
            f'{lifecycle_steps}'
            f'<aside class="callout"><strong>{h(why_lifecycle_title)}</strong>'
            f'<p>{h(why_lifecycle_body)}</p></aside>'
            '</section>'
        )

        # ---- Your Role (current role) ----
        role = self._resolve_current_role()
        role_key = ROLE_KEYS[role]
        counts = ROLE_BULLET_COUNTS[role_key]
        can_pieces = []
        for idx in range(1, counts['can'] + 1):
            can_pieces.append(
                '<li>' + h(self._guide(f'role.{role_key}.can.{idx}', default=''))
                + '</li>'
            )
        can_items = ''.join(can_pieces)
        cannot_pieces = []
        for idx in range(1, counts['cannot'] + 1):
            cannot_pieces.append(
                '<li>' + h(self._guide(f'role.{role_key}.cannot.{idx}', default=''))
                + '</li>'
            )
        cannot_items = ''.join(cannot_pieces)
        resp_pieces = []
        for idx in range(1, ROLE_RESPONSIBILITY_COUNTS.get(role_key, 0) + 1):
            resp_pieces.append(
                '<li>'
                + h(self._guide(f'role.{role_key}.responsibility.{idx}', default=''))
                + '</li>'
            )
        resp_items = ''.join(resp_pieces)
        common_pieces = []
        for task in ROLE_COMMON_TASKS.get(role_key, []):
            task_label = self._guide(
                f'role.{role_key}.task.{task["key"]}', default=''
            )
            common_pieces.append('<li>→ ' + h(task_label) + '</li>')
        common_items = ''.join(common_pieces)
        role_title = self._guide('role.title', default='Your Role')
        role_banner = self._guide(f'role.{role_key}.banner', default='')
        role_access_title = self._guide(
            'role.your_access', default='Your access'
        )
        role_can_title = self._guide(
            f'role.{role_key}.can_title', default=''
        )
        role_cannot_title = self._guide(
            f'role.{role_key}.cannot_title', default=''
        )
        role_resp_title = self._guide(
            'role.your_responsibilities', default='Your responsibilities'
        )
        role_common_title = self._guide(
            'role.common_tasks', default='Common tasks'
        )
        role_start = self._guide(f'role.{role_key}.start', default='')
        cannot_block = (
            '<p><em>' + h(role_cannot_title) + '</em></p>'
            '<ul>' + cannot_items + '</ul>'
        ) if cannot_items else ''
        sections_html.append(
            '<section><h2>' + h(role_title) + '</h2>'
            '<p><strong>' + h(role_banner) + '</strong></p>'
            '<h3>' + h(role_access_title) + '</h3>'
            '<p><em>' + h(role_can_title) + '</em></p>'
            '<ul>' + can_items + '</ul>'
            + cannot_block
            + '<h3>' + h(role_resp_title) + '</h3>'
            '<ul>' + resp_items + '</ul>'
            '<h3>' + h(role_common_title) + '</h3>'
            '<ul class="tasks">' + common_items + '</ul>'
            '<p><em>' + h(role_start) + '</em></p>'
            '</section>'
        )

        # ---- Quick Start ----
        qs_blocks = []
        for task in TASKS:
            if role not in task['roles']:
                continue
            task_key = task['key']
            steps_html = []
            bullets = task.get('bullets', {})
            for step in range(1, task['steps'] + 1):
                step_text = self._guide(
                    f'quickstart.task.{task_key}.step.{step}', default=''
                )
                steps_html.append('<li>' + h(step_text))
                if step in bullets:
                    bullet_pieces = []
                    for bn in range(1, bullets[step] + 1):
                        bullet_text = self._guide(
                            f'quickstart.task.{task_key}.step.{step}.bullet.{bn}',
                            default='',
                        )
                        bullet_pieces.append('<li>' + h(bullet_text) + '</li>')
                    steps_html.append('<ul>' + ''.join(bullet_pieces) + '</ul>')
                steps_html.append('</li>')
            task_title = self._guide(
                f'quickstart.task.{task_key}.title', default=''
            )
            qs_blocks.append(
                '<div class="task"><h3>' + h(task_title) + '</h3>'
                '<ol>' + ''.join(steps_html) + '</ol></div>'
            )
        why_qs_title = self._guide(
            'why_matter.quick_start.title', default='Why does this matter?'
        )
        why_qs_body = self._guide('why_matter.quick_start.body', default='')
        quickstart_title = self._guide(
            'quickstart.title', default='Quick Start'
        )
        sections_html.append(
            '<section><h2>' + h(quickstart_title) + '</h2>'
            + ''.join(qs_blocks)
            + '<aside class="callout"><strong>' + h(why_qs_title) + '</strong>'
            '<p>' + h(why_qs_body) + '</p></aside>'
            '</section>'
        )

        # ---- Status & Lifecycle ----
        status_pieces = []
        for s in STATUS_DEFINITIONS:
            s_key = s['key']
            s_name = self._guide(f'status.{s_key}.name', default='')
            s_desc = self._guide(f'status.{s_key}.desc', default='')
            status_pieces.append(
                '<div class="status"><h3>' + h(s_name) + '</h3>'
                '<p>' + h(s_desc) + '</p></div>'
            )
        status_items = ''.join(status_pieces)
        status_title = self._guide('status.title', default='')
        status_intro = self._guide('status.intro', default='')
        status_banner = self._guide('status.banner', default='')
        sections_html.append(
            '<section><h2>' + h(status_title) + '</h2>'
            '<p>' + h(status_intro) + '</p>'
            + status_items
            + '<aside class="callout"><p>' + h(status_banner) + '</p></aside>'
            '</section>'
        )

        # ---- Glossary (definition-list format for compact print) ----
        glossary_blocks = []
        see_also_label = self._guide('glossary.see_also', default='See also:')
        for category in GLOSSARY_CATEGORIES:
            cat_key = category['key']
            cat_title = self._guide(f'glossary.cat.{cat_key}.title', default='')
            terms_html = []
            for term_key in category['items']:
                term_name = self._guide(
                    f'glossary.term.{term_key}.name', default=''
                )
                term_def = self._guide(
                    f'glossary.term.{term_key}.def', default=''
                )
                related = GLOSSARY_SEE_ALSO.get(term_key, [])
                if related:
                    related_names = ', '.join(
                        self._guide(f'glossary.term.{r}.name', default=r)
                        for r in related
                    )
                    related_html = (
                        ' <span class="see-also">' + h(see_also_label)
                        + ' ' + h(related_names) + '</span>'
                    )
                else:
                    related_html = ''
                terms_html.append(
                    '<dt>' + h(term_name) + '</dt>'
                    '<dd>' + h(term_def) + related_html + '</dd>'
                )
            glossary_blocks.append(
                '<h3>' + h(cat_title) + '</h3>'
                '<dl>' + ''.join(terms_html) + '</dl>'
            )
        glossary_title = self._guide('glossary.title', default='Glossary')
        glossary_intro = self._guide('glossary.intro', default='')
        sections_html.append(
            '<section><h2>' + h(glossary_title) + '</h2>'
            '<p>' + h(glossary_intro) + '</p>'
            + ''.join(glossary_blocks)
            + '</section>'
        )

        # ---- Where to Go Next ----
        next_title = self._guide('next.title', default='')
        next_try = self._guide(f'next.{role_key}.try', default='')
        next_advice = self._guide('next.advice', default='')
        sections_html.append(
            '<section><h2>' + h(next_title) + '</h2>'
            '<p><em>' + h(next_try) + '</em></p>'
            '<p>' + h(next_advice) + '</p>'
            '</section>'
        )

        css = """
        body { font-family: 'Segoe UI', Arial, sans-serif; max-width: 900px; margin: 24px auto; color: #222; }
        header.print-header { border-bottom: 1px solid #ddd; padding-bottom: 8px; margin-bottom: 16px; }
        h1 { font-size: 22px; margin: 0; }
        h2 { font-size: 17px; border-bottom: 1px solid #eee; padding-bottom: 4px; margin-top: 24px; }
        h3 { font-size: 13px; margin-top: 14px; }
        p { line-height: 1.45; }
        .muted { color: #666; font-style: italic; }
        .callout { background: #eef6ff; border-left: 4px solid #3b82f6; padding: 8px 12px; margin: 12px 0; }
        .step { margin: 8px 0; padding: 6px 10px; border: 1px solid #eee; border-radius: 4px; }
        .task { margin: 8px 0; padding: 6px 10px; border: 1px solid #eee; border-radius: 4px; }
        .status { margin: 8px 0; padding: 6px 10px; border: 1px solid #eee; border-radius: 4px; }
        dl { margin: 6px 0 14px 0; }
        dt { font-weight: bold; margin-top: 6px; }
        dd { margin-left: 16px; margin-bottom: 4px; }
        .see-also { color: #555; font-style: italic; font-size: 90%; }
        ul.changelog { list-style: none; padding-left: 0; }
        ul.changelog li { padding: 2px 0; }
        ul.tasks { list-style: none; padding-left: 0; }
        ul.tasks li { padding: 2px 0; color: #0d6efd; }
        @media print {
            body { margin: 12mm; max-width: none; }
            section { page-break-inside: avoid; }
            footer.print-footer { position: fixed; bottom: 4mm; right: 4mm; font-size: 9pt; color: #888; }
        }
        """

        last_updated_block = (
            '<p class="muted">' + h(last_updated_label) + ' '
            + h(last_updated_date) + '</p>'
        ) if last_updated_date else ''
        return (
            '<!doctype html><html><head><meta charset="utf-8">'
            '<title>' + h(title) + '</title>'
            '<style>' + css + '</style></head><body>'
            '<header class="print-header">'
            '<h1>' + h(title) + '</h1>'
            '<p class="muted">' + h(printed_header) + '</p>'
            + last_updated_block
            + '</header>'
            + ''.join(sections_html)
            + '<footer class="print-footer">ProcessKMS</footer>'
            '</body></html>'
        )

    # ------------------------------------------------------------------
    # Search behavior
    # ------------------------------------------------------------------
    def _user_guide_search_query_value(self):
        if not hasattr(self, '_user_guide_search_query'):
            return ''
        raw = self._user_guide_search_query.get() or ''
        entry = getattr(self, '_user_guide_search_entry', None)
        if entry is not None and getattr(entry, '_placeholder_active', False):
            return ''
        return raw.strip()

    def _on_user_guide_search_change(self, *_args):
        query = self._user_guide_search_query_value()

        # Reset highlights and section visibility.
        for entry in self._user_guide_search_index:
            widget = entry['widget']
            if widget_exists(widget):
                self._reset_label_style(widget)

        for key, frame in self._user_guide_section_anchors.items():
            if widget_exists(frame):
                try:
                    frame.grid()
                except Exception:
                    pass

        if not query:
            self._user_guide_search_matches = []
            self._user_guide_search_match_index = -1
            self._update_user_guide_match_count(0, 0, hide=True)
            self._update_user_guide_match_buttons()
            return

        qlow = query.lower()
        matches = []
        section_match_count = {}
        for entry in self._user_guide_search_index:
            widget = entry['widget']
            if not widget_exists(widget):
                continue
            text = entry.get('text') or ''
            if qlow in text.lower():
                matches.append(entry)
                section_match_count[entry['section']] = (
                    section_match_count.get(entry['section'], 0) + 1
                )
                self._apply_label_highlight(widget, current=False)

        # Hide sections with no matches.
        for key, frame in self._user_guide_section_anchors.items():
            if not widget_exists(frame):
                continue
            if key not in section_match_count:
                try:
                    frame.grid_remove()
                except Exception:
                    pass

        self._user_guide_search_matches = matches
        if matches:
            self._user_guide_search_match_index = 0
            self._apply_label_highlight(matches[0]['widget'], current=True)
            self._scroll_to_user_guide_widget(matches[0]['widget'])
        else:
            self._user_guide_search_match_index = -1

        self._update_user_guide_match_count(
            len(matches), len(section_match_count)
        )
        self._update_user_guide_match_buttons()

    def _apply_label_highlight(self, label, current=False):
        try:
            target_style = (
                'UserGuideSearchCurrent.TLabel'
                if current
                else SEARCH_HIGHLIGHT_STYLE
            )
            existing = label.cget('style')
            if existing not in (
                SEARCH_HIGHLIGHT_STYLE,
                'UserGuideSearchCurrent.TLabel',
            ):
                label._user_guide_original_style = existing
            label.configure(style=target_style)
        except Exception:
            pass

    def _reset_label_style(self, label):
        try:
            original = getattr(label, '_user_guide_original_style', '')
            label.configure(style=original or '')
            if hasattr(label, '_user_guide_original_style'):
                try:
                    del label._user_guide_original_style
                except Exception:
                    pass
        except Exception:
            pass

    def _update_user_guide_match_count(self, count, sections, hide=False):
        label = getattr(self, '_user_guide_search_count_label', None)
        if not widget_exists(label):
            return
        if hide or (count == 0 and sections == 0):
            label.configure(text='')
            return
        if count == 0:
            label.configure(
                text=self._guide('search.no_matches', default='No matches')
            )
            return
        text = self._guide(
            'search.matches_format',
            default='{count} matches in {sections} sections',
            count=count,
            sections=sections,
        )
        label.configure(text=text)

    def _update_user_guide_match_buttons(self):
        prev_btn = getattr(self, '_user_guide_search_prev_btn', None)
        next_btn = getattr(self, '_user_guide_search_next_btn', None)
        has_matches = bool(getattr(self, '_user_guide_search_matches', None))
        state = 'normal' if has_matches else 'disabled'
        for btn in (prev_btn, next_btn):
            if widget_exists(btn):
                try:
                    btn.configure(state=state)
                except Exception:
                    pass

    def _user_guide_search_clear(self):
        if not hasattr(self, '_user_guide_search_query'):
            return
        entry = getattr(self, '_user_guide_search_entry', None)
        if entry is not None:
            entry._placeholder_active = False
        self._user_guide_search_query.set('')
        # Re-show the placeholder when the entry is unfocused.
        if entry is not None:
            try:
                if entry.focus_get() != entry:
                    if hasattr(entry, '_placeholder_text'):
                        entry._placeholder_active = True
                        try:
                            entry.configure(foreground=entry._muted_fg)
                        except Exception:
                            pass
                        entry.delete(0, 'end')
                        entry.insert(0, entry._placeholder_text)
            except Exception:
                pass

    def _user_guide_search_next(self):
        matches = getattr(self, '_user_guide_search_matches', None) or []
        if not matches:
            return
        # De-highlight the current match.
        cur_idx = self._user_guide_search_match_index
        if 0 <= cur_idx < len(matches):
            cur_widget = matches[cur_idx]['widget']
            if widget_exists(cur_widget):
                self._apply_label_highlight(cur_widget, current=False)
        self._user_guide_search_match_index = (cur_idx + 1) % len(matches)
        new_widget = matches[self._user_guide_search_match_index]['widget']
        if widget_exists(new_widget):
            self._apply_label_highlight(new_widget, current=True)
            self._scroll_to_user_guide_widget(new_widget)

    def _user_guide_search_prev(self):
        matches = getattr(self, '_user_guide_search_matches', None) or []
        if not matches:
            return
        cur_idx = self._user_guide_search_match_index
        if 0 <= cur_idx < len(matches):
            cur_widget = matches[cur_idx]['widget']
            if widget_exists(cur_widget):
                self._apply_label_highlight(cur_widget, current=False)
        self._user_guide_search_match_index = (cur_idx - 1) % len(matches)
        new_widget = matches[self._user_guide_search_match_index]['widget']
        if widget_exists(new_widget):
            self._apply_label_highlight(new_widget, current=True)
            self._scroll_to_user_guide_widget(new_widget)

    # ------------------------------------------------------------------
    # Scrolling helpers
    # ------------------------------------------------------------------
    def _scroll_to_user_guide_section(self, section_key):
        anchors = getattr(self, '_user_guide_section_anchors', {}) or {}
        frame = anchors.get(section_key)
        if not widget_exists(frame):
            return
        self._scroll_to_user_guide_widget(frame)

    def _scroll_to_user_guide_widget(self, widget):
        scroll = getattr(self, 'user_guide_scroll', None)
        if scroll is None:
            return
        canvas = getattr(scroll, 'canvas', None)
        if not widget_exists(canvas) or not widget_exists(widget):
            return
        try:
            canvas.update_idletasks()
            bbox = canvas.bbox('all')
            if not bbox:
                return
            total_height = max(1, bbox[3] - bbox[1])
            widget_canvas_y = (
                widget.winfo_rooty() - canvas.winfo_rooty() + canvas.canvasy(0)
            )
            target = max(0.0, min(1.0, widget_canvas_y / total_height))
            self._smooth_scroll_to(target)
        except Exception:
            pass

    def _smooth_scroll_to(self, target_fraction, steps=8, delay_ms=18):
        scroll = getattr(self, 'user_guide_scroll', None)
        if scroll is None:
            return
        canvas = getattr(scroll, 'canvas', None)
        if not widget_exists(canvas):
            return
        try:
            current = canvas.yview()[0]
        except Exception:
            return
        delta = (target_fraction - current) / max(1, steps)
        self._animate_user_guide_scroll(current, delta, steps, delay_ms)

    def _animate_user_guide_scroll(self, current, delta, remaining, delay_ms):
        scroll = getattr(self, 'user_guide_scroll', None)
        if scroll is None:
            return
        canvas = getattr(scroll, 'canvas', None)
        if not widget_exists(canvas):
            return
        if remaining <= 0:
            return
        new_value = current + delta
        try:
            canvas.yview_moveto(max(0.0, min(1.0, new_value)))
        except Exception:
            return
        try:
            canvas.after(
                delay_ms,
                lambda: self._animate_user_guide_scroll(
                    new_value, delta, remaining - 1, delay_ms
                ),
            )
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Page-level "?" help popup
    # ------------------------------------------------------------------
    def _show_user_guide_page_help(self):
        title = self._guide('help.page.title', default='About the User Guide')
        body = self._guide('help.page.body', default='')
        self._show_user_guide_help_popup(title, body)

    def _show_user_guide_help_popup(self, title, body):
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

        ttk.Label(outer, text=title, font=('Segoe UI', 13, 'bold')).pack(
            anchor='w', pady=(0, 8)
        )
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
            width=80,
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
            text=self._guide('help.close', default='Close'),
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
