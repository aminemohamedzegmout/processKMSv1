"""Framework Health page — KM lifecycle pipeline view (Part 1).

The page shows the six stages of the KM lifecycle as a horizontal
pipeline of clickable cards. Each card surfaces a single key metric
plus a status badge so the user can read the health of the framework
at a glance and jump into the relevant page in one click.
"""
from __future__ import annotations

from data.clock import utc_now
import tkinter as tk
from tkinter import ttk

from services.database_compat import get_connection
from services.strategy_service import get_active_strategy
from ui_components.design_system import (
    BODY_FONT,
    PAGE_PAD_X,
    PAGE_PAD_Y,
    SECTION_FONT,
    SECTION_GAP,
    SMALL_FONT,
    create_help_button,
    create_page_header,
    create_status_badge,
    get_theme_color,
    is_dark_theme,
)
from ui_components.scrollable_frame import ScrollableFrame
from rendering.widgets import bind_mousewheel

try:
    import ttkbootstrap as tb
except Exception:  # pragma: no cover - bootstrap is a runtime dependency
    tb = None


# Pipeline stage descriptors. ``page`` is the key passed to ``show_page``.
# ``tab`` (optional) names a sub-tab to select on the destination page.
STAGES = [
    {
        'key': 'audit',
        'name_key': 'framework.stage.audit.name',
        'name_default': 'Audit',
        'icon': '🔍',
        'page': 'Knowledge Audit',
        'tab': None,
    },
    {
        'key': 'strategy',
        'name_key': 'framework.stage.strategy.name',
        'name_default': 'Strategy',
        'icon': '🎯',
        'page': 'Strategy',
        'tab': None,
    },
    {
        'key': 'capture',
        'name_key': 'framework.stage.capture.name',
        'name_default': 'Capture',
        'icon': '✏️',
        'page': 'Knowledge Assets',
        'tab': None,
    },
    {
        'key': 'repository',
        'name_key': 'framework.stage.repository.name',
        'name_default': 'Repository',
        'icon': '📚',
        'page': 'Search',
        'tab': None,
    },
    {
        'key': 'sharing',
        'name_key': 'framework.stage.sharing.name',
        'name_default': 'Sharing',
        'icon': '🤝',
        'page': 'Sharing & Culture',
        'tab': None,
    },
    {
        'key': 'improvement',
        'name_key': 'framework.stage.improvement.name',
        'name_default': 'Improvement',
        'icon': '📈',
        'page': 'Reports',
        'tab': None,
    },
]


_STATUS_TEXT_KEYS = {
    'healthy': ('framework.status.healthy', 'Healthy'),
    'attention': ('framework.status.attention', 'At Risk'),
    'action_required': ('framework.status.action_required', 'Critical'),
    'no_data': ('framework.v2.status.no_data', 'No Data'),
}

# Pill badge config: (icon, bootstrap-style, hex-bg, hex-fg).
# bg/fg used when bootstrap inverse styles are not available so the badge
# is still legible on any theme.
_STATUS_BADGE = {
    'healthy': ('✓', 'success', '#28a745', '#ffffff'),
    'attention': ('⚠', 'warning', '#fd7e14', '#ffffff'),
    'action_required': ('⛔', 'danger', '#dc3545', '#ffffff'),
    'no_data': ('—', 'secondary', '#6c757d', '#ffffff'),
}


# (translation key, status string) used to render the per-stage health badge
# inside the detail card. Status string drives ``create_status_badge`` styling.
_DETAIL_BADGE = {
    'healthy': ('framework.status.healthy', 'Active'),
    'attention': ('framework.status.attention', 'Under Review'),
    'action_required': ('framework.status.action_required', 'Overdue'),
    'no_data': ('framework.v2.status.no_data', 'Draft'),
}


# Static fallbacks used when the ttkbootstrap theme can't be queried.
# The live palette below replaces these once a theme is active.
_CARD_BG_DEFAULT = '#ffffff'
_CARD_BG_HOVER = '#eef4ff'
_CARD_BG_HEALTHY = '#f5fff7'
_CARD_BORDER_HEALTHY = '#c3e6cb'
_CARD_BORDER_DEFAULT = '#d6d8db'


def _blend_hex(hex1: str, hex2: str, t: float) -> str:
    """Linear-interpolate between two ``#rrggbb`` colors. Used to derive
    hover/healthy backgrounds from the active theme without baking a
    second hardcoded palette."""
    def _parts(value):
        s = (value or '').lstrip('#')
        if len(s) == 3:
            s = ''.join(c * 2 for c in s)
        if len(s) != 6:
            return (255, 255, 255)
        try:
            return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
        except ValueError:
            return (255, 255, 255)

    a = _parts(hex1)
    b = _parts(hex2)
    t = max(0.0, min(1.0, float(t)))
    mixed = tuple(int(round((1.0 - t) * x + t * y)) for x, y in zip(a, b))
    return '#{:02x}{:02x}{:02x}'.format(*mixed)


def _framework_card_palette():
    """Return the live framework-health card palette for the active theme.

    Tints (hover, healthy, borders) are derived by blending the theme's
    background toward a semantic accent so they look right in both light
    and dark modes.
    """
    bg = get_theme_color('bg', _CARD_BG_DEFAULT)
    fg = get_theme_color('fg', '#212529')
    primary = get_theme_color('primary', '#0066cc')
    success = get_theme_color('success', '#28a745')
    border = get_theme_color('border') or get_theme_color('secondary', _CARD_BORDER_DEFAULT)
    muted = get_theme_color('secondary', '#6c757d')

    dark = is_dark_theme()
    # In dark themes blend the background slightly toward the foreground
    # so hover/healthy tints stay subtle but visible. In light themes we
    # blend toward the accent so hover gets a faint blue wash like before.
    hover = _blend_hex(bg, primary, 0.15 if dark else 0.10)
    healthy_bg = _blend_hex(bg, success, 0.18 if dark else 0.10)
    healthy_border = _blend_hex(border, success, 0.55)

    return {
        'bg': bg,
        'fg': fg,
        'muted': muted,
        'primary': primary,
        'success': success,
        'border': border,
        'hover_bg': hover,
        'healthy_bg': healthy_bg,
        'healthy_border': healthy_border,
        'link_fg': primary,
    }


