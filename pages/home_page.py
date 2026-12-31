from data.clock import utc_now
import json
from tkinter import ttk
import tkinter as tk
from datetime import date, datetime, timedelta

import ttkbootstrap as tb

from services.process_service import get_connection
from rendering.widgets import bind_mousewheel
from ui_components.scrollable_frame import ScrollableFrame
from ui_components.design_system import (
    BODY_FONT,
    BUTTON_PAD_X,
    PAGE_PAD_X,
    PAGE_PAD_Y,
    SECTION_GAP,
    SECTION_FONT,
    SMALL_FONT,
    SUBTITLE_FONT,
    create_data_table,
    create_empty_state,
    create_info_banner,
    create_metric_card,
    create_page_header,
    create_section_header,
    _attach_tooltip,
)


_BANNER_ICONS = {
    'info': 'ℹ️',
    'success': '✅',
    'warning': '⚠️',
    'danger': '🔴',
}


# Map raw audit_log.action values to translation key suffixes for the
# "Recent Activity" table. Falls back to title-casing the raw value when
# no entry is found.
_ACTION_KEY_MAP = {
    'CREATE': 'created',
    'UPDATE': 'updated',
    'DELETE': 'deleted',
    'DISPOSE': 'disposed',
    'ROLE_CHANGE': 'role_changed',
    'STATUS': 'status_changed',
}

# Map raw entity_type values to translation key suffixes (mirrored in
# the localization file). Falls back to title-cased entity name.
_ENTITY_KEY_MAP = {
    'knowledge_asset': 'knowledge_asset',
    'process': 'process',
    'task': 'task',
    'actor': 'actor',
    'km_strategy': 'strategy',
    'km_strategy_objectives': 'objective',
    'km_objective': 'objective',
    'km_strategy_candidate': 'strategy_candidate',
    'km_strategy_review_log': 'strategy_review',
    'km_feedback_entry': 'feedback',
    'km_feedback_promotion': 'feedback_promotion',
    'km_improvement_action': 'improvement_action',
    'km_audit_input': 'audit_input',
    'adr_content': 'knowledge_asset',
    'ka_content': 'knowledge_asset',
    'sop_content': 'knowledge_asset',
    'faq_content': 'knowledge_asset',
    'checklist_content': 'knowledge_asset',
    'aar_content': 'knowledge_asset',
}

# ITEM_EVENT.event_type → translation key suffix.
_EVENT_TYPE_KEY_MAP = {
    'approval': 'approved',
    'submission': 'submitted',
    'access_change': 'access_modified',
    'review_completed': 'reviewed',
    'publish': 'published',
    'reject': 'rejected',
    'return_for_changes': 'returned_for_changes',
    'archive': 'archived',
}

# Activity filter dropdown values (all/created/updated/approved/disposed).
_FILTER_VALUES = ('all', 'created', 'updated', 'approved', 'disposed')