class FrameworkPageMixin:
    def _build_framework_page(self, frm):
        t = self.tr
        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        scroll = ScrollableFrame(frm)
        scroll.grid(row=0, column=0, sticky='nsew')
        scroll.content.grid_columnconfigure(0, weight=1)
        bind_mousewheel(scroll, scroll.canvas)
        bind_mousewheel(scroll.content, scroll.canvas)
        self.framework_scroll = scroll

        header_row = ttk.Frame(scroll.content)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        header = create_page_header(
            header_row,
            'framework.title',
            'framework.subtitle',
            tr_func=t,
        )
        header.grid(row=0, column=0, sticky='ew')

        # Help (?) icon next to the page title — opens an explanation popup.
        # ``create_help_button`` returns a theme-aware ttk.Button so the
        # foreground/background adapt automatically in dark mode.
        help_btn = create_help_button(
            header_row,
            on_click=self._show_framework_help_popup,
        )
        help_btn.grid(row=0, column=1, sticky='ne', padx=(0, 4), pady=PAGE_PAD_Y)

        ttk.Button(
            header_row,
            text=t('home.action.refresh', default='Refresh'),
            command=self.refresh_framework_page,
        ).grid(row=0, column=2, sticky='ne', padx=PAGE_PAD_X, pady=PAGE_PAD_Y)

        body = ttk.Frame(scroll.content, padding=(PAGE_PAD_X, 2, PAGE_PAD_X, PAGE_PAD_Y))
        body.grid(row=1, column=0, sticky='nsew', pady=(2, 0))
        body.grid_columnconfigure(0, weight=1)
        self.framework_body = body

        pipeline = self._build_pipeline_section(body)
        pipeline.grid(row=0, column=0, sticky='ew', pady=(0, SECTION_GAP))

        details = self._build_details_section(body)
        details.grid(row=1, column=0, sticky='ew', pady=(0, SECTION_GAP))

        quick = self._build_quick_actions(body)
        quick.grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))

        self.refresh_framework_page()

    # ------------------------------------------------------------------
    # Pipeline section (six stage cards)
    # ------------------------------------------------------------------
    def _build_pipeline_section(self, parent):
        t = self.tr
        section = ttk.Frame(parent)
        section.grid_columnconfigure(0, weight=1)

        row = ttk.Frame(section)
        row.grid(row=0, column=0, sticky='ew')

        self.framework_stage_cards = {}

        for idx, stage in enumerate(STAGES):
            card = self._create_pipeline_card(row, stage)
            card_col = idx * 2
            card['frame'].grid(row=0, column=card_col, sticky='n', padx=2, pady=4)
            self.framework_stage_cards[stage['key']] = card

            if idx < len(STAGES) - 1:
                # Compact arrow between stages — small font keeps the row
                # narrow enough to fit all 6 cards on a 1400px window.
                ttk.Label(
                    row,
                    text='▶',
                    font=('Segoe UI', 10, 'bold'),
                    foreground=get_theme_color('secondary', '#888888'),
                ).grid(row=0, column=card_col + 1, sticky='n', padx=1, pady=110)

        # Governance section as inline mini-cards (Part 9).
        gov = self._build_governance_section(section)
        gov.grid(row=1, column=0, sticky='ew', pady=(SECTION_GAP, 0))

        return section

    def _create_pipeline_card(self, parent, stage):
        t = self.tr
        palette = _framework_card_palette()

        # Compact card (180px) so all six stages — including "Improvement" —
        # fit within a 1400px window without horizontal scrolling. The fixed
        # height keeps the row aligned (Part 12 — consistent heights).
        card = tk.Frame(
            parent,
            relief=tk.RIDGE,
            borderwidth=1,
            padx=6,
            pady=8,
            width=180,
            height=240,
            bg=palette['bg'],
            highlightthickness=1,
            highlightbackground=palette['border'],
        )
        card.pack_propagate(False)
        card.configure(cursor='hand2')

        icon_lbl = tk.Label(
            card,
            text=stage['icon'],
            font=('Segoe UI', 22),
            cursor='hand2',
            bg=palette['bg'],
            fg=palette['fg'],
        )
        icon_lbl.pack(anchor='center')

        name_lbl = tk.Label(
            card,
            text=t(stage['name_key'], default=stage['name_default']),
            font=('Segoe UI', 11, 'bold'),
            cursor='hand2',
            bg=palette['bg'],
            fg=palette['fg'],
            wraplength=160,
        )
        name_lbl.pack(anchor='center', pady=(4, 6))

        # Status badge — replaces the small green dot (Part 3).
        # The neutral "no data" badge keeps a high-contrast pill (gray bg +
        # white fg) so it remains legible in both light and dark themes;
        # the background is overridden per-status during refresh.
        status_badge = tk.Label(
            card,
            text='—',
            font=('Segoe UI', 9, 'bold'),
            bg=palette['muted'],
            fg='#ffffff',
            padx=8,
            pady=2,
            cursor='hand2',
        )
        status_badge.pack(anchor='center', pady=(0, 6))

        # Primary metric value.
        metric_row = tk.Frame(card, bg=palette['bg'])
        metric_row.pack(anchor='center', pady=(2, 0))

        metric_value_var = tk.StringVar(value='—')
        metric_value_lbl = tk.Label(
            metric_row,
            textvariable=metric_value_var,
            font=('Segoe UI', 16, 'bold'),
            cursor='hand2',
            bg=palette['bg'],
            fg=palette['fg'],
        )
        metric_value_lbl.pack(side='left')

        # Trend indicator next to the metric value (Part 6).
        trend_var = tk.StringVar(value='')
        trend_lbl = tk.Label(
            metric_row,
            textvariable=trend_var,
            font=('Segoe UI', 9, 'bold'),
            cursor='hand2',
            bg=palette['bg'],
            fg=palette['muted'],
        )
        trend_lbl.pack(side='left', padx=(4, 0))

        # Sublabel describing the metric (Part 2).
        metric_text_var = tk.StringVar(value='')
        metric_text_lbl = tk.Label(
            card,
            textvariable=metric_text_var,
            font=('Segoe UI', 9),
            fg=palette['muted'],
            wraplength=160,
            justify='center',
            cursor='hand2',
            bg=palette['bg'],
        )
        metric_text_lbl.pack(anchor='center', pady=(2, 0))

        # Resolve target page + tab (Part 4).
        page_name = stage['page']
        tab_name = stage.get('tab')

        def _navigate(_event=None, name=page_name, tab=tab_name, key=stage['key']):
            self._navigate_stage(key, name, tab)

        # Hover handlers — subtle background change on enter/leave (Part 4).
        children = (
            card,
            icon_lbl,
            name_lbl,
            status_badge,
            metric_row,
            metric_value_lbl,
            trend_lbl,
            metric_text_lbl,
        )

        def _on_enter(_e=None, c=card, kids=children):
            pal = _framework_card_palette()
            try:
                c.configure(bg=pal['hover_bg'], highlightbackground=pal['primary'])
                for w in kids:
                    if w is status_badge:
                        continue
                    try:
                        w.configure(bg=pal['hover_bg'])
                    except tk.TclError:
                        pass
            except tk.TclError:
                pass

        def _on_leave(_e=None, c=card, kids=children, key=stage['key']):
            pal = _framework_card_palette()
            try:
                healthy = self._stage_is_healthy(key)
                target_bg = pal['healthy_bg'] if healthy else pal['bg']
                target_border = pal['healthy_border'] if healthy else pal['border']
                c.configure(bg=target_bg, highlightbackground=target_border)
                for w in kids:
                    if w is status_badge:
                        continue
                    try:
                        w.configure(bg=target_bg)
                    except tk.TclError:
                        pass
            except tk.TclError:
                pass

        for w in children:
            w.bind('<Button-1>', _navigate)
            w.bind('<Enter>', _on_enter)
            w.bind('<Leave>', _on_leave)

        return {
            'frame': card,
            'children': children,
            'stage': stage,
            'status_badge': status_badge,
            'metric_value_var': metric_value_var,
            'metric_text_var': metric_text_var,
            'trend_var': trend_var,
            'trend_lbl': trend_lbl,
            'name_lbl': name_lbl,
        }

    def _stage_is_healthy(self, key):
        cards = getattr(self, 'framework_stage_cards', None) or {}
        card = cards.get(key)
        if not card:
            return False
        return card.get('_status') == 'healthy'

    # ------------------------------------------------------------------
    # Governance section
    # ------------------------------------------------------------------
    def _build_governance_section(self, parent):
        t = self.tr
        gov = tk.Frame(parent, relief=tk.RIDGE, borderwidth=1, padx=12, pady=12)
        gov.grid_columnconfigure(0, weight=1)

        ttk.Label(
            gov,
            text=t('framework.governance.title', default='Governance'),
            font=SECTION_FONT,
        ).grid(row=0, column=0, sticky='w')

        cards_row = ttk.Frame(gov)
        cards_row.grid(row=1, column=0, sticky='ew', pady=(8, 0))
        for col in range(4):
            cards_row.grid_columnconfigure(col, weight=1, uniform='gov')

        self.framework_gov_cards = {}

        gov_specs = [
            {
                'key': 'decisions',
                'icon': '📋',
                'title_key': 'framework.v2.gov.decisions.title',
                'title_default': 'Active decisions',
                'page': 'Review & Approve',
                'tab': 'Decisions',
            },
            {
                'key': 'meetings',
                'icon': '📅',
                'title_key': 'framework.v2.gov.meetings.title',
                'title_default': 'Recent meetings',
                'page': 'Review & Approve',
                'tab': 'Meetings',
            },
            {
                'key': 'raci',
                'icon': '🧭',
                'title_key': 'framework.v2.gov.raci.title',
                'title_default': 'RACI matrix',
                'page': 'Review & Approve',
                'tab': 'RACI Matrix',
            },
            {
                'key': 'audit_log',
                'icon': '🗂️',
                'title_key': 'framework.v2.gov.audit_log.title',
                'title_default': 'Audit log this month',
                'page': 'Administration',
                'tab': 'Audit Log',
            },
        ]

        for col, spec in enumerate(gov_specs):
            card = self._create_gov_mini_card(cards_row, spec)
            card['frame'].grid(row=0, column=col, sticky='nsew', padx=4, pady=4)
            self.framework_gov_cards[spec['key']] = card

        return gov

    def _create_gov_mini_card(self, parent, spec):
        t = self.tr
        palette = _framework_card_palette()

        card = tk.Frame(
            parent,
            relief=tk.RIDGE,
            borderwidth=1,
            padx=10,
            pady=10,
            bg=palette['bg'],
            cursor='hand2',
            highlightthickness=1,
            highlightbackground=palette['border'],
        )

        title_row = tk.Frame(card, bg=palette['bg'])
        title_row.pack(anchor='w', fill='x')
        icon_lbl = tk.Label(
            title_row,
            text=spec['icon'],
            font=('Segoe UI', 14),
            bg=palette['bg'],
            fg=palette['fg'],
        )
        icon_lbl.pack(side='left')
        title_lbl = tk.Label(
            title_row,
            text=t(spec['title_key'], default=spec['title_default']),
            font=('Segoe UI', 9, 'bold'),
            bg=palette['bg'],
            fg=palette['fg'],
        )
        title_lbl.pack(side='left', padx=(6, 0))

        value_var = tk.StringVar(value='—')
        value_lbl = tk.Label(
            card,
            textvariable=value_var,
            font=('Segoe UI', 13, 'bold'),
            bg=palette['bg'],
            fg=palette['link_fg'],
        )
        value_lbl.pack(anchor='w', pady=(6, 0))

        sub_var = tk.StringVar(value='')
        sub_lbl = tk.Label(
            card,
            textvariable=sub_var,
            font=('Segoe UI', 9),
            bg=palette['bg'],
            fg=palette['muted'],
            wraplength=200,
            justify='left',
        )
        sub_lbl.pack(anchor='w')

        page_name = spec['page']
        tab_name = spec.get('tab')

        def _navigate(_e=None, name=page_name, tab=tab_name):
            self._navigate_to_page_tab(name, tab)

        for w in (card, title_row, value_lbl, sub_lbl):
            w.bind('<Button-1>', _navigate)
            for child in w.winfo_children():
                child.bind('<Button-1>', _navigate)

        def _enter(_e=None, c=card):
            pal = _framework_card_palette()
            try:
                c.configure(bg=pal['hover_bg'], highlightbackground=pal['primary'])
                for w in c.winfo_children():
                    try:
                        w.configure(bg=pal['hover_bg'])
                        for sub in w.winfo_children():
                            sub.configure(bg=pal['hover_bg'])
                    except tk.TclError:
                        pass
            except tk.TclError:
                pass

        def _leave(_e=None, c=card):
            pal = _framework_card_palette()
            try:
                c.configure(bg=pal['bg'], highlightbackground=pal['border'])
                for w in c.winfo_children():
                    try:
                        w.configure(bg=pal['bg'])
                        for sub in w.winfo_children():
                            sub.configure(bg=pal['bg'])
                    except tk.TclError:
                        pass
            except tk.TclError:
                pass

        card.bind('<Enter>', _enter)
        card.bind('<Leave>', _leave)

        return {
            'frame': card,
            'icon_lbl': icon_lbl,
            'title_lbl': title_lbl,
            'value_lbl': value_lbl,
            'sub_lbl': sub_lbl,
            'value_var': value_var,
            'sub_var': sub_var,
        }

    def _compute_governance_metrics(self):
        t = self.tr
        c = get_connection().cursor()

        def one(sql, params=()):
            try:
                row = c.execute(sql, params).fetchone()
            except Exception:
                return 0
            return int((row[0] if row else 0) or 0)

        open_dec = one(
            "SELECT COUNT(*) FROM governance_decisions WHERE LOWER(COALESCE(status,''))='open'"
        )
        closed_dec = one(
            "SELECT COUNT(*) FROM governance_decisions WHERE LOWER(COALESCE(status,'')) IN ('closed','done','resolved')"
        )

        weekly_meetings = one(
            "SELECT COUNT(*) FROM governance_meetings "
            "WHERE LOWER(COALESCE(meeting_type,'')) LIKE '%weekly%' "
            "AND COALESCE(actual_date, scheduled_date) >= date('now', '-90 days')"
        )
        monthly_meetings = one(
            "SELECT COUNT(*) FROM governance_meetings "
            "WHERE LOWER(COALESCE(meeting_type,'')) LIKE '%monthly%' "
            "AND COALESCE(actual_date, scheduled_date) >= date('now', '-90 days')"
        )

        raci_total = one('SELECT COUNT(*) FROM km_raci_matrix')

        audit_month = one(
            "SELECT COUNT(*) FROM audit_log WHERE ts >= date('now', 'start of month')"
        )

        return {
            'decisions': {
                'value': f'{open_dec} / {closed_dec}',
                'subtitle': t(
                    'framework.v2.gov.decisions.subtitle',
                    default='{open} open / {closed} closed',
                    open=open_dec, closed=closed_dec,
                ),
            },
            'meetings': {
                'value': f'{weekly_meetings + monthly_meetings}',
                'subtitle': t(
                    'framework.v2.gov.meetings.subtitle',
                    default='{w} weekly, {m} monthly (last 90 days)',
                    w=weekly_meetings, m=monthly_meetings,
                ),
            },
            'raci': {
                'value': (
                    t('framework.v2.gov.raci.complete', default='Complete')
                    if raci_total > 0 else
                    t('framework.v2.gov.raci.empty', default='Empty')
                ),
                'subtitle': t(
                    'framework.v2.gov.raci.subtitle',
                    default='{n} activities mapped',
                    n=raci_total,
                ),
            },
            'audit_log': {
                'value': str(audit_month),
                'subtitle': t(
                    'framework.v2.gov.audit_log.subtitle',
                    default='entries this month',
                ),
            },
        }

    # ------------------------------------------------------------------
    # Compute pipeline stage health (Part 1 metrics + Part 6 trend)
    # ------------------------------------------------------------------
    def _compute_stage_health(self):
        t = self.tr
        c = get_connection().cursor()

        def one(sql, params=()):
            try:
                row = c.execute(sql, params).fetchone()
            except Exception:
                return 0
            return int((row[0] if row else 0) or 0)

        # --- Audit ---------------------------------------------------------
        audit_count = one('SELECT COUNT(*) FROM km_audit_knowledge_map')
        audit_count_prev = one(
            "SELECT COUNT(*) FROM km_audit_knowledge_map "
            "WHERE COALESCE(created_at, '') < date('now', '-30 days')"
        )
        audit = {
            'status': 'healthy' if audit_count > 0 else 'action_required',
            'metric_value': audit_count,
            'metric_label': t(
                'framework.v2.metric.audit_entries',
                default='entries in knowledge map',
            ),
            'trend': self._trend(audit_count, audit_count_prev),
        }

        # --- Strategy ------------------------------------------------------
        try:
            active = get_active_strategy()
        except Exception:
            active = None
        if active:
            strategy = {
                'status': 'healthy',
                'metric_value': 1,
                'metric_label': t(
                    'framework.v2.metric.active_strategy',
                    default='active strategy',
                ),
                'trend': self._trend(1, 1),
            }
        else:
            draft_count = one(
                "SELECT COUNT(*) FROM km_strategies WHERE LOWER(COALESCE(status,''))='draft'"
            )
            if draft_count > 0:
                strategy = {
                    'status': 'attention',
                    'metric_value': draft_count,
                    'metric_label': t(
                        'framework.v2.metric.draft_strategies',
                        default='draft strategies',
                    ),
                    'trend': self._trend(draft_count, draft_count),
                }
            else:
                strategy = {
                    'status': 'action_required',
                    'metric_value': 0,
                    'metric_label': t(
                        'framework.v2.metric.no_strategy',
                        default='no strategy yet',
                    ),
                    'trend': self._trend(0, 0),
                }

        # --- Capture -------------------------------------------------------
        published = (
            one("SELECT COUNT(*) FROM knowledge_assets WHERE status='Published'")
            + one("SELECT COUNT(*) FROM processes WHERE status='Published'")
        )
        published_prev = (
            one(
                "SELECT COUNT(*) FROM knowledge_assets "
                "WHERE status='Published' AND COALESCE(published_at, created_at, '') < date('now', '-30 days')"
            )
            + one(
                "SELECT COUNT(*) FROM processes "
                "WHERE status='Published' AND COALESCE(published_at, created_at, '') < date('now', '-30 days')"
            )
        )
        if published > 0:
            capture = {
                'status': 'healthy',
                'metric_value': published,
                'metric_label': t(
                    'framework.v2.metric.published_assets',
                    default='published assets',
                ),
                'trend': self._trend(published, published_prev),
            }
        else:
            drafts = (
                one("SELECT COUNT(*) FROM knowledge_assets WHERE status='Draft'")
                + one("SELECT COUNT(*) FROM processes WHERE status='Draft'")
            )
            if drafts > 0:
                capture = {
                    'status': 'attention',
                    'metric_value': drafts,
                    'metric_label': t(
                        'framework.v2.metric.draft_only',
                        default='drafts only',
                    ),
                    'trend': self._trend(drafts, drafts),
                }
            else:
                capture = {
                    'status': 'action_required',
                    'metric_value': 0,
                    'metric_label': t(
                        'framework.v2.metric.nothing_captured',
                        default='nothing captured',
                    ),
                    'trend': self._trend(0, 0),
                }

        # --- Repository (search feedback success rate) --------------------
        success_rate = None
        prev_success_rate = None
        try:
            row = c.execute(
                """
                SELECT COALESCE(SUM(CASE WHEN solved=1 THEN 1 ELSE 0 END),0), COUNT(*)
                  FROM search_feedback
                """
            ).fetchone()
            if row and row[1]:
                success_rate = (row[0] / row[1]) * 100.0
            row_prev = c.execute(
                """
                SELECT COALESCE(SUM(CASE WHEN solved=1 THEN 1 ELSE 0 END),0), COUNT(*)
                  FROM search_feedback
                 WHERE COALESCE(created_at,'') < date('now','-30 days')
                """
            ).fetchone()
            if row_prev and row_prev[1]:
                prev_success_rate = (row_prev[0] / row_prev[1]) * 100.0
        except Exception:
            success_rate = None
            prev_success_rate = None

        if success_rate is None:
            repository = {
                'status': 'no_data',
                'metric_value': '—',
                'metric_label': t(
                    'framework.v2.metric.no_search_feedback',
                    default='no search feedback',
                ),
                'trend': self._trend(0, 0),
            }
        else:
            if success_rate > 70:
                rep_status = 'healthy'
            elif success_rate > 40:
                rep_status = 'attention'
            else:
                rep_status = 'action_required'
            repository = {
                'status': rep_status,
                'metric_value': f'{success_rate:.0f}%',
                'metric_label': t(
                    'framework.v2.metric.search_success',
                    default='search success',
                ),
                'trend': self._trend(
                    int(success_rate),
                    int(prev_success_rate or success_rate),
                ),
            }

        # --- Sharing -------------------------------------------------------
        active_communities = one(
            'SELECT COUNT(*) FROM km_community_groups WHERE is_active=1'
        )
        active_routines = one(
            "SELECT COUNT(*) FROM km_contribution_routines WHERE status IN ('Active','Planned')"
        )
        active_routines_prev = one(
            "SELECT COUNT(*) FROM km_contribution_routines "
            "WHERE status IN ('Active','Planned') "
            "AND COALESCE(created_at,'') < date('now','-30 days')"
        )
        if active_communities > 0 and active_routines > 0:
            sharing_status = 'healthy'
        elif active_communities > 0 or active_routines > 0:
            sharing_status = 'attention'
        else:
            sharing_status = 'action_required'
        sharing = {
            'status': sharing_status,
            'metric_value': active_routines,
            'metric_label': t(
                'framework.v2.metric.contribution_routines',
                default='contribution routines',
            ),
            'trend': self._trend(active_routines, active_routines_prev),
        }

        # --- Improvement ---------------------------------------------------
        kpi_count = one('SELECT COUNT(*) FROM km_kpi_actuals')
        kpi_count_prev = one(
            "SELECT COUNT(*) FROM km_kpi_actuals "
            "WHERE COALESCE(period_end, period_start, '') < date('now', '-30 days')"
        )
        if kpi_count > 0:
            improvement = {
                'status': 'healthy',
                'metric_value': kpi_count,
                'metric_label': t(
                    'framework.v2.metric.kpi_readings',
                    default='KPI readings logged',
                ),
                'trend': self._trend(kpi_count, kpi_count_prev),
            }
        else:
            improvement = {
                'status': 'action_required',
                'metric_value': 0,
                'metric_label': t(
                    'framework.v2.metric.no_kpi',
                    default='no KPI data',
                ),
                'trend': self._trend(0, 0),
            }

        return {
            'audit': audit,
            'strategy': strategy,
            'capture': capture,
            'repository': repository,
            'sharing': sharing,
            'improvement': improvement,
        }

    # Trend computation: returns dict with arrow/text/color (Part 6).
    # Text is intentionally compact ("+8", "-3", "no change") so the pipeline
    # cards stay narrow enough to fit all six stages on a 1400px window.
    def _trend(self, current, previous):
        t = self.tr
        muted = get_theme_color('secondary', '#6c757d')
        success = get_theme_color('success', '#28a745')
        danger = get_theme_color('danger', '#dc3545')
        try:
            current = int(current or 0)
            previous = int(previous or 0)
        except (TypeError, ValueError):
            return {'arrow': '→', 'text': '', 'color': muted}
        delta = current - previous
        if delta == 0:
            return {
                'arrow': '→',
                'text': t('framework.v2.trend.no_change', default='no change'),
                'color': muted,
            }
        if delta > 0:
            return {
                'arrow': '↑',
                'text': t('framework.v2.trend.up', default='+{n}', n=delta),
                'color': success,
            }
        return {
            'arrow': '↓',
            'text': t('framework.v2.trend.down', default='{n}', n=delta),
            'color': danger,
        }

    # ------------------------------------------------------------------
    # Stage Details section (Part 5 + Part 7 + Part 8)
    # ------------------------------------------------------------------
    def _build_details_section(self, parent):
        t = self.tr
        section = ttk.Frame(parent)
        section.grid_columnconfigure(0, weight=1)

        ttk.Label(
            section,
            text=t('framework.details.title', default='Stage Details'),
            font=SECTION_FONT,
        ).grid(row=0, column=0, sticky='w')

        grid = ttk.Frame(section)
        grid.grid(row=1, column=0, sticky='ew', pady=(8, 0))
        grid.grid_columnconfigure(0, weight=1, uniform='detail')
        grid.grid_columnconfigure(1, weight=1, uniform='detail')

        self.framework_detail_cards = {}

        for idx, stage in enumerate(STAGES):
            row = idx // 2
            col = idx % 2
            card = self._create_detail_card(grid, stage)
            card['frame'].grid(row=row, column=col, sticky='nsew', padx=6, pady=6)
            self.framework_detail_cards[stage['key']] = card

        return section

    def _create_detail_card(self, parent, stage):
        t = self.tr

        title = t(stage['name_key'], default=stage['name_default'])
        frame = ttk.LabelFrame(parent, text=f"{stage['icon']}  {title}", padding=12)
        frame.grid_columnconfigure(0, weight=1)

        # Header row: badge + tooltip "?" icon (Part 7).
        head_row = ttk.Frame(frame)
        head_row.grid(row=0, column=0, sticky='ew')
        head_row.grid_columnconfigure(2, weight=1)

        badge_holder = ttk.Frame(head_row)
        badge_holder.grid(row=0, column=0, sticky='w')
        badge = create_status_badge(badge_holder, 'Draft', tr_func=t)
        badge.pack(side='left')

        # Use the shared theme-aware help button helper so the foreground
        # and background adapt to the active theme.
        help_lbl = create_help_button(
            head_row,
            on_click=lambda key=stage['key']: self._show_health_tooltip(key),
        )
        help_lbl.grid(row=0, column=1, sticky='w', padx=(8, 0))

        # Metric labels — each is clickable to drill down (Part 5).
        # ``tk.Label`` doesn't auto-pick up the active ttk theme so we
        # explicitly set bg+fg from the palette; otherwise the label
        # renders on a system-default grey rectangle in dark mode.
        palette = _framework_card_palette()
        metric_vars = []
        metric_labels = []
        for i in range(4):
            var = tk.StringVar(value='')
            lbl = tk.Label(
                frame,
                textvariable=var,
                font=BODY_FONT,
                wraplength=320,
                justify='left',
                anchor='w',
                bg=palette['bg'],
                fg=palette['link_fg'],
                cursor='hand2',
            )
            lbl.grid(row=1 + i, column=0, sticky='w', pady=(4 if i == 0 else 0, 0))
            metric_vars.append(var)
            metric_labels.append(lbl)

        watch_var = tk.StringVar(value='')
        watch_lbl = tk.Label(
            frame,
            textvariable=watch_var,
            font=SMALL_FONT,
            bg=palette['bg'],
            fg=get_theme_color('warning', '#fd7e14'),
            wraplength=320,
            justify='left',
            anchor='w',
        )
        watch_lbl.grid(row=5, column=0, sticky='ew', pady=(8, 0))

        rec_var = tk.StringVar(value='')
        rec_lbl = tk.Label(
            frame,
            textvariable=rec_var,
            font=SMALL_FONT,
            bg=palette['bg'],
            fg=palette['muted'],
            wraplength=320,
            justify='left',
            anchor='w',
        )
        rec_lbl.grid(row=6, column=0, sticky='ew', pady=(2, 6))

        page_name = stage['page']
        action_btn = ttk.Button(
            frame,
            text=t('framework.action.open', default='Open'),
            command=lambda name=page_name, key=stage['key']: self._navigate_stage(
                key, name, stage.get('tab')
            ),
        )
        action_btn.grid(row=7, column=0, sticky='w')

        return {
            'frame': frame,
            'stage': stage,
            'badge_holder': badge_holder,
            'badge': badge,
            'help_lbl': help_lbl,
            'metric_vars': metric_vars,
            'metric_labels': metric_labels,
            'watch_var': watch_var,
            'watch_lbl': watch_lbl,
            'rec_var': rec_var,
            'rec_lbl': rec_lbl,
            'action_btn': action_btn,
        }

    def _compute_stage_details(self):
        t = self.tr
        c = get_connection().cursor()

        def one(sql, params=()):
            try:
                row = c.execute(sql, params).fetchone()
            except Exception:
                return 0
            return int((row[0] if row else 0) or 0)

        def fone(sql, params=()):
            try:
                row = c.execute(sql, params).fetchone()
            except Exception:
                return None
            return (row[0] if row else None)

        # --- Audit ---------------------------------------------------------
        km_count = one('SELECT COUNT(*) FROM km_audit_knowledge_map')
        risk_count = one('SELECT COUNT(*) FROM km_audit_risk_register')
        q_count = one('SELECT COUNT(*) FROM km_audit_questionnaire_responses')
        # Latest questionnaire age in months for advice text.
        last_q = fone(
            "SELECT MAX(COALESCE(submitted_at, created_at)) FROM km_audit_questionnaire_responses"
        )
        last_q_months = self._months_since(last_q)
        audit_health = self._audit_health(km_count, risk_count, last_q_months)
        audit = {
            'health': audit_health,
            'metrics': [
                (
                    t('framework.details.audit.knowledge_map',
                      default='Knowledge map entries: {n}', n=km_count),
                    'Knowledge Audit', 'Knowledge Map',
                ),
                (
                    t('framework.details.audit.risk_register',
                      default='Risk register entries: {n}', n=risk_count),
                    'Knowledge Audit', 'Risk Register',
                ),
                (
                    t('framework.details.audit.questionnaire',
                      default='Questionnaire responses: {n}', n=q_count),
                    'Knowledge Audit', 'Audit Questionnaire',
                ),
            ],
            'watch': (
                t('framework.details.audit.watch_no_map',
                  default='No knowledge map entries yet')
                if km_count == 0 else ''
            ),
            'recommendation': self._audit_advice(km_count, risk_count, last_q_months),
        }

        # --- Strategy ------------------------------------------------------
        try:
            active = get_active_strategy()
        except Exception:
            active = None
        if active:
            strategy_id = active.get('id')
            strategy_status_text = active.get('status') or 'Active'
            obj_count = one(
                'SELECT COUNT(*) FROM km_strategy_objectives WHERE strategy_id=?',
                (strategy_id,),
            )
            road_count = one(
                'SELECT COUNT(*) FROM km_strategy_roadmap_items WHERE strategy_id=?',
                (strategy_id,),
            )
            overdue_obj = one(
                "SELECT COUNT(*) FROM km_strategy_objectives "
                "WHERE strategy_id=? AND COALESCE(status,'')<>'Done' "
                "AND COALESCE(target_date,'')<>'' AND target_date < date('now')",
                (strategy_id,),
            )
            strategy_health = 'healthy' if overdue_obj == 0 else 'attention'
            strategy_watch = (
                t('framework.v2.details.strategy.watch_overdue',
                  default='{n} objectives are overdue', n=overdue_obj)
                if overdue_obj > 0 else ''
            )
        else:
            draft_count = one(
                "SELECT COUNT(*) FROM km_strategies WHERE LOWER(COALESCE(status,''))='draft'"
            )
            strategy_status_text = (
                t('framework.details.strategy.status_draft', default='Draft only')
                if draft_count > 0
                else t('framework.details.strategy.status_none', default='None')
            )
            obj_count = 0
            road_count = 0
            overdue_obj = 0
            strategy_health = 'attention' if draft_count > 0 else 'action_required'
            strategy_watch = t(
                'framework.details.strategy.watch_no_active',
                default='No active strategy',
            )

        strategy = {
            'health': strategy_health,
            'metrics': [
                (
                    t('framework.details.strategy.status',
                      default='Status: {s}', s=strategy_status_text),
                    'Strategy', None,
                ),
                (
                    t('framework.details.strategy.objectives',
                      default='Objectives: {n}', n=obj_count),
                    'Strategy', None,
                ),
                (
                    t('framework.details.strategy.roadmap',
                      default='Roadmap items: {n}', n=road_count),
                    'Strategy', None,
                ),
            ],
            'watch': strategy_watch,
            'recommendation': self._strategy_advice(active, obj_count, road_count, overdue_obj),
        }

        # --- Capture -------------------------------------------------------
        published_assets = one("SELECT COUNT(*) FROM knowledge_assets WHERE status='Published'")
        published_proc = one("SELECT COUNT(*) FROM processes WHERE status='Published'")
        draft_assets = one("SELECT COUNT(*) FROM knowledge_assets WHERE status='Draft'")
        draft_proc = one("SELECT COUNT(*) FROM processes WHERE status='Draft'")
        ur_assets = one("SELECT COUNT(*) FROM knowledge_assets WHERE status='Under Review'")
        ur_proc = one("SELECT COUNT(*) FROM processes WHERE status='Under Review'")
        published_total = published_assets + published_proc
        draft_total = draft_assets + draft_proc
        ur_total = ur_assets + ur_proc

        stale_drafts = one(
            "SELECT COUNT(*) FROM knowledge_assets "
            "WHERE status='Draft' AND COALESCE(updated_at, created_at) IS NOT NULL "
            "AND julianday('now') - julianday(COALESCE(updated_at, created_at)) > 30"
        ) + one(
            "SELECT COUNT(*) FROM processes "
            "WHERE status='Draft' AND COALESCE(updated_at, created_at) IS NOT NULL "
            "AND julianday('now') - julianday(COALESCE(updated_at, created_at)) > 30"
        )

        if published_total > 0:
            capture_health = 'healthy'
        elif draft_total > 0 or ur_total > 0:
            capture_health = 'attention'
        else:
            capture_health = 'action_required'

        capture = {
            'health': capture_health,
            'metrics': [
                (
                    t('framework.details.capture.published',
                      default='Published assets: {n}', n=published_total),
                    'Knowledge Assets', None,
                ),
                (
                    t('framework.details.capture.drafts',
                      default='Drafts pending: {n}', n=draft_total),
                    'Knowledge Assets', None,
                ),
                (
                    t('framework.details.capture.under_review',
                      default='Under review: {n}', n=ur_total),
                    'Knowledge Assets', None,
                ),
            ],
            'watch': (
                t('framework.details.capture.watch_stale',
                  default='{n} drafts older than 30 days', n=stale_drafts)
                if stale_drafts > 0 else ''
            ),
            'recommendation': self._capture_advice(
                published_total, draft_total, stale_drafts, ur_total
            ),
        }

        # --- Repository ----------------------------------------------------
        total_searches = one('SELECT COUNT(*) FROM search_feedback')
        success_rate_value = None
        try:
            row = c.execute(
                """
                SELECT COALESCE(SUM(CASE WHEN solved=1 THEN 1 ELSE 0 END),0), COUNT(*)
                  FROM search_feedback
                """
            ).fetchone()
            if row and row[1]:
                success_rate_value = (row[0] / row[1]) * 100.0
        except Exception:
            success_rate_value = None

        avg_retrieval = fone(
            'SELECT AVG(seconds_to_open) FROM retrieval_metrics WHERE seconds_to_open IS NOT NULL'
        )

        success_text = (
            f'{success_rate_value:.0f}%' if success_rate_value is not None else '—'
        )
        retrieval_text = (
            f'{float(avg_retrieval):.1f}s' if avg_retrieval is not None else '—'
        )

        if success_rate_value is None:
            repo_health = 'no_data'
            repo_watch = t('framework.details.repository.watch_no_feedback',
                           default='No search feedback recorded yet')
        elif success_rate_value < 50:
            repo_health = 'action_required'
            repo_watch = t('framework.details.repository.watch_low_success',
                           default='Low search success rate')
        elif success_rate_value < 70:
            repo_health = 'attention'
            repo_watch = ''
        else:
            repo_health = 'healthy'
            repo_watch = ''

        repository = {
            'health': repo_health,
            'metrics': [
                (
                    t('framework.details.repository.searches',
                      default='Total searches: {n}', n=total_searches),
                    'Search', None,
                ),
                (
                    t('framework.details.repository.success',
                      default='Search success rate: {v}', v=success_text),
                    'Search', None,
                ),
                (
                    t('framework.details.repository.retrieval',
                      default='Avg retrieval time: {v}', v=retrieval_text),
                    'Search', None,
                ),
            ],
            'watch': repo_watch,
            'recommendation': self._repository_advice(success_rate_value, total_searches),
        }

        # --- Sharing -------------------------------------------------------
        communities = one('SELECT COUNT(*) FROM km_community_groups WHERE is_active=1')
        active_routines = one(
            "SELECT COUNT(*) FROM km_contribution_routines WHERE status IN ('Active','Planned')"
        )
        onboarding_total = one(
            'SELECT COUNT(*) FROM km_onboarding_items WHERE is_active=1'
        )
        actor_total = one('SELECT COUNT(*) FROM actors')
        completed_progress = one(
            'SELECT COUNT(*) FROM km_actor_onboarding_progress'
        )
        denom = onboarding_total * actor_total
        if denom > 0:
            onboarding_pct = (completed_progress / denom) * 100.0
            onboarding_text = f'{onboarding_pct:.0f}%'
        else:
            onboarding_pct = 0.0
            onboarding_text = '—'
        recognition = one('SELECT COUNT(*) FROM km_recognition_entries')

        if communities > 0 and active_routines > 0:
            sharing_health = 'healthy'
        elif communities > 0 or active_routines > 0:
            sharing_health = 'attention'
        else:
            sharing_health = 'action_required'

        sharing = {
            'health': sharing_health,
            'metrics': [
                (
                    t('framework.details.sharing.communities',
                      default='Active communities: {n}', n=communities),
                    'Sharing & Culture', 'Communities',
                ),
                (
                    t('framework.details.sharing.routines',
                      default='Active routines: {n}', n=active_routines),
                    'Sharing & Culture', 'Contribution Routines',
                ),
                (
                    t('framework.details.sharing.onboarding',
                      default='Onboarding completion: {v}', v=onboarding_text),
                    'Sharing & Culture', 'Onboarding',
                ),
                (
                    t('framework.details.sharing.recognition',
                      default='Recognition entries: {n}', n=recognition),
                    'Sharing & Culture', 'Recognition',
                ),
            ],
            'watch': (
                t('framework.details.sharing.watch_no_community',
                  default='No active community')
                if communities == 0 else ''
            ),
            'recommendation': self._sharing_advice(
                communities, active_routines, onboarding_pct, recognition
            ),
        }

        # --- Improvement ---------------------------------------------------
        kpi_count = one('SELECT COUNT(*) FROM km_kpi_actuals')
        review_count = one('SELECT COUNT(*) FROM km_monthly_reviews')
        evidence_total = one('SELECT COUNT(*) FROM km_evidence_pack_checks')
        evidence_done = one(
            'SELECT COUNT(*) FROM km_evidence_pack_checks WHERE is_satisfied=1'
        )
        if evidence_total > 0:
            evidence_text = f'{evidence_done}/{evidence_total}'
            evidence_pct = (evidence_done / evidence_total) * 100.0
        else:
            evidence_text = '—'
            evidence_pct = 0.0

        if kpi_count > 0 and review_count > 0:
            improve_health = 'healthy'
        elif kpi_count > 0 or review_count > 0:
            improve_health = 'attention'
        else:
            improve_health = 'action_required'

        improvement = {
            'health': improve_health,
            'metrics': [
                (
                    t('framework.details.improvement.kpi',
                      default='KPI readings: {n}', n=kpi_count),
                    'Reports', 'KPI Dashboard',
                ),
                (
                    t('framework.details.improvement.reviews',
                      default='Monthly reviews: {n}', n=review_count),
                    'Reports', 'Monthly Review',
                ),
                (
                    t('framework.details.improvement.evidence',
                      default='Evidence pack: {v}', v=evidence_text),
                    'Reports', 'Evidence Pack',
                ),
            ],
            'watch': (
                t('framework.details.improvement.watch_no_kpi',
                  default='No KPI data recorded')
                if kpi_count == 0 else ''
            ),
            'recommendation': self._improvement_advice(
                kpi_count, review_count, evidence_pct
            ),
        }

        return {
            'audit': audit,
            'strategy': strategy,
            'capture': capture,
            'repository': repository,
            'sharing': sharing,
            'improvement': improvement,
        }

    # ------------------------------------------------------------------
    # Specific, data-driven advice helpers (Part 8)
    # ------------------------------------------------------------------
    def _months_since(self, iso_text):
        if not iso_text:
            return None
        try:
            from datetime import datetime
            for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d', '%Y-%m-%dT%H:%M:%S'):
                try:
                    dt = datetime.strptime(iso_text[:19], fmt)
                except ValueError:
                    continue
                else:
                    delta = utc_now() - dt
                    return int(delta.days / 30)
            return None
        except Exception:
            return None

    def _audit_health(self, km_count, risk_count, months_since_q):
        if km_count == 0:
            return 'action_required'
        if months_since_q is not None and months_since_q >= 12:
            return 'action_required'
        if km_count < 5 or risk_count < 3:
            return 'attention'
        if months_since_q is not None and months_since_q >= 6:
            return 'attention'
        return 'healthy'

    def _audit_advice(self, km_count, risk_count, months_since_q):
        t = self.tr
        if km_count == 0:
            return t(
                'framework.v2.advice.audit.empty',
                default='No knowledge map entries yet. Start by mapping your most critical knowledge and adding 3+ risk register entries.',
            )
        parts = []
        if months_since_q is not None:
            if months_since_q >= 12:
                parts.append(t(
                    'framework.v2.advice.audit.q_overdue',
                    default='Last questionnaire was {m} months ago — schedule a new one this month.',
                    m=months_since_q,
                ))
            elif months_since_q >= 4:
                parts.append(t(
                    'framework.v2.advice.audit.q_due_soon',
                    default='Last questionnaire was {m} months ago. Schedule the next one in {n} months.',
                    m=months_since_q, n=max(1, 6 - months_since_q),
                ))
        if risk_count < 3:
            parts.append(t(
                'framework.v2.advice.audit.add_risks',
                default='Consider adding {n} more risk register entries to improve coverage.',
                n=3 - risk_count,
            ))
        if km_count < 5:
            parts.append(t(
                'framework.v2.advice.audit.add_map',
                default='Add {n} more knowledge map entries to reach the recommended baseline of 5.',
                n=5 - km_count,
            ))
        if not parts:
            return t(
                'framework.v2.advice.all_good',
                default='All metrics on target. Keep up the good work!',
            )
        return ' '.join(parts)

    def _strategy_advice(self, active, obj_count, road_count, overdue):
        t = self.tr
        if not active:
            return t(
                'framework.v2.advice.strategy.empty',
                default='No active strategy. Create a draft, define 3-5 objectives, and submit for approval.',
            )
        parts = []
        if overdue > 0:
            parts.append(t(
                'framework.v2.advice.strategy.overdue',
                default='{n} objective(s) overdue — re-plan or close them out.',
                n=overdue,
            ))
        if obj_count < 3:
            parts.append(t(
                'framework.v2.advice.strategy.add_obj',
                default='Add {n} more objectives to reach a sound 3+ baseline.',
                n=3 - obj_count,
            ))
        if road_count == 0:
            parts.append(t(
                'framework.v2.advice.strategy.add_roadmap',
                default='Add roadmap items to translate objectives into deliverables.',
            ))
        if not parts:
            return t(
                'framework.v2.advice.all_good',
                default='All metrics on target. Keep up the good work!',
            )
        return ' '.join(parts)

    def _capture_advice(self, published, drafts, stale, under_review):
        t = self.tr
        if published == 0 and drafts == 0:
            return t(
                'framework.v2.advice.capture.empty',
                default='Nothing captured yet. Use the Capture Wizard to document your first asset.',
            )
        parts = []
        if stale > 0:
            parts.append(t(
                'framework.v2.advice.capture.stale',
                default='{n} drafts have been idle for over 30 days — finish them or retire them.',
                n=stale,
            ))
        if under_review > 5:
            parts.append(t(
                'framework.v2.advice.capture.review_backlog',
                default='{n} items waiting in review — assign reviewers to clear the backlog.',
                n=under_review,
            ))
        if drafts > published > 0 and drafts >= 5:
            parts.append(t(
                'framework.v2.advice.capture.publish_more',
                default='You have {d} drafts vs only {p} published — push the most mature drafts to publication.',
                d=drafts, p=published,
            ))
        if not parts:
            return t(
                'framework.v2.advice.all_good',
                default='All metrics on target. Keep up the good work!',
            )
        return ' '.join(parts)

    def _repository_advice(self, success, total_searches):
        t = self.tr
        if success is None:
            return t(
                'framework.v2.advice.repository.no_data',
                default='No search feedback yet. Encourage users to mark whether searches solved their question.',
            )
        if success < 50:
            return t(
                'framework.v2.advice.repository.low',
                default='Search success at {v}% is below 50%. Review failing queries and improve titles/tags on related assets.',
                v=int(success),
            )
        if success < 70:
            return t(
                'framework.v2.advice.repository.medium',
                default='Search success at {v}% is improving — target 70%+ by enriching tags on most-searched topics.',
                v=int(success),
            )
        if total_searches < 20:
            return t(
                'framework.v2.advice.repository.low_volume',
                default='Search volume is low ({n}). Promote the search bar in onboarding and team channels.',
                n=total_searches,
            )
        return t(
            'framework.v2.advice.all_good',
            default='All metrics on target. Keep up the good work!',
        )

    def _sharing_advice(self, communities, routines, onboarding_pct, recognition):
        t = self.tr
        parts = []
        if communities == 0:
            parts.append(t(
                'framework.v2.advice.sharing.no_community',
                default='No active community of practice — kick one off to centralize discussion.',
            ))
        if routines == 0:
            parts.append(t(
                'framework.v2.advice.sharing.no_routine',
                default='No active contribution routines — schedule a recurring sharing touchpoint.',
            ))
        if onboarding_pct < 50 and onboarding_pct > 0:
            parts.append(t(
                'framework.v2.advice.sharing.onboarding_low',
                default='Onboarding completion at {v}% — assign onboarding owners.',
                v=int(onboarding_pct),
            ))
        if recognition == 0 and (communities or routines):
            parts.append(t(
                'framework.v2.advice.sharing.no_recognition',
                default='Add recognition entries to reinforce contribution culture.',
            ))
        if not parts:
            return t(
                'framework.v2.advice.all_good',
                default='All metrics on target. Keep up the good work!',
            )
        return ' '.join(parts)

    def _improvement_advice(self, kpi_count, review_count, evidence_pct):
        t = self.tr
        if kpi_count == 0 and review_count == 0:
            return t(
                'framework.v2.advice.improvement.empty',
                default='No KPI readings or monthly reviews yet. Start with one KPI and one review this month.',
            )
        parts = []
        if kpi_count == 0:
            parts.append(t(
                'framework.v2.advice.improvement.no_kpi',
                default='Record your first KPI reading to enable trend analysis.',
            ))
        if review_count == 0:
            parts.append(t(
                'framework.v2.advice.improvement.no_review',
                default='Run your first monthly review to surface insights and actions.',
            ))
        if evidence_pct < 100 and evidence_pct > 0:
            parts.append(t(
                'framework.v2.advice.improvement.evidence',
                default='Evidence pack at {v}%. Close the remaining items for compliance readiness.',
                v=int(evidence_pct),
            ))
        if not parts:
            return t(
                'framework.v2.advice.all_good',
                default='All metrics on target. Keep up the good work!',
            )
        return ' '.join(parts)

    # ------------------------------------------------------------------
    # Quick Actions section — role-aware contextual actions (Part 10)
    # ------------------------------------------------------------------
    def _build_quick_actions(self, parent):
        section = ttk.Frame(parent)
        section.grid_columnconfigure(0, weight=1)

        self.framework_quick_section = section
        self._build_quick_actions_content(section)
        return section

    def _build_quick_actions_content(self, section):
        t = self.tr
        # Clear any previous content (refresh-friendly).
        for w in section.winfo_children():
            try:
                w.destroy()
            except tk.TclError:
                pass

        actions = self._compute_contextual_actions()
        if not actions:
            # Hide the section entirely when nothing needs doing.
            return

        ttk.Label(
            section,
            text=t('framework.v2.quick_actions.title', default='What needs your attention'),
            font=SECTION_FONT,
        ).grid(row=0, column=0, sticky='w')

        bar = ttk.Frame(section)
        bar.grid(row=1, column=0, sticky='ew', pady=(8, 0))

        for label, callback, style in actions:
            if tb is not None:
                btn = tb.Button(bar, text=label, command=callback, bootstyle=style)
            else:
                btn = ttk.Button(bar, text=label, command=callback)
            btn.pack(side='left', padx=4)

    def _compute_contextual_actions(self):
        t = self.tr
        c = get_connection().cursor()

        def one(sql, params=()):
            try:
                row = c.execute(sql, params).fetchone()
            except Exception:
                return 0
            return int((row[0] if row else 0) or 0)

        actor_id = getattr(self, 'current_user_actor_id', None) or 0

        my_drafts = one(
            "SELECT COUNT(*) FROM knowledge_assets WHERE owner_actor_id=? AND status='Draft'",
            (actor_id,),
        )
        my_drafts += one(
            "SELECT COUNT(*) FROM processes WHERE owner_actor_id=? AND status='Draft'",
            (actor_id,),
        )

        overdue_reviews = one(
            "SELECT COUNT(*) FROM knowledge_assets "
            "WHERE status='Under Review' AND validator_actor_id=? "
            "AND COALESCE(updated_at, created_at) IS NOT NULL "
            "AND julianday('now') - julianday(COALESCE(updated_at, created_at)) > 14",
            (actor_id,),
        )

        new_feedback = one(
            "SELECT COUNT(*) FROM km_feedback_entries "
            "WHERE LOWER(COALESCE(status,''))='open' "
            "AND COALESCE(created_at, '') >= date('now', '-7 days')"
        )

        kpi_recent = one(
            "SELECT COUNT(*) FROM km_kpi_actuals "
            "WHERE COALESCE(period_end, period_start, created_at, '') >= date('now', '-30 days')"
        )

        actions = []

        if my_drafts > 0:
            actions.append((
                t(
                    'framework.v2.quick.continue_drafts',
                    default='✏️ Continue {n} drafts',
                    n=my_drafts,
                ),
                lambda: self.show_page('My Tasks'),
                'primary',
            ))
        if overdue_reviews > 0:
            actions.append((
                t(
                    'framework.v2.quick.review_overdue',
                    default='⏰ Review {n} overdue items',
                    n=overdue_reviews,
                ),
                lambda: self._navigate_to_page_tab('Review & Approve', 'Validation Queue'),
                'warning',
            ))
        if new_feedback > 0:
            actions.append((
                t(
                    'framework.v2.quick.new_feedback',
                    default='💬 Read {n} new feedback',
                    n=new_feedback,
                ),
                lambda: self._navigate_to_page_tab('Sharing & Culture', 'Feedback / Improvement'),
                'info',
            ))
        if kpi_recent > 0:
            actions.append((
                t(
                    'framework.v2.quick.view_report',
                    default="📊 View this month's report",
                ),
                lambda: self._navigate_to_page_tab('Reports', 'Monthly Review'),
                'success',
            ))

        return actions

    # ------------------------------------------------------------------
    # Navigation helpers
    # ------------------------------------------------------------------
    def _navigate_to_page_tab(self, page_name, tab_name=None):
        """Navigate to ``page_name`` and select ``tab_name`` if applicable."""
        try:
            self.show_page(page_name)
        except Exception:
            return

        if not tab_name:
            return

        # Map pages with their notebook + tab-id attributes.
        notebook_map = [
            ('ka_notebook', 'ka_tab_ids', '_ensure_ka_tab_built'),
            ('sharing_notebook', 'sharing_tabs', None),
            ('governance_notebook', 'governance_tab_ids', '_ensure_governance_tab_built'),
            ('rep_notebook', 'rep_tab_ids', '_ensure_reports_tab_built'),
            ('admin_notebook', 'admin_tab_ids', None),
        ]
        for nb_attr, ids_attr, ensure_attr in notebook_map:
            nb = getattr(self, nb_attr, None)
            ids = getattr(self, ids_attr, None)
            if nb is None or ids is None:
                continue
            tab_id = None
            if isinstance(ids, dict):
                # ``sharing_tabs`` maps key → ScrollableFrame; we need tabs by index.
                if ids_attr == 'sharing_tabs':
                    if tab_name in ids:
                        scroll = ids[tab_name]
                        try:
                            tab_id = nb.tabs()[list(ids.keys()).index(tab_name)]
                        except Exception:
                            tab_id = None
                else:
                    tab_id = ids.get(tab_name)
            if tab_id:
                try:
                    if ensure_attr and hasattr(self, ensure_attr):
                        getattr(self, ensure_attr)(tab_name)
                    nb.select(tab_id)
                except Exception:
                    pass
                return

    def _navigate_stage(self, stage_key, page_name, tab_name):
        self._navigate_to_page_tab(page_name, tab_name)

    # ------------------------------------------------------------------
    # Help popups (Part 7 + Part 11)
    # ------------------------------------------------------------------
    def _show_framework_help_popup(self):
        t = self.tr
        title = t('framework.v2.help.title', default='How Framework Health works')
        body = t(
            'framework.v2.help.body',
            default=(
                'This page tracks the health of your KM lifecycle across six stages.\n\n'
                'Each stage represents a major activity in knowledge management:\n\n'
                '🔍 Audit — Identifying critical knowledge and gaps\n'
                '🎯 Strategy — Setting direction and priorities\n'
                '✏️ Capture — Documenting knowledge as assets\n'
                '📂 Repository — Organizing and finding knowledge\n'
                '🤝 Sharing — Spreading knowledge through teams\n'
                '📈 Improvement — Measuring and refining\n\n'
                'Health status reflects how well each stage is operating:\n'
                '✓ Healthy — Targets met, on track\n'
                '⚠ At Risk — Some targets missed, needs attention\n'
                '⛔ Critical — Major issues requiring action\n\n'
                'Click any stage to drill down and take action.'
            ),
        )
        self._show_help_popup(title, body)

    def _show_health_tooltip(self, stage_key):
        t = self.tr
        descriptors = {
            'audit': (
                t('framework.v2.tip.audit.title', default='Audit health criteria'),
                t(
                    'framework.v2.tip.audit.body',
                    default=(
                        'This stage is Healthy when:\n'
                        '✓ Knowledge map has 5+ entries\n'
                        '✓ Risk register has 3+ entries\n'
                        '✓ Latest audit questionnaire was completed within 6 months\n\n'
                        "Audit becomes 'At Risk' if any target is missed for 60+ days.\n"
                        "Audit becomes 'Critical' if questionnaire is over 12 months old."
                    ),
                ),
            ),
            'strategy': (
                t('framework.v2.tip.strategy.title', default='Strategy health criteria'),
                t(
                    'framework.v2.tip.strategy.body',
                    default=(
                        'This stage is Healthy when:\n'
                        '✓ One strategy is active (not draft)\n'
                        '✓ No objectives are overdue\n'
                        '✓ Roadmap has at least one item\n\n'
                        "Becomes 'At Risk' if a draft exists or objectives slip.\n"
                        "Becomes 'Critical' if no strategy is recorded."
                    ),
                ),
            ),
            'capture': (
                t('framework.v2.tip.capture.title', default='Capture health criteria'),
                t(
                    'framework.v2.tip.capture.body',
                    default=(
                        'This stage is Healthy when:\n'
                        '✓ At least one asset is published\n'
                        '✓ Drafts older than 30 days are below 5\n\n'
                        "'At Risk' when only drafts exist; 'Critical' when nothing is captured."
                    ),
                ),
            ),
            'repository': (
                t('framework.v2.tip.repository.title', default='Repository health criteria'),
                t(
                    'framework.v2.tip.repository.body',
                    default=(
                        'This stage is Healthy when:\n'
                        '✓ Search success rate above 70%\n'
                        '✓ Search feedback is being recorded\n\n'
                        "'At Risk' between 40-70%; 'Critical' under 40% or no feedback at all."
                    ),
                ),
            ),
            'sharing': (
                t('framework.v2.tip.sharing.title', default='Sharing health criteria'),
                t(
                    'framework.v2.tip.sharing.body',
                    default=(
                        'This stage is Healthy when:\n'
                        '✓ At least one active community of practice\n'
                        '✓ At least one active contribution routine\n\n'
                        "'At Risk' if only one of those exists; 'Critical' if neither."
                    ),
                ),
            ),
            'improvement': (
                t('framework.v2.tip.improvement.title', default='Improvement health criteria'),
                t(
                    'framework.v2.tip.improvement.body',
                    default=(
                        'This stage is Healthy when:\n'
                        '✓ KPI readings are being recorded\n'
                        '✓ Monthly reviews are taking place\n'
                        '✓ Evidence pack items are being closed\n\n'
                        "'At Risk' if either KPI or review is missing; 'Critical' if both."
                    ),
                ),
            ),
        }
        title, body = descriptors.get(
            stage_key,
            (t('framework.v2.tip.generic.title', default='Health criteria'), ''),
        )
        self._show_help_popup(title, body)

    def _show_help_popup(self, title, body):
        # Anchor the Toplevel to the actual top-level window so geometry
        # and grab_set work even when ``self`` is a mixin host.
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

        ttk.Label(
            outer,
            text=title,
            font=('Segoe UI', 13, 'bold'),
        ).pack(anchor='w', pady=(0, 8))

        ttk.Separator(outer, orient='horizontal').pack(fill='x', pady=(0, 8))

        # ttk.Frame has no ``-background`` option, so look up the themed
        # frame background via ttk.Style — falling back to the popup's own
        # bg if the lookup returns nothing. (Previously this raised a
        # silent TclError, which is why clicking "?" appeared to do nothing.)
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
            height=18,
            width=64,
            relief='flat',
            borderwidth=0,
            font=BODY_FONT,
            background=bg_color,
        )
        text.insert('1.0', body or '')
        text.configure(state='disabled')
        text.pack(fill='both', expand=True)

        ttk.Button(
            outer,
            text=self.tr('framework.v2.help.close', default='Close'),
            command=popup.destroy,
        ).pack(anchor='e', pady=(10, 0))

        popup.update_idletasks()
        try:
            x = parent.winfo_rootx() + 80
            y = parent.winfo_rooty() + 80
            popup.geometry(f'+{x}+{y}')
        except Exception:
            pass

        # Bring the popup to the front and give it focus — without these
        # the window may appear behind the main app on some platforms,
        # which is why clicking the "?" button looked like it did nothing.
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
        # Allow Escape to close, just like Cancel.
        popup.bind('<Escape>', lambda _e: popup.destroy())

    # ------------------------------------------------------------------
    # Refresh
    # ------------------------------------------------------------------
    def refresh_framework_page(self):
        if not hasattr(self, 'framework_stage_cards'):
            return
        t = self.tr

        try:
            health = self._compute_stage_health()
        except Exception:
            health = {}

        palette = _framework_card_palette()

        for key, card in self.framework_stage_cards.items():
            data = health.get(key) or {
                'status': 'no_data',
                'metric_value': '—',
                'metric_label': '',
                'trend': {'arrow': '→', 'text': '', 'color': palette['muted']},
            }
            status = data.get('status', 'no_data')
            card['_status'] = status
            badge_icon, _, badge_bg, badge_fg = _STATUS_BADGE.get(
                status, _STATUS_BADGE['no_data']
            )
            status_key, status_default = _STATUS_TEXT_KEYS.get(
                status, _STATUS_TEXT_KEYS['no_data']
            )
            badge_text = f'{badge_icon} {t(status_key, default=status_default)}'
            try:
                card['status_badge'].configure(
                    text=badge_text,
                    bg=badge_bg,
                    fg=badge_fg,
                )
            except tk.TclError:
                pass

            card['metric_value_var'].set(str(data.get('metric_value', '—')))
            card['metric_text_var'].set(data.get('metric_label', ''))

            trend = data.get('trend') or {}
            arrow = trend.get('arrow', '→')
            text = trend.get('text', '')
            # Compact format "+8 ↑" / "no change →" — keeps cards narrow.
            trend_text = f'{text} {arrow}'.strip() if text else ''
            card['trend_var'].set(trend_text)
            try:
                card['trend_lbl'].configure(fg=trend.get('color', palette['muted']))
            except tk.TclError:
                pass

            # Highlight healthy cards (Part 12 — make healthy stand out).
            # The "no_data" stage uses the theme's neutral background — not
            # a hardcoded white — so the 4th card stays legible in dark mode.
            target_bg = palette['healthy_bg'] if status == 'healthy' else palette['bg']
            target_border = (
                palette['healthy_border'] if status == 'healthy' else palette['border']
            )
            try:
                card['frame'].configure(
                    bg=target_bg,
                    highlightbackground=target_border,
                )
                for w in card['children']:
                    if w is card['status_badge']:
                        continue
                    try:
                        w.configure(bg=target_bg)
                    except tk.TclError:
                        pass
            except tk.TclError:
                pass

        if hasattr(self, 'framework_detail_cards'):
            try:
                details = self._compute_stage_details()
            except Exception:
                details = {}
            self._refresh_detail_cards(details)

        # Refresh governance mini-cards.
        if hasattr(self, 'framework_gov_cards'):
            try:
                gov = self._compute_governance_metrics()
            except Exception:
                gov = {}
            for key, card in self.framework_gov_cards.items():
                data = gov.get(key) or {'value': '—', 'subtitle': ''}
                card['value_var'].set(str(data.get('value', '—')))
                card['sub_var'].set(str(data.get('subtitle', '')))

        # Rebuild contextual quick actions.
        if hasattr(self, 'framework_quick_section'):
            try:
                self._build_quick_actions_content(self.framework_quick_section)
            except Exception:
                pass

    def _refresh_detail_cards(self, details):
        t = self.tr
        palette = _framework_card_palette()
        for key, card in self.framework_detail_cards.items():
            data = details.get(key) or {}
            health = data.get('health', 'attention')
            badge_label, badge_style = _DETAIL_BADGE.get(
                health, _DETAIL_BADGE['attention']
            )
            try:
                card['badge'].destroy()
            except Exception:
                pass
            new_badge = create_status_badge(card['badge_holder'], badge_style, tr_func=t)
            new_badge.configure(text=t(badge_label, default=badge_label.split('.')[-1].title()))
            new_badge.pack(side='left')
            card['badge'] = new_badge

            metrics = data.get('metrics') or []
            for i, var in enumerate(card['metric_vars']):
                lbl = card['metric_labels'][i]
                # Unbind old click handler before re-binding.
                try:
                    lbl.unbind('<Button-1>')
                except tk.TclError:
                    pass

                if i < len(metrics):
                    entry = metrics[i]
                    if isinstance(entry, tuple) and len(entry) == 3:
                        text, page, tab = entry
                    else:
                        text, page, tab = (str(entry), None, None)
                    var.set(text)
                    lbl.grid()
                    if page:
                        # Make metric clickable + underlined accent (Part 5).
                        lbl.configure(
                            bg=palette['bg'],
                            fg=palette['link_fg'],
                            cursor='hand2',
                            font=('Segoe UI', 10, 'underline'),
                        )

                        def _make_handler(p=page, tb_=tab):
                            return lambda _e: self._navigate_to_page_tab(p, tb_)

                        lbl.bind('<Button-1>', _make_handler())
                    else:
                        lbl.configure(
                            bg=palette['bg'],
                            fg=palette['fg'],
                            cursor='',
                            font=BODY_FONT,
                        )
                else:
                    var.set('')
                    lbl.grid_remove()

            watch = data.get('watch') or ''
            if watch:
                color = (
                    get_theme_color('danger', '#dc3545') if health == 'action_required'
                    else get_theme_color('warning', '#fd7e14')
                )
                card['watch_var'].set(f'⚠️ {watch}')
                card['watch_lbl'].configure(bg=palette['bg'], fg=color)
                card['watch_lbl'].grid()
            else:
                card['watch_var'].set('')
                card['watch_lbl'].grid_remove()

            rec = data.get('recommendation') or ''
            if rec:
                card['rec_var'].set(rec)
                card['rec_lbl'].configure(bg=palette['bg'], fg=palette['muted'])
                card['rec_lbl'].grid()
            else:
                card['rec_var'].set('')
                card['rec_lbl'].grid_remove()