class HomePage:
    def __init__(self, app):
        self.app = app
        self._greeting_container = None
        self._quick_actions_container = None
        self._attention_container = None
        self._metrics_container = None
        self._activity_container = None
        self._whats_new_container = None
        self._refresh_status_var = None
        self._auto_refresh_job = None
        self._activity_filter_var = None
        self._last_refreshed_at = None

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def build(self, frm):
        app = self.app

        for child in frm.winfo_children():
            child.destroy()

        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        scroll = ScrollableFrame(frm)
        scroll.grid(row=0, column=0, sticky='nsew')
        bind_mousewheel(scroll, scroll.canvas)
        bind_mousewheel(scroll.content, scroll.canvas)
        app.home_scroll = scroll

        scroll.content.grid_columnconfigure(0, weight=1)

        header_row = ttk.Frame(scroll.content)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)

        page_header = create_page_header(
            header_row,
            'home.intro.title',
            'home.intro.subtitle',
            tr_func=app.tr,
        )
        page_header.grid(row=0, column=0, sticky='ew')

        refresh_box = ttk.Frame(header_row)
        refresh_box.grid(row=0, column=1, sticky='ne', padx=(0, PAGE_PAD_X), pady=PAGE_PAD_Y)

        self._refresh_status_var = tk.StringVar(value='')
        ttk.Label(
            refresh_box,
            textvariable=self._refresh_status_var,
            font=SMALL_FONT,
            foreground='gray',
        ).pack(side='left', padx=(0, 6))

        refresh_btn = tb.Button(
            refresh_box,
            text=f"🔄  {app.tr('home.action.refresh_btn')}",
            bootstyle='secondary-outline',
            command=self.refresh,
        )
        refresh_btn.pack(side='left')
        _attach_tooltip(refresh_btn, app.tr('dashboard.v2.refresh_tooltip'))

        body = ttk.Frame(scroll.content, padding=(PAGE_PAD_X, 2, PAGE_PAD_X, PAGE_PAD_Y))
        body.grid(row=1, column=0, sticky='nsew', pady=(2, 0))
        body.grid_columnconfigure(0, weight=1)
        app.home_body = body

        # Section 0: Greeting + quick actions
        self._greeting_container = ttk.Frame(body)
        self._greeting_container.grid(row=0, column=0, sticky='ew', pady=(0, 6))
        self._greeting_container.grid_columnconfigure(0, weight=1)

        self._quick_actions_container = ttk.Frame(body)
        self._quick_actions_container.grid(row=1, column=0, sticky='ew', pady=(0, SECTION_GAP))

        ttk.Separator(body, orient='horizontal').grid(row=2, column=0, sticky='ew', pady=(0, SECTION_GAP))

        # Section 1: Attention
        create_section_header(
            body,
            'home.section.attention_needed',
            tr_func=app.tr,
        ).grid(row=3, column=0, sticky='ew', pady=(0, 8))

        self._attention_container = ttk.Frame(body)
        self._attention_container.grid(row=4, column=0, sticky='ew', pady=(0, SECTION_GAP))
        self._attention_container.grid_columnconfigure(0, weight=1)

        ttk.Separator(body, orient='horizontal').grid(row=5, column=0, sticky='ew', pady=(0, SECTION_GAP))

        # Section 2: Overview
        create_section_header(
            body,
            'home.section.overview',
            tr_func=app.tr,
        ).grid(row=6, column=0, sticky='ew', pady=(0, 8))

        self._metrics_container = ttk.Frame(body)
        self._metrics_container.grid(row=7, column=0, sticky='ew', pady=(0, SECTION_GAP))

        ttk.Separator(body, orient='horizontal').grid(row=8, column=0, sticky='ew', pady=(0, SECTION_GAP))

        # Section 3: Recent Activity (with filter + view-all link)
        recent_header_row = ttk.Frame(body)
        recent_header_row.grid(row=9, column=0, sticky='ew', pady=(0, 8))
        recent_header_row.grid_columnconfigure(0, weight=1)

        create_section_header(
            recent_header_row,
            'home.section.recent_activity',
            tr_func=app.tr,
        ).grid(row=0, column=0, sticky='ew')

        controls = ttk.Frame(recent_header_row)
        controls.grid(row=0, column=1, sticky='e', padx=(8, 0))

        ttk.Label(
            controls,
            text=app.tr('dashboard.v2.activity.filter_label'),
            font=SMALL_FONT,
        ).pack(side='left', padx=(0, 4))

        self._activity_filter_var = tk.StringVar(value='all')
        filter_box = ttk.Combobox(
            controls,
            state='readonly',
            width=14,
            textvariable=self._activity_filter_var,
            values=[app.tr(f'dashboard.v2.activity.filter.{v}') for v in _FILTER_VALUES],
        )
        filter_box.current(0)
        filter_box.pack(side='left', padx=(0, 8))
        filter_box.bind('<<ComboboxSelected>>', lambda _e: self._on_activity_filter_changed(filter_box))

        tb.Button(
            controls,
            text=app.tr('dashboard.v2.activity.view_all'),
            bootstyle='link',
            command=lambda: app.show_page('Administration'),
        ).pack(side='left')

        self._activity_container = ttk.Frame(body)
        self._activity_container.grid(row=10, column=0, sticky='nsew', pady=(0, SECTION_GAP))
        self._activity_container.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(10, weight=1)

        ttk.Separator(body, orient='horizontal').grid(row=11, column=0, sticky='ew', pady=(0, SECTION_GAP))

        # Section 4: What's new
        create_section_header(
            body,
            'dashboard.v2.whats_new.title',
            tr_func=app.tr,
        ).grid(row=12, column=0, sticky='ew', pady=(0, 8))

        self._whats_new_container = ttk.Frame(body)
        self._whats_new_container.grid(row=13, column=0, sticky='ew', pady=(0, SECTION_GAP))
        self._whats_new_container.grid_columnconfigure(0, weight=1)

        self.refresh()
        self._schedule_auto_refresh()

    # ------------------------------------------------------------------
    # Refresh / data
    # ------------------------------------------------------------------

    def refresh(self):
        if self._attention_container is None:
            return
        self._render_greeting()
        self._render_quick_actions()
        self._render_attention()
        self._render_metrics()
        self._render_activity()
        self._render_whats_new()
        self._last_refreshed_at = datetime.now()
        if self._refresh_status_var is not None:
            self._refresh_status_var.set(self.app.tr('dashboard.v2.refresh.updated_just_now'))
            # Fade the message after ~5 seconds.
            try:
                self.app.after(5000, self._fade_refresh_status)
            except Exception:
                pass

    def _fade_refresh_status(self):
        if self._refresh_status_var is None:
            return
        try:
            self._refresh_status_var.set('')
        except Exception:
            pass

    def _schedule_auto_refresh(self):
        try:
            self.app.after(5 * 60 * 1000, self._auto_refresh_tick)
        except Exception:
            pass

    def _auto_refresh_tick(self):
        if getattr(self.app, 'current_page_name', None) == 'Dashboard':
            try:
                self.refresh()
            except Exception:
                pass
        self._schedule_auto_refresh()

    # ------------------------------------------------------------------
    # Greeting & quick actions
    # ------------------------------------------------------------------

    def _render_greeting(self):
        app = self.app
        container = self._greeting_container
        for child in container.winfo_children():
            child.destroy()

        first_name = self._first_name()
        greeting_key = self._greeting_key_for_now()
        greeting = app.tr(greeting_key)
        if first_name:
            text = f"{greeting}, {first_name}"
        else:
            text = greeting

        ttk.Label(
            container,
            text=text,
            font=("Segoe UI", 16, "bold"),
        ).grid(row=0, column=0, sticky='w', padx=PAGE_PAD_X)

        # Small role caption next to greeting.
        role = self._role()
        role_caption = app.tr(f'dashboard.v2.greeting.role_caption.{role.lower()}')
        ttk.Label(
            container,
            text=role_caption,
            font=SUBTITLE_FONT,
            foreground='gray',
        ).grid(row=1, column=0, sticky='w', padx=PAGE_PAD_X)

    def _render_quick_actions(self):
        app = self.app
        container = self._quick_actions_container
        for child in container.winfo_children():
            child.destroy()

        actions = self._quick_actions_for_role(self._role())
        if not actions:
            return

        ttk.Label(
            container,
            text=app.tr('dashboard.v2.quick_actions.title'),
            font=SMALL_FONT,
            foreground='gray',
        ).pack(anchor='w', padx=PAGE_PAD_X, pady=(0, 4))

        row = ttk.Frame(container)
        row.pack(anchor='w', padx=PAGE_PAD_X)

        for icon, label_key, target_page in actions:
            tb.Button(
                row,
                text=f"{icon}  {app.tr(label_key)}",
                bootstyle='primary-outline',
                command=lambda t=target_page: app.show_page(t),
            ).pack(side='left', padx=(0, BUTTON_PAD_X * 2))

    def _quick_actions_for_role(self, role):
        if role == 'Viewer':
            return [
                ('🔍', 'dashboard.v2.quick.search', 'Search'),
                ('⭐', 'dashboard.v2.quick.bookmarks', 'My Tasks'),
            ]
        if role == 'Editor':
            return [
                ('✏️', 'dashboard.v2.quick.new_asset', 'Capture Wizard'),
                ('📋', 'dashboard.v2.quick.new_process', 'Process Wizard'),
                ('📥', 'dashboard.v2.quick.my_drafts', 'My Tasks'),
            ]
        if role == 'Reviewer':
            return [
                ('✅', 'dashboard.v2.quick.review_queue', 'Review & Approve'),
                ('📋', 'dashboard.v2.quick.periodic_reviews', 'My Tasks'),
            ]
        if role == 'Admin':
            return [
                ('👥', 'dashboard.v2.quick.manage_team', 'Administration'),
                ('📊', 'dashboard.v2.quick.reports', 'Reports'),
                ('⚙️', 'dashboard.v2.quick.settings', 'Administration'),
            ]
        return []

    def _greeting_key_for_now(self):
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return 'dashboard.v2.greeting.morning'
        if 12 <= hour < 18:
            return 'dashboard.v2.greeting.afternoon'
        if 18 <= hour < 22:
            return 'dashboard.v2.greeting.evening'
        return 'dashboard.v2.greeting.late'

    def _first_name(self):
        actor_id = getattr(self.app, 'current_user_actor_id', None)
        if not actor_id:
            return ''
        try:
            row = get_connection().cursor().execute(
                'SELECT name FROM actors WHERE id=?', (int(actor_id),)
            ).fetchone()
        except Exception:
            return ''
        if not row or not row[0]:
            return ''
        full = str(row[0]).strip()
        return full.split()[0] if full else ''

    # ------------------------------------------------------------------
    # Attention section
    # ------------------------------------------------------------------

    def _render_attention(self):
        app = self.app
        container = self._attention_container
        for child in container.winfo_children():
            child.destroy()

        actor_id = getattr(app, 'current_user_actor_id', None)
        role = self._role()
        signals = self._collect_attention_signals(actor_id, role)

        if not signals:
            banner = create_info_banner(
                container,
                'dashboard.v2.attention.all_clear',
                level='success',
                tr_func=app.tr,
            )
            banner.pack(fill='x')
            return

        for spec in signals:
            row = tb.Frame(container, bootstyle=spec['level'], padding=(12, 8))
            row.pack(fill='x', pady=(0, 8))

            icon = _BANNER_ICONS.get(spec['level'], '')
            tb.Label(
                row,
                text=f"{icon}  {spec['message']}".strip(),
                bootstyle=f"inverse-{spec['level']}",
                font=BODY_FONT,
            ).pack(side='left', fill='x', expand=True, anchor='w')

            if spec.get('action_label') and spec.get('action_target'):
                target = spec['action_target']
                tb.Button(
                    row,
                    text=f"{spec['action_label']} →",
                    bootstyle=spec['level'],
                    command=lambda t=target: app.show_page(t),
                ).pack(side='right', padx=(BUTTON_PAD_X, 0))

    def _collect_attention_signals(self, actor_id, role):
        app = self.app
        signals = []
        c = get_connection().cursor()
        today = date.today().isoformat()

        if actor_id is not None and role in ('Reviewer', 'Admin'):
            review_count = c.execute(
                """
                SELECT COUNT(*) FROM knowledge_assets
                 WHERE status='Under Review' AND validator_actor_id=?
                """,
                (actor_id,),
            ).fetchone()[0] or 0
            if review_count > 0:
                signals.append({
                    'level': 'warning',
                    'message': app.tr('home.attention.review_queue', count=review_count),
                    'action_label': app.tr('home.attention.review_queue_action'),
                    'action_target': 'Review & Approve',
                })

        if role in ('Reviewer', 'Admin'):
            overdue_count = c.execute(
                """
                SELECT COUNT(*) FROM knowledge_assets
                 WHERE status='Published'
                   AND next_review_date IS NOT NULL AND next_review_date<>''
                   AND next_review_date < ?
                """,
                (today,),
            ).fetchone()[0] or 0
            if overdue_count > 0:
                signals.append({
                    'level': 'danger',
                    'message': app.tr('home.attention.overdue_reviews', count=overdue_count),
                    'action_label': app.tr('home.attention.overdue_reviews_action'),
                    'action_target': 'My Tasks',
                })

        if actor_id is not None and role in ('Editor', 'Admin'):
            returned_count = c.execute(
                """
                SELECT COUNT(*) FROM knowledge_assets
                 WHERE owner_actor_id=? AND status='Draft' AND has_pending_feedback=1
                """,
                (actor_id,),
            ).fetchone()[0] or 0
            if returned_count > 0:
                signals.append({
                    'level': 'info',
                    'message': app.tr('home.attention.returned_drafts', count=returned_count),
                    'action_label': app.tr('home.attention.returned_drafts_action'),
                    'action_target': 'My Tasks',
                })

        if actor_id is not None and role in ('Editor', 'Admin'):
            cutoff = (utc_now() - timedelta(days=30)).isoformat(timespec='seconds')
            stale_count = c.execute(
                """
                SELECT COUNT(*) FROM knowledge_assets
                 WHERE owner_actor_id=? AND status='Draft' AND updated_at < ?
                """,
                (actor_id, cutoff),
            ).fetchone()[0] or 0
            if stale_count > 0:
                signals.append({
                    'level': 'warning',
                    'message': app.tr('home.attention.stale_drafts', count=stale_count),
                    'action_label': app.tr('dashboard.v2.attention.stale_drafts_action'),
                    'action_target': 'My Tasks',
                })

        return signals

    # ------------------------------------------------------------------
    # Metrics section
    # ------------------------------------------------------------------

    def _render_metrics(self):
        app = self.app
        container = self._metrics_container
        for child in container.winfo_children():
            child.destroy()

        metrics = self._collect_metrics_for_role(self._role())

        for spec in metrics:
            card = create_metric_card(
                container,
                label=spec['label'],
                value=spec['value'],
                subtitle=spec.get('subtitle'),
                color=spec.get('color', 'info'),
                icon=spec.get('icon'),
                trend_arrow=spec.get('trend_arrow'),
                trend_text=spec.get('trend_text'),
                trend_color=spec.get('trend_color'),
                trend_tooltip=spec.get('trend_tooltip'),
            )
            card.pack(side='left', padx=(0, BUTTON_PAD_X * 2), pady=(0, 4))

    def _collect_metrics_for_role(self, role):
        if role == 'Viewer':
            return self._viewer_metrics()
        if role == 'Editor':
            return self._editor_metrics()
        if role == 'Reviewer':
            return self._reviewer_metrics()
        # Admin / fallback => org-wide metrics.
        return self._admin_metrics()

    # --- per-role metric builders ------------------------------------

    def _admin_metrics(self):
        app = self.app
        c = get_connection().cursor()
        today = date.today().isoformat()

        published = self._scalar(c, "SELECT COUNT(*) FROM knowledge_assets WHERE status='Published'")
        total_assets = self._scalar(c, "SELECT COUNT(*) FROM knowledge_assets")
        published_subtitle = app.tr('dashboard.v2.metric.published_subtitle', total=total_assets)

        under_review = self._scalar(c, "SELECT COUNT(*) FROM knowledge_assets WHERE status='Under Review'")
        avg_review_days = self._avg_review_days(c) or 0
        review_subtitle = app.tr(
            'dashboard.v2.metric.under_review_subtitle',
            days=int(round(avg_review_days)),
        )

        # Search success
        sf_total, sf_solved = self._row(
            c,
            """
            SELECT COUNT(*), SUM(CASE WHEN solved=1 THEN 1 ELSE 0 END)
              FROM search_feedback
             WHERE ts >= datetime('now', '-30 days')
            """,
            default=(0, 0),
        )
        if sf_total > 0:
            search_value = f"{round(100.0 * sf_solved / sf_total)}%"
        else:
            search_value = '—'

        fresh_total, fresh_ok = self._row(
            c,
            """
            SELECT COUNT(*), SUM(CASE WHEN next_review_date >= ? THEN 1 ELSE 0 END)
              FROM knowledge_assets
             WHERE status='Published'
               AND next_review_date IS NOT NULL AND next_review_date<>''
            """,
            params=(today,),
            default=(0, 0),
        )
        if fresh_total > 0:
            freshness_pct = round(100.0 * fresh_ok / fresh_total)
            freshness_value = f"{freshness_pct}%"
            if freshness_pct > 80:
                freshness_color = 'success'
            elif freshness_pct > 50:
                freshness_color = 'warning'
            else:
                freshness_color = 'danger'
        else:
            freshness_pct = None
            freshness_value = '—'
            freshness_color = 'success'

        contributors = self._scalar(
            c,
            """
            SELECT COUNT(DISTINCT actor_id)
              FROM audit_log
             WHERE actor_id IS NOT NULL
               AND ts >= datetime('now', '-30 days')
            """,
        )
        prev_contributors = self._scalar(
            c,
            """
            SELECT COUNT(DISTINCT actor_id)
              FROM audit_log
             WHERE actor_id IS NOT NULL
               AND ts >= datetime('now', '-60 days')
               AND ts <  datetime('now', '-30 days')
            """,
        )
        total_actors = self._scalar(c, "SELECT COUNT(*) FROM actors")
        contrib_subtitle = app.tr(
            'dashboard.v2.metric.contributors_subtitle',
            total=total_actors,
        )
        contrib_trend = self._trend_spec(contributors, prev_contributors)

        published_trend = self._trend_spec(
            published,
            self._scalar(
                c,
                """
                SELECT COUNT(*) FROM knowledge_assets
                 WHERE status='Published'
                   AND created_at < datetime('now', '-30 days')
                """,
            ),
        )

        return [
            self._metric(
                'home.metric.published',
                str(published),
                color='success', icon='✅',
                subtitle=published_subtitle,
                trend=published_trend,
            ),
            self._metric(
                'home.metric.under_review',
                str(under_review),
                color='warning', icon='🔍',
                subtitle=review_subtitle,
            ),
            self._metric(
                'home.metric.search_success',
                search_value,
                color='info', icon='🎯',
                subtitle=app.tr('dashboard.v2.metric.search_success_subtitle'),
            ),
            self._metric(
                'home.metric.freshness',
                freshness_value,
                color=freshness_color, icon='🌱',
                subtitle=app.tr('home.metric.freshness_subtitle'),
            ),
            self._metric(
                'home.metric.contributors',
                str(contributors),
                color='info', icon='👥',
                subtitle=contrib_subtitle,
                trend=contrib_trend,
            ),
        ]

    def _editor_metrics(self):
        app = self.app
        c = get_connection().cursor()
        actor_id = getattr(self.app, 'current_user_actor_id', None) or 0

        my_drafts = self._scalar(
            c,
            "SELECT COUNT(*) FROM knowledge_assets WHERE owner_actor_id=? AND status='Draft'",
            params=(actor_id,),
        )
        pending = self._scalar(
            c,
            "SELECT COUNT(*) FROM knowledge_assets WHERE owner_actor_id=? AND status='Under Review'",
            params=(actor_id,),
        )
        owned_published = self._scalar(
            c,
            "SELECT COUNT(*) FROM knowledge_assets WHERE owner_actor_id=? AND status='Published'",
            params=(actor_id,),
        )
        revisions = self._scalar(
            c,
            "SELECT COUNT(*) FROM knowledge_assets WHERE owner_actor_id=? AND status='Draft' AND has_pending_feedback=1",
            params=(actor_id,),
        )

        prev_drafts = self._scalar(
            c,
            """
            SELECT COUNT(*) FROM knowledge_assets
             WHERE owner_actor_id=? AND status='Draft'
               AND created_at < datetime('now', '-30 days')
            """,
            params=(actor_id,),
        )

        return [
            self._metric(
                'dashboard.v2.metric.editor.my_drafts',
                str(my_drafts),
                color='info', icon='📝',
                subtitle=app.tr('dashboard.v2.metric.editor.my_drafts_subtitle'),
                trend=self._trend_spec(my_drafts, prev_drafts, higher_is_better=False),
            ),
            self._metric(
                'dashboard.v2.metric.editor.pending',
                str(pending),
                color='warning', icon='⏳',
                subtitle=app.tr('dashboard.v2.metric.editor.pending_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.editor.owned',
                str(owned_published),
                color='success', icon='✅',
                subtitle=app.tr('dashboard.v2.metric.editor.owned_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.editor.revisions',
                str(revisions),
                color='danger' if revisions else 'secondary', icon='🔁',
                subtitle=app.tr('dashboard.v2.metric.editor.revisions_subtitle'),
            ),
        ]

    def _reviewer_metrics(self):
        app = self.app
        c = get_connection().cursor()
        today = date.today().isoformat()
        actor_id = getattr(self.app, 'current_user_actor_id', None) or 0

        awaiting = self._scalar(
            c,
            "SELECT COUNT(*) FROM knowledge_assets WHERE status='Under Review' AND validator_actor_id=?",
            params=(actor_id,),
        )
        periodic_due = self._scalar(
            c,
            """
            SELECT COUNT(*) FROM knowledge_assets
             WHERE status='Published' AND validator_actor_id=?
               AND next_review_date IS NOT NULL AND next_review_date<>''
               AND next_review_date <= date('now', '+30 days')
               AND next_review_date >= ?
            """,
            params=(actor_id, today),
        )
        overdue = self._scalar(
            c,
            """
            SELECT COUNT(*) FROM knowledge_assets
             WHERE status='Published' AND validator_actor_id=?
               AND next_review_date IS NOT NULL AND next_review_date<>''
               AND next_review_date < ?
            """,
            params=(actor_id, today),
        )
        reviewed_this_month = self._scalar(
            c,
            """
            SELECT COUNT(*) FROM audit_log
             WHERE actor_id=? AND action='STATUS'
               AND ts >= datetime('now', 'start of month')
            """,
            params=(actor_id,),
        )

        return [
            self._metric(
                'dashboard.v2.metric.reviewer.awaiting',
                str(awaiting),
                color='warning' if awaiting else 'success', icon='📥',
                subtitle=app.tr('dashboard.v2.metric.reviewer.awaiting_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.reviewer.periodic',
                str(periodic_due),
                color='info', icon='📅',
                subtitle=app.tr('dashboard.v2.metric.reviewer.periodic_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.reviewer.overdue',
                str(overdue),
                color='danger' if overdue else 'success', icon='⛔',
                subtitle=app.tr('dashboard.v2.metric.reviewer.overdue_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.reviewer.done_this_month',
                str(reviewed_this_month),
                color='success', icon='🎉',
                subtitle=app.tr('dashboard.v2.metric.reviewer.done_this_month_subtitle'),
            ),
        ]

    def _viewer_metrics(self):
        app = self.app
        c = get_connection().cursor()
        actor_id = getattr(self.app, 'current_user_actor_id', None) or 0

        bookmarks = self._scalar(
            c,
            "SELECT COUNT(*) FROM bookmarks WHERE actor_id=?",
            params=(actor_id,),
        )
        recent_viewed = self._scalar(
            c,
            """
            SELECT COUNT(DISTINCT item_type || '#' || item_id)
              FROM recent_activity
             WHERE actor_id=? AND opened_at >= datetime('now', '-30 days')
            """,
            params=(actor_id,),
        )
        new_this_week = self._scalar(
            c,
            """
            SELECT COUNT(*) FROM knowledge_assets
             WHERE status='Published' AND created_at >= datetime('now', '-7 days')
            """,
        )
        feedback_given = self._scalar(
            c,
            "SELECT COUNT(*) FROM km_feedback_entries WHERE submitted_by_actor_id=?",
            params=(actor_id,),
        )

        return [
            self._metric(
                'dashboard.v2.metric.viewer.bookmarks',
                str(bookmarks),
                color='info', icon='⭐',
                subtitle=app.tr('dashboard.v2.metric.viewer.bookmarks_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.viewer.recent',
                str(recent_viewed),
                color='info', icon='👁️',
                subtitle=app.tr('dashboard.v2.metric.viewer.recent_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.viewer.new',
                str(new_this_week),
                color='success', icon='🆕',
                subtitle=app.tr('dashboard.v2.metric.viewer.new_subtitle'),
            ),
            self._metric(
                'dashboard.v2.metric.viewer.feedback',
                str(feedback_given),
                color='info', icon='💬',
                subtitle=app.tr('dashboard.v2.metric.viewer.feedback_subtitle'),
            ),
        ]

    # --- helpers -----------------------------------------------------

    def _metric(self, label_key, value, color='info', icon=None, subtitle=None, trend=None):
        spec = {
            'label': self.app.tr(label_key),
            'value': value,
            'color': color,
            'icon': icon,
            'subtitle': subtitle,
        }
        if trend:
            spec.update(trend)
        return spec

    def _trend_spec(self, current, previous, higher_is_better=True):
        try:
            current = int(current or 0)
            previous = int(previous or 0)
        except (TypeError, ValueError):
            return None
        delta = current - previous
        if delta == 0:
            arrow = '→'
            color = 'secondary'
        elif (delta > 0) == higher_is_better:
            arrow = '↑'
            color = 'success'
        else:
            arrow = '↓'
            color = 'danger'
        text = f"{delta:+d}"
        return {
            'trend_arrow': arrow,
            'trend_text': text,
            'trend_color': color,
            'trend_tooltip': self.app.tr('dashboard.v2.trend.vs_last_month'),
        }

    def _scalar(self, c, sql, params=()):
        try:
            row = c.execute(sql, params).fetchone()
        except Exception:
            return 0
        if not row:
            return 0
        return row[0] or 0

    def _row(self, c, sql, params=(), default=(0, 0)):
        try:
            row = c.execute(sql, params).fetchone()
        except Exception:
            return default
        if not row:
            return default
        return tuple(v or 0 for v in row)

    def _avg_review_days(self, c):
        try:
            row = c.execute(
                """
                SELECT AVG((julianday('now') - julianday(updated_at)))
                  FROM knowledge_assets
                 WHERE status='Under Review'
                """
            ).fetchone()
        except Exception:
            return 0
        if not row or row[0] is None:
            return 0
        return float(row[0])

    # ------------------------------------------------------------------
    # What's new
    # ------------------------------------------------------------------

    def _render_whats_new(self):
        app = self.app
        container = self._whats_new_container
        for child in container.winfo_children():
            child.destroy()

        rows = self._fetch_whats_new()
        if not rows:
            ttk.Label(
                container,
                text=app.tr('dashboard.v2.whats_new.empty'),
                font=SMALL_FONT,
                foreground='gray',
            ).grid(row=0, column=0, sticky='w', pady=(0, 4))
            return

        for idx, (title, atype, owner, created_at) in enumerate(rows):
            line = ttk.Frame(container)
            line.grid(row=idx, column=0, sticky='ew', pady=2)
            line.grid_columnconfigure(1, weight=1)

            ttk.Label(line, text='•  ', font=BODY_FONT, foreground='gray').grid(row=0, column=0, sticky='w')

            human_type = self._humanize_entity('knowledge_asset')
            ttk.Label(
                line,
                text=f"{title}",
                font=BODY_FONT,
            ).grid(row=0, column=1, sticky='w')

            ttk.Label(
                line,
                text=f"  ·  {human_type or atype or ''}  ·  {owner or '—'}",
                font=SMALL_FONT,
                foreground='gray',
            ).grid(row=0, column=2, sticky='w')

        link_row = ttk.Frame(container)
        link_row.grid(row=len(rows), column=0, sticky='w', pady=(6, 0))
        tb.Button(
            link_row,
            text=app.tr('dashboard.v2.whats_new.view_all'),
            bootstyle='link',
            command=lambda: app.show_page('Knowledge Assets'),
        ).pack(side='left')

    def _fetch_whats_new(self, limit=5):
        c = get_connection().cursor()
        try:
            rows = c.execute(
                """
                SELECT ka.title, ka.asset_type, a.name, ka.created_at
                  FROM knowledge_assets ka
                  LEFT JOIN actors a ON a.id=ka.owner_actor_id
                 WHERE ka.status='Published'
                   AND ka.created_at >= datetime('now', '-7 days')
                 ORDER BY datetime(ka.created_at) DESC
                 LIMIT ?
                """,
                (int(limit),),
            ).fetchall()
        except Exception:
            return []
        return [tuple(r) for r in rows]

    # ------------------------------------------------------------------
    # Recent activity section
    # ------------------------------------------------------------------

    def _on_activity_filter_changed(self, combo):
        idx = combo.current()
        if idx < 0:
            return
        self._activity_filter_var.set(_FILTER_VALUES[idx])
        self._render_activity()

    def _render_activity(self):
        app = self.app
        container = self._activity_container
        for child in container.winfo_children():
            child.destroy()

        rows = self._fetch_recent_activity()
        rows = self._apply_activity_filter(rows)

        if not rows:
            empty = create_empty_state(
                container,
                icon='📭',
                message_key='home.recent.empty',
                action_text_key='home.recent.empty_action',
                action_callback=lambda: app.show_page('Capture Wizard'),
                tr_func=app.tr,
            )
            empty.grid(row=0, column=0, sticky='nsew')
            container.grid_rowconfigure(0, weight=1)
            return

        # Group rows by section: today / yesterday / this_week / earlier
        groups = self._group_activity_by_date(rows)
        row_idx = 0
        for section_key, section_rows in groups:
            if not section_rows:
                continue
            ttk.Label(
                container,
                text=app.tr(section_key),
                font=("Segoe UI", 10, "bold"),
                foreground='gray',
            ).grid(row=row_idx, column=0, sticky='w', pady=(8 if row_idx else 0, 4))
            row_idx += 1

            columns = [
                ('time', app.tr('home.recent.col_time'), 140, 'w'),
                ('who', app.tr('home.recent.col_who'), 160, 'w'),
                ('action', app.tr('home.recent.col_action'), 200, 'w'),
                ('item', app.tr('home.recent.col_item'), 380, 'w'),
            ]
            tree, table_container = create_data_table(container, columns)
            table_container.grid(row=row_idx, column=0, sticky='nsew', pady=(0, 4))
            row_idx += 1

            # Stash navigation context on each tree row.
            navigation_index = {}
            for idx, item in enumerate(section_rows):
                tag = 'evenrow' if idx % 2 else 'oddrow'
                node = tree.insert(
                    '',
                    'end',
                    values=(item['time'], item['who'], item['action'], item['item']),
                    tags=(tag,),
                )
                navigation_index[node] = item

            tree.bind(
                '<Double-Button-1>',
                lambda e, t=tree, idx=navigation_index: self._on_activity_double_click(t, idx),
            )
            self._attach_row_tooltips(tree, section_rows)

        container.grid_columnconfigure(0, weight=1)

    def _on_activity_double_click(self, tree, navigation_index):
        sel = tree.selection()
        if not sel:
            return
        item = navigation_index.get(sel[0])
        if not item:
            return
        target = item.get('navigate_to')
        if target:
            try:
                self.app.show_page(target)
            except Exception:
                pass

    def _attach_row_tooltips(self, tree, section_rows):
        # Tooltip mapping rowid → absolute time string.
        absolute_by_node = {}
        for node, row in zip(tree.get_children(), section_rows):
            absolute_by_node[node] = row.get('time_absolute', '')

        def show(event):
            row_id = tree.identify_row(event.y)
            if not row_id:
                return
            text = absolute_by_node.get(row_id, '')
            if text:
                tree.tooltip_text = text
                # Set tooltip via a simple delayed approach: use the title
                # of the row for now — full tooltips for treeview rows are
                # complex enough that we keep the absolute timestamp visible
                # in the tooltip on the trend pill instead.

        tree.bind('<Motion>', show, add='+')

    def _apply_activity_filter(self, rows):
        choice = self._activity_filter_var.get() if self._activity_filter_var else 'all'
        if choice == 'all':
            return rows
        wanted = {
            'created': {'CREATE'},
            'updated': {'UPDATE', 'STATUS'},
            'approved': {'APPROVE', 'STATUS'},
            'disposed': {'DISPOSE', 'DELETE'},
        }.get(choice, set())
        if not wanted:
            return rows
        if choice == 'approved':
            return [r for r in rows if r.get('event_type') == 'approval' or r['raw_action'] in wanted]
        return [r for r in rows if r['raw_action'] in wanted]

    def _group_activity_by_date(self, rows):
        today = date.today()
        yesterday = today - timedelta(days=1)
        week_ago = today - timedelta(days=7)

        buckets = {'today': [], 'yesterday': [], 'this_week': [], 'earlier': []}
        for row in rows:
            ts = row.get('ts_dt')
            if ts is None:
                buckets['earlier'].append(row)
                continue
            d = ts.date()
            if d == today:
                buckets['today'].append(row)
            elif d == yesterday:
                buckets['yesterday'].append(row)
            elif d >= week_ago:
                buckets['this_week'].append(row)
            else:
                buckets['earlier'].append(row)
        return [
            ('dashboard.v2.activity.section.today', buckets['today']),
            ('dashboard.v2.activity.section.yesterday', buckets['yesterday']),
            ('dashboard.v2.activity.section.this_week', buckets['this_week']),
            ('dashboard.v2.activity.section.earlier', buckets['earlier']),
        ]

    def _fetch_recent_activity(self, limit=10):
        c = get_connection().cursor()
        rows = c.execute(
            """
            SELECT al.ts,
                   COALESCE(al.actor_name, 'Unknown') AS who,
                   al.action,
                   al.entity_type,
                   al.entity_id,
                   al.notes,
                   COALESCE(p.name, ka.title, '') AS item_title
              FROM audit_log al
              LEFT JOIN processes p
                ON al.entity_type='process' AND p.id=al.entity_id
              LEFT JOIN knowledge_assets ka
                ON al.entity_type='knowledge_asset' AND ka.id=al.entity_id
             ORDER BY datetime(al.ts) DESC, al.id DESC
             LIMIT ?
            """,
            (int(limit) * 3,),  # over-fetch so filtering still leaves enough
        ).fetchall()

        out = []
        for r in rows:
            ts_raw, who, action, entity_type, entity_id, notes, title = r
            ts_dt = self._parse_ts(ts_raw)
            event_type = None
            if action == 'ITEM_EVENT' and notes:
                try:
                    payload = json.loads(notes)
                    event_type = payload.get('event_type')
                except (TypeError, ValueError):
                    event_type = None

            action_label = self._humanize_action(action, entity_type, event_type)
            if action_label is None:
                # Skip noise like ITEM_EVENT entries with no recognizable subtype.
                continue

            item_label = self._humanize_item(entity_type, entity_id, title)
            navigate_to = self._navigation_for_entity(entity_type)

            relative = self._format_relative_time_dt(ts_dt) if ts_dt else (str(ts_raw) if ts_raw else '')
            absolute = ts_dt.strftime('%Y-%m-%d %H:%M') if ts_dt else (str(ts_raw) if ts_raw else '')

            out.append({
                'time': relative,
                'time_absolute': absolute,
                'who': who,
                'action': action_label,
                'item': item_label,
                'raw_action': action,
                'event_type': event_type,
                'entity_type': entity_type,
                'entity_id': entity_id,
                'navigate_to': navigate_to,
                'ts_dt': ts_dt,
            })
            if len(out) >= limit:
                break
        return out

    def _humanize_action(self, action, entity_type, event_type):
        """Return localized "[Action] [Entity]" or ``None`` to skip the row."""
        app = self.app
        if action == 'ITEM_EVENT':
            if not event_type:
                return None
            event_key = _EVENT_TYPE_KEY_MAP.get(event_type)
            if not event_key:
                action_text = event_type.replace('_', ' ').title()
            else:
                action_text = app.tr(f'dashboard.v2.activity.action.{event_key}')
        else:
            key = _ACTION_KEY_MAP.get(action)
            if not key:
                action_text = action.replace('_', ' ').title()
            else:
                action_text = app.tr(f'dashboard.v2.activity.action.{key}')

        entity_text = self._humanize_entity(entity_type)
        if entity_text:
            return f"{action_text} {entity_text}"
        return action_text

    def _humanize_entity(self, entity_type):
        if not entity_type:
            return ''
        key = _ENTITY_KEY_MAP.get(entity_type)
        if key:
            return self.app.tr(f'dashboard.v2.entity.{key}')
        return entity_type.replace('_', ' ').title()

    def _humanize_item(self, entity_type, entity_id, title):
        c = get_connection().cursor()
        if title:
            return title

        if entity_type in ('knowledge_asset', 'adr_content', 'ka_content', 'sop_content',
                           'faq_content', 'checklist_content', 'aar_content') and entity_id:
            row = c.execute(
                'SELECT title FROM knowledge_assets WHERE id=?', (int(entity_id),)
            ).fetchone()
            if row and row[0]:
                return row[0]

        if entity_type == 'process' and entity_id:
            row = c.execute('SELECT name FROM processes WHERE id=?', (int(entity_id),)).fetchone()
            if row and row[0]:
                return row[0]

        if entity_type == 'km_feedback_entry' and entity_id:
            row = c.execute(
                'SELECT title, description FROM km_feedback_entries WHERE id=?', (int(entity_id),)
            ).fetchone()
            if row and (row[0] or row[1]):
                snippet = (row[0] or row[1] or '').strip()[:30]
                return f"{self.app.tr('dashboard.v2.entity.feedback')}: {snippet}"

        if entity_type == 'km_improvement_action' and entity_id:
            row = c.execute(
                'SELECT title FROM km_improvement_actions WHERE id=?', (int(entity_id),)
            ).fetchone()
            if row and row[0]:
                return f"{self.app.tr('dashboard.v2.entity.improvement_action')}: {row[0]}"

        if entity_type == 'km_feedback_promotion' and entity_id:
            row = c.execute(
                """
                SELECT f.title FROM km_feedback_promotions p
                  LEFT JOIN km_feedback_entries f ON f.id=p.feedback_entry_id
                 WHERE p.id=?
                """,
                (int(entity_id),),
            ).fetchone()
            if row and row[0]:
                return f"{self.app.tr('dashboard.v2.entity.feedback_promotion')}: {row[0]}"

        if entity_type == 'km_strategy' and entity_id:
            row = c.execute(
                'SELECT title FROM km_strategies WHERE id=?', (int(entity_id),)
            ).fetchone()
            if row and row[0]:
                return row[0]

        if entity_type == 'actor' and entity_id:
            row = c.execute('SELECT name FROM actors WHERE id=?', (int(entity_id),)).fetchone()
            if row and row[0]:
                return row[0]

        # Last-resort fallback: humanized type + id (no #None).
        human = self._humanize_entity(entity_type) or entity_type or ''
        if entity_id:
            return f"{human} #{entity_id}".strip()
        return human or self.app.tr('dashboard.v2.entity.unknown')

    def _navigation_for_entity(self, entity_type):
        if entity_type == 'process':
            return 'Processes'
        if entity_type in ('knowledge_asset', 'adr_content', 'ka_content', 'sop_content',
                           'faq_content', 'checklist_content', 'aar_content'):
            return 'Knowledge Assets'
        if entity_type in ('km_strategy', 'km_strategy_objectives', 'km_objective'):
            return 'Strategy'
        if entity_type in ('km_feedback_entry', 'km_feedback_promotion', 'km_improvement_action'):
            return 'Sharing & Culture'
        if entity_type == 'actor':
            return 'Administration'
        return None

    def _parse_ts(self, ts_raw):
        if not ts_raw:
            return None
        try:
            return datetime.fromisoformat(str(ts_raw).replace('Z', ''))
        except ValueError:
            return None

    def _format_relative_time(self, ts_raw):
        """Legacy entry point retained for callers and structural tests.

        Parses ``ts_raw`` (ISO timestamp string) and delegates to
        ``_format_relative_time_dt``. The narrow ``ValueError`` catch is
        intentional — it covers ``datetime.fromisoformat`` failures only,
        so unrelated programming errors continue to surface.
        """
        if not ts_raw:
            return ''
        try:
            ts = datetime.fromisoformat(str(ts_raw).replace('Z', ''))
        except ValueError:
            return str(ts_raw)
        return self._format_relative_time_dt(ts)

    def _format_relative_time_dt(self, ts):
        now = utc_now()
        delta = now - ts
        seconds = delta.total_seconds()
        if seconds < 60:
            return self.app.tr('home.recent.just_now')
        if seconds < 3600:
            minutes = int(seconds // 60)
            key = 'home.recent.minute_ago' if minutes == 1 else 'home.recent.minutes_ago'
            return self.app.tr(key, count=minutes)
        if seconds < 86400:
            hours = int(seconds // 3600)
            key = 'home.recent.hour_ago' if hours == 1 else 'home.recent.hours_ago'
            return self.app.tr(key, count=hours)
        if seconds < 86400 * 2:
            return self.app.tr('home.recent.yesterday')
        if seconds < 86400 * 7:
            days = int(seconds // 86400)
            key = 'home.recent.day_ago' if days == 1 else 'home.recent.days_ago'
            return self.app.tr(key, count=days)
        return ts.strftime('%Y-%m-%d')

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _role(self):
        try:
            return self.app._current_user_role()
        except Exception:
            return 'Viewer'
