import tkinter as tk
from tkinter import ttk, messagebox

from database import ROLES, AssetVersionConflict, normalize_role
from services.activity_service import (
    add_bookmark,
    bookmark_feature_enabled,
    log_recent_activity,
    remove_bookmark,
)
from services.asset_service import (
    get_knowledge_asset,
    mark_knowledge_asset_reviewed,
    update_knowledge_asset_status,
)
from services.process_service import get_process_by_id, mark_process_reviewed, update_process_status
from governance import (
    can_actor_mark_reviewed,
    can_approve_publish,
    can_edit_asset,
    can_edit_process,
    can_publish_asset,
    can_submit_asset_for_review,
    can_submit_for_review,
    can_view_asset,
    can_view_process,
    can_request_changes_entity,
    get_current_user,
)
from services.my_work_service import build_role_work_queues
from ui_infra.interaction_messages import (
    action_unavailable_text,
    item_missing_text,
    stale_action_text,
)
from ui_components.design_system import (
    BODY_FONT,
    SECTION_FONT,
    SMALL_FONT,
    create_empty_state,
    create_help_button,
    create_info_banner,
    create_page_header,
)


PADX, PADY = 12, 8

_BANNER_LEVEL_BY_ROLE = {
    'Admin': 'info',
    'Editor': 'info',
    'Reviewer': 'info',
    'Viewer': 'info',
}


class MyWorkPageMixin:
    def _mw_t(self, key, default=None, **kwargs):
        return self.tr(f'my_work.{key}', default=default, **kwargs)

    def _build_my_work_page(self, frm):
        frm.grid_rowconfigure(0, weight=0)
        frm.grid_rowconfigure(1, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        header = create_page_header(
            frm,
            'my_work.page.title',
            'my_work.page.subtitle',
            tr_func=self.tr,
        )
        header.grid(row=0, column=0, sticky='ew')

        body = ttk.Frame(frm, padding=(PADX, PADY, PADX, PADY))
        body.grid(row=1, column=0, sticky='nsew')
        body.grid_rowconfigure(1, weight=1)
        body.grid_columnconfigure(0, weight=1)

        self.my_work_banner_container = ttk.Frame(body)
        self.my_work_banner_container.grid(row=0, column=0, sticky='ew', pady=(0, 10))

        self.my_work_notebook = ttk.Notebook(body)
        self.my_work_notebook.grid(row=1, column=0, sticky='nsew')
        self.my_work_notebook.bind('<<NotebookTabChanged>>', self._on_my_work_tab_changed)

        self._my_work_tabs = {}
        self._my_work_tab_ids = {}
        self._my_work_tab_order = []
        self._my_work_last_role = None
        self._my_work_queue_cache = {}
        self._rebuild_my_work_tabs(force=True)

    def _has_access_requests_feature(self):
        return False

    def _bookmark_feature_enabled(self):
        return bookmark_feature_enabled()


    def _my_work_queue_data(self, actor_id, role):
        role = normalize_role(role)
        cache_key = (int(actor_id or 0), role)
        cached = (getattr(self, '_my_work_queue_cache', {}) or {}).get(cache_key)
        if cached is not None:
            return cached
        payload = build_role_work_queues(actor_id, role)
        self._my_work_queue_cache[cache_key] = payload
        return payload

    def _my_work_capabilities(self, actor_id, role):
        role = normalize_role(role)
        draft_probe = {'status': 'Draft', 'owner_actor_id': actor_id, 'classification': 'Internal', 'access_group_id': None}
        review_probe = {'status': 'Under Review', 'validator_actor_id': actor_id, 'classification': 'Internal', 'access_group_id': None}
        can_edit_proc = can_edit_process(draft_probe, actor_id, role)
        can_edit_ast = can_edit_asset(draft_probe, actor_id, role)[0]
        can_submit = can_submit_for_review(draft_probe, actor_id, role) or can_submit_asset_for_review(draft_probe, actor_id, role)[0]
        can_approve = can_approve_publish(review_probe, actor_id, role) or can_publish_asset(review_probe, actor_id, role)[0]
        can_mark_reviewed = role in (ROLES['ADMIN'], ROLES['REVIEWER'])
        return {
            'can_edit_any': bool(can_edit_proc or can_edit_ast),
            'can_submit_for_review': bool(can_submit),
            'can_approve_publish': bool(can_approve),
            'can_mark_reviewed': bool(can_mark_reviewed),
        }

    def _mt_t(self, key, default=None, **kwargs):
        return self.tr(f'my_tasks.{key}', default=default, **kwargs)

    def _mt_tab_spec(self, key, actions, loader, *, short, subtitle, help_desc, help_action, empty, empty_action=None):
        return {
            'key': key,
            'title': short,
            'short_label': short,
            'subtitle': subtitle,
            'actions': actions,
            'loader': loader,
            'help_title': short,
            'help_description': help_desc,
            'help_action': help_action,
            'empty_message': empty.get('message'),
            'empty_icon': empty.get('icon', '\U0001f4ed'),
            'empty_action': empty_action,
        }

    def _my_work_tab_specs_for_current_user(self):
        actor_id, role = get_current_user(self)
        role = normalize_role(role)
        all_clear = self._mt_t('empty.message.all_clear', default="Nothing here. You're all caught up!")
        if role == ROLES['VIEWER']:
            specs = [
                self._mt_tab_spec(
                    'recent_items', ('Open',), self._load_my_work_viewer_recent_rows,
                    short=self._mt_t('tab.recent_items', default='Recent Items'),
                    subtitle=self._mt_t('subtitle.recent_items', default='Items you have recently viewed.'),
                    help_desc=self._mt_t('help.recent_items.description', default='Items you have recently viewed.'),
                    help_action=self._mt_t('help.recent_items.action', default='Click an item to reopen it.'),
                    empty={'icon': '\U0001f553', 'message': self._mt_t('empty.message.recent_items', default='No recent activity yet.')},
                ),
                self._mt_tab_spec(
                    'accessible_published', ('Open',), self._load_my_work_viewer_published_rows,
                    short=self._mt_t('tab.accessible_published', default='Accessible Items'),
                    subtitle=self._mt_t('subtitle.accessible_published', default='Published items currently available in your access scope.'),
                    help_desc=self._mt_t('help.accessible_published.description', default='Published items currently available in your access scope.'),
                    help_action=self._mt_t('help.accessible_published.action', default='Click an item to open and read it.'),
                    empty={'icon': '\U0001f4da', 'message': self._mt_t('empty.message.accessible_published', default='No published items are available in your access scope.')},
                ),
            ]
            if self._bookmark_feature_enabled():
                specs.insert(1, self._mt_tab_spec(
                    'saved_items', ('Open',), self._load_my_work_viewer_saved_rows,
                    short=self._mt_t('tab.saved_items', default='Saved Items'),
                    subtitle=self._mt_t('subtitle.saved_items', default='Items you have bookmarked for quick access.'),
                    help_desc=self._mt_t('help.saved_items.description', default='Items you have bookmarked for quick access.'),
                    help_action=self._mt_t('help.saved_items.action', default='Click an item to open it. Remove the bookmark if you no longer need it here.'),
                    empty={'icon': '\U0001f516', 'message': self._mt_t('empty.message.saved_items', default='No bookmarks yet.')},
                ))
            return specs
        if role == ROLES['EDITOR']:
            return [
                self._mt_tab_spec(
                    'my_drafts', ('Open',), self._load_my_work_editor_drafts_rows,
                    short=self._mt_t('tab.my_drafts', default='My Drafts'),
                    subtitle=self._mt_t('subtitle.my_drafts', default='Items you are working on but have not yet submitted for review.'),
                    help_desc=self._mt_t('help.my_drafts.description', default="Items you're currently working on but haven't yet submitted for review."),
                    help_action=self._mt_t('help.my_drafts.action', default='Click an item to continue editing or submit it for review.'),
                    empty={'icon': '\U0001f4dd', 'message': self._mt_t('empty.message.my_drafts', default='No drafts yet. Create one to get started.')},
                    empty_action={'label': self._mt_t('empty.action.new_asset', default='Open Capture Wizard'), 'target': ('Model', 'Capture Wizard')},
                ),
                self._mt_tab_spec(
                    'returned_changes', ('Open', 'View Feedback', 'Submit for Review'), self._load_my_work_editor_returned_rows,
                    short=self._mt_t('tab.returned_changes', default='Returned to Me'),
                    subtitle=self._mt_t('subtitle.returned_changes', default='Items reviewers sent back to you with feedback.'),
                    help_desc=self._mt_t('help.returned_changes.description', default='Items a reviewer sent back to you with feedback.'),
                    help_action=self._mt_t('help.returned_changes.action', default='Open the item, read the feedback, make the requested changes, then submit again.'),
                    empty={'icon': '\U0001f389', 'message': all_clear},
                ),
                self._mt_tab_spec(
                    'submission_fixes', ('Open',), self._load_my_work_editor_fix_rows,
                    short=self._mt_t('tab.submission_fixes', default='Need Fixes'),
                    subtitle=self._mt_t('subtitle.submission_fixes', default='Drafts that cannot yet be submitted because something is missing.'),
                    help_desc=self._mt_t('help.submission_fixes.description', default='Drafts that fail submission requirements.'),
                    help_action=self._mt_t('help.submission_fixes.action', default='Open the item to see what needs fixing, complete the requirements, then submit for review.'),
                    empty={'icon': '\U0001f389', 'message': all_clear},
                ),
                self._mt_tab_spec(
                    'submitted_waiting', ('Open',), self._load_my_work_editor_submitted_rows,
                    short=self._mt_t('tab.submitted_waiting', default='With Reviewer'),
                    subtitle=self._mt_t('subtitle.submitted_waiting', default='Items you have submitted that are now under review.'),
                    help_desc=self._mt_t('help.submitted_waiting.description', default="Items you've submitted that are now being reviewed."),
                    help_action=self._mt_t('help.submitted_waiting.action', default="Wait for the reviewer's decision."),
                    empty={'icon': '\U0001f4ed', 'message': all_clear},
                ),
                self._mt_tab_spec(
                    'published_due_revision', ('Open', 'Open for Revision'), self._load_my_work_editor_due_rows,
                    short=self._mt_t('tab.published_due_revision', default='Needs Revision'),
                    subtitle=self._mt_t('subtitle.published_due_revision', default='Published items you own that may need content updates.'),
                    help_desc=self._mt_t('help.published_due_revision.description', default='Published items you own that may benefit from a content refresh.'),
                    help_action=self._mt_t('help.published_due_revision.action', default='Open the item to update its content, then resubmit through the normal flow.'),
                    empty={'icon': '\U0001f389', 'message': all_clear},
                ),
            ]
        if role == ROLES['REVIEWER']:
            return [
                self._mt_tab_spec(
                    'validation_assigned', ('Review', 'Approve Publish', 'Request Changes', 'Open'), self._load_my_work_reviewer_validation_rows,
                    short=self._mt_t('tab.validation_assigned', default='Validation Queue'),
                    subtitle=self._mt_t('subtitle.validation_assigned', default='Items awaiting your initial validation decision.'),
                    help_desc=self._mt_t('help.validation_assigned.description', default='Items waiting for your initial validation before they can be published.'),
                    help_action=self._mt_t('help.validation_assigned.action', default='Click an item, review it carefully, then choose: Approve Publish, Request Changes, or Reject.'),
                    empty={'icon': '\U0001f389', 'message': all_clear},
                ),
                self._mt_tab_spec(
                    'periodic_assigned', ('Mark Reviewed', 'Open'), self._load_my_work_reviewer_periodic_rows,
                    short=self._mt_t('tab.periodic_assigned', default='Periodic Reviews'),
                    subtitle=self._mt_t('subtitle.periodic_assigned', default='Published items you are assigned to review periodically.'),
                    help_desc=self._mt_t('help.periodic_assigned.description', default='Published items you are assigned to review periodically.'),
                    help_action=self._mt_t('help.periodic_assigned.action', default="Open each item, verify it's still accurate, then click 'Mark Reviewed'."),
                    empty={'icon': '\U0001f4c5', 'message': all_clear},
                ),
                self._mt_tab_spec(
                    'overdue_assigned', ('Mark Reviewed', 'Open'), self._load_my_work_reviewer_overdue_rows,
                    short=self._mt_t('tab.overdue_assigned', default='Overdue'),
                    subtitle=self._mt_t('subtitle.overdue_assigned', default='Periodic reviews you are assigned to that are overdue.'),
                    help_desc=self._mt_t('help.overdue_assigned.description', default='Periodic reviews assigned to you whose due date has passed.'),
                    help_action=self._mt_t('help.overdue_assigned.action', default='Open each item and complete the review as soon as possible.'),
                    empty={'icon': '\U0001f389', 'message': all_clear},
                ),
                self._mt_tab_spec(
                    'recently_reviewed', ('Open',), self._load_my_work_reviewer_recent_rows,
                    short=self._mt_t('tab.recently_reviewed', default='Recently Reviewed'),
                    subtitle=self._mt_t('subtitle.recently_reviewed', default='Your recent periodic review activity.'),
                    help_desc=self._mt_t('help.recently_reviewed.description', default='Your recent periodic review activity.'),
                    help_action=self._mt_t('help.recently_reviewed.action', default='No action required — open an item to view its current state.'),
                    empty={'icon': '\U0001f553', 'message': all_clear},
                ),
                self._mt_tab_spec(
                    'returned_sent_back', ('Open',), self._load_my_work_reviewer_returned_rows,
                    short=self._mt_t('tab.returned_sent_back', default='Sent Back'),
                    subtitle=self._mt_t('subtitle.returned_sent_back', default='Items you sent back to editors with requested changes.'),
                    help_desc=self._mt_t('help.returned_sent_back.description', default='Items you returned to editors with requested changes.'),
                    help_action=self._mt_t('help.returned_sent_back.action', default='No action required — these are waiting on editors.'),
                    empty={'icon': '\U0001f4ed', 'message': all_clear},
                ),
            ]
        return [
            self._mt_tab_spec(
                'stuck_items', ('Open',), self._load_my_work_admin_stuck_rows,
                short=self._mt_t('tab.stuck_items', default='Stuck Items'),
                subtitle=self._mt_t('subtitle.stuck_items', default='Items frozen in the workflow that need your intervention.'),
                help_desc=self._mt_t('help.stuck_items.description', default='Items frozen in workflow that need administrator intervention.'),
                help_action=self._mt_t('help.stuck_items.action', default='Open the item to investigate, then unblock or reassign as needed.'),
                empty={'icon': '\U0001f389', 'message': all_clear},
            ),
            self._mt_tab_spec(
                'broken_governance', ('Open', 'Fix'), self._load_my_work_admin_broken_rows,
                short=self._mt_t('tab.broken_governance', default='Orphaned Items'),
                subtitle=self._mt_t('subtitle.broken_governance', default='Items missing critical governance metadata.'),
                help_desc=self._mt_t('help.broken_governance.description', default='Items missing critical governance metadata like a validator or review schedule.'),
                help_action=self._mt_t('help.broken_governance.action', default='Open the item and assign the missing fields.'),
                empty={'icon': '\U0001f389', 'message': all_clear},
            ),
            self._mt_tab_spec(
                'overdue_issues', ('Open',), self._load_my_work_admin_overdue_rows,
                short=self._mt_t('tab.overdue_issues', default='Overdue'),
                subtitle=self._mt_t('subtitle.overdue_issues', default='Published items with missed review deadlines.'),
                help_desc=self._mt_t('help.overdue_issues.description', default='Published items whose periodic review deadline has passed without being reviewed.'),
                help_action=self._mt_t('help.overdue_issues.action', default='Open each item and either trigger a review or reassign it to an active reviewer.'),
                empty={'icon': '\U0001f389', 'message': all_clear},
            ),
            self._mt_tab_spec(
                'exception_queue', ('Open',), self._load_my_work_admin_exception_rows,
                short=self._mt_t('tab.exception_queue', default='Exceptions'),
                subtitle=self._mt_t('subtitle.exception_queue', default='Exceptional cases requiring administrator supervision.'),
                help_desc=self._mt_t('help.exception_queue.description', default='Exceptional cases that fall outside normal workflow rules and need administrator judgement.'),
                help_action=self._mt_t('help.exception_queue.action', default='Investigate the exception, then resolve, dismiss, or escalate.'),
                empty={'icon': '\U0001f389', 'message': all_clear},
            ),
            self._mt_tab_spec(
                'global_snapshot', ('Open',), self._load_my_work_admin_snapshot_rows,
                short=self._mt_t('tab.global_snapshot', default='Snapshot'),
                subtitle=self._mt_t('subtitle.global_snapshot', default='A high-level view of the governance workload.'),
                help_desc=self._mt_t('help.global_snapshot.description', default='A high-level view of governance workload across the knowledge base.'),
                help_action=self._mt_t('help.global_snapshot.action', default='Use this snapshot to spot bottlenecks and reassign workload.'),
                empty={'icon': '\U0001f4ca', 'message': all_clear},
            ),
        ]

    def _rebuild_my_work_tabs(self, force=False):
        if not hasattr(self, 'my_work_notebook'):
            return
        actor_id, role = get_current_user(self)
        role = normalize_role(role)
        if not actor_id:
            return
        if (not force) and self._my_work_last_role == role:
            return
        self._my_work_last_role = role
        self._render_my_work_role_banner(role)
        for tab_id in self.my_work_notebook.tabs():
            self.my_work_notebook.forget(tab_id)
        self._my_work_tabs.clear()
        self._my_work_tab_ids.clear()
        self._my_work_tab_order = []
        for spec in self._my_work_tab_specs_for_current_user():
            frame = ttk.Frame(self.my_work_notebook)
            frame.grid_rowconfigure(1, weight=1)
            frame.grid_columnconfigure(0, weight=1)
            self.my_work_notebook.add(frame, text=spec['short_label'])
            tab_id = self.my_work_notebook.tabs()[-1]
            self._my_work_tab_order.append(spec['key'])
            self._my_work_tab_ids[spec['key']] = tab_id
            self._my_work_tabs[spec['key']] = self._build_my_work_tab(frame, spec)
        self._refresh_all_my_work_tab_counts()
        if self._my_work_tab_order:
            self.my_work_notebook.select(self._my_work_tab_ids[self._my_work_tab_order[0]])
            self._ensure_my_work_tab_loaded(self._my_work_tab_order[0])

    def _refresh_all_my_work_tab_counts(self):
        for key, tab in self._my_work_tabs.items():
            if tab.get('loaded'):
                continue
            try:
                rows = tab['spec']['loader']()
            except Exception:
                rows = []
            tab['count'] = len(rows)
            self._update_my_work_tab_label(key)

    def _render_my_work_role_banner(self, role):
        container = getattr(self, 'my_work_banner_container', None)
        if container is None:
            return
        for child in container.winfo_children():
            child.destroy()
        role_key = (role or '').lower() or 'viewer'
        banner_key = f'my_tasks.banner.{role_key}'
        level = _BANNER_LEVEL_BY_ROLE.get(role, 'info')
        banner = create_info_banner(container, banner_key, level=level, tr_func=self.tr)
        banner.pack(fill='x')

    def _build_my_work_tab(self, frame, spec):
        frame.grid_rowconfigure(0, weight=0)
        frame.grid_rowconfigure(1, weight=1)
        frame.grid_rowconfigure(2, weight=0)
        frame.grid_columnconfigure(0, weight=1)

        head = ttk.Frame(frame)
        head.grid(row=0, column=0, sticky='ew', padx=8, pady=(8, 4))
        head.grid_columnconfigure(2, weight=1)

        ttk.Label(head, text=spec['short_label'], font=SECTION_FONT).grid(row=0, column=0, sticky='w')
        help_btn = create_help_button(
            head,
            on_click=lambda s=spec: self._show_my_work_help_popup(s),
            size='tiny',
        )
        help_btn.grid(row=0, column=1, sticky='w', padx=(8, 0))
        ttk.Button(
            head,
            text=self._mw_t('action.refresh', default='Refresh'),
            command=lambda k=spec['key']: self._refresh_my_work_tab(k),
        ).grid(row=0, column=3, sticky='e')
        ttk.Label(head, text=spec['subtitle'], font=SMALL_FONT, foreground='gray').grid(row=1, column=0, columnspan=4, sticky='w', pady=(2, 0))

        content = ttk.Frame(frame)
        content.grid(row=1, column=0, sticky='nsew', padx=8, pady=(4, 4))
        content.grid_rowconfigure(0, weight=1)
        content.grid_columnconfigure(0, weight=1)

        cols = ('type', 'id', 'title', 'status', 'why_here', 'next_actor', 'when', 'action')
        tv = ttk.Treeview(content, columns=cols, show='headings', selectmode='browse')
        for col, txt, w, anchor, stretch in (
            ('type', self._mw_t('table.type', default='Type'), 70, 'center', False),
            ('id', self._mw_t('table.id', default='ID'), 50, 'center', False),
            ('title', self._mw_t('table.title', default='Title'), 220, 'w', True),
            ('status', self._mw_t('table.status', default='Status'), 90, 'center', False),
            ('why_here', self._mw_t('table.why_here', default='Why this is here'), 220, 'w', True),
            ('next_actor', self._mt_t('table.next_step', default='Next Step'), 110, 'center', False),
            ('when', self._mt_t('table.due_date', default='Due Date'), 90, 'center', False),
            ('action', self._mt_t('table.action', default='Action'), 90, 'center', False),
        ):
            tv.heading(col, text=txt)
            tv.column(col, width=w, anchor=anchor, stretch=stretch)
        tv.grid(row=0, column=0, sticky='nsew')
        yscroll = ttk.Scrollbar(content, orient='vertical', command=tv.yview)
        yscroll.grid(row=0, column=1, sticky='ns')
        xscroll = ttk.Scrollbar(content, orient='horizontal', command=tv.xview)
        xscroll.grid(row=1, column=0, sticky='ew')
        tv.configure(yscrollcommand=yscroll.set, xscrollcommand=xscroll.set)

        empty_callback = None
        empty_action = spec.get('empty_action')
        if empty_action and empty_action.get('target'):
            target_page, target_tab = empty_action['target']

            def _navigate(_p=target_page, _t=target_tab):
                navigator = getattr(self, '_navigate_to_target', None)
                if callable(navigator):
                    navigator(_p, _t)
                else:
                    show_page = getattr(self, 'show_page', None)
                    if callable(show_page):
                        show_page(_p)

            empty_callback = _navigate

        empty_state = create_empty_state(
            content,
            icon=spec.get('empty_icon') or '\U0001f4ed',
            message_key=spec.get('empty_message') or self._mw_t('empty.default', default='No items to display.'),
            action_text_key=(empty_action or {}).get('label') if empty_callback else None,
            action_callback=empty_callback,
            tr_func=None,
            anchor='top',
        )

        bar = ttk.Frame(frame)
        bar.grid(row=2, column=0, sticky='ew', padx=8, pady=(0, 8))
        buttons = {}
        for i, action in enumerate(spec.get('actions', ())):
            cmd = (lambda a=action, k=spec['key']: self._my_work_action(k, a))
            action_key = f"action.{action.lower().replace(' ', '_')}"
            btn = ttk.Button(bar, text=self._mw_t(action_key, default=action), command=cmd)
            btn.grid(row=0, column=i, sticky='w', padx=(0, 6))
            self._register_guarded_button(btn, cmd, kind='secondary')
            buttons[action] = btn
        status_var = tk.StringVar(value=self._mw_t('hint.select_row_open', default='Select a row to open.'))
        ttk.Label(bar, textvariable=status_var, font=SMALL_FONT, foreground='gray').grid(row=0, column=max(1, len(buttons)), sticky='w', padx=(8, 0))
        tv.bind('<<TreeviewSelect>>', lambda _e, k=spec['key']: self._update_my_work_action_states(k))
        tv.bind('<Double-1>', lambda _e, k=spec['key']: self._my_work_action(k, 'Open'))
        return {
            'spec': spec,
            'tree': tv,
            'rows': {},
            'buttons': buttons,
            'status_var': status_var,
            'loaded': False,
            'content': content,
            'empty_state': empty_state,
            'count': 0,
        }

    def _my_work_tab_key_for_selected(self):
        if not hasattr(self, 'my_work_notebook'):
            return None
        selected = self.my_work_notebook.select()
        for k, tab_id in self._my_work_tab_ids.items():
            if tab_id == selected:
                return k
        return None

    def _on_my_work_tab_changed(self, _event=None):
        key = self._my_work_tab_key_for_selected()
        if key:
            self._ensure_my_work_tab_loaded(key)

    def _ensure_my_work_tab_loaded(self, key):
        tab = self._my_work_tabs.get(key)
        if tab and not tab.get('loaded'):
            self._refresh_my_work_tab(key)

    def _refresh_my_work_tab(self, key):
        tab = self._my_work_tabs.get(key)
        if not tab:
            return
        rows = tab['spec']['loader']()
        self._render_my_work_tab_rows(key, rows)
        tab['loaded'] = True

    def _render_my_work_tab_rows(self, key, rows):
        tab = self._my_work_tabs.get(key)
        if not tab:
            return
        tv = tab['tree']
        for iid in tv.get_children():
            tv.delete(iid)
        tab['rows'].clear()
        for row in rows:
            can_view, view_reason = self._my_work_view_permission(row)
            title = self._my_work_title_label(row, can_view)
            when_value = row.get('due_date') or row.get('when') or row.get('next_review_date') or row.get('created_at') or '—'
            iid = f"{row.get('item_type','note')}:{row.get('id','0')}:{len(tab['rows'])}"
            out = dict(row)
            out['_view_reason'] = view_reason
            tab['rows'][iid] = out
            tv.insert('', 'end', iid=iid, values=(self._my_work_type_label(row), row.get('id', '—'), title, row.get('status') or '—', row.get('why_here') or '—', row.get('next_actor') or '—', when_value, row.get('primary_action') or self._mw_t('action.open', default='Open')))
        tab['count'] = len(rows)
        self._update_my_work_tab_label(key)
        empty_state = tab.get('empty_state')
        if rows:
            if empty_state is not None:
                empty_state.grid_forget()
            tv.grid(row=0, column=0, sticky='nsew')
        else:
            tv.grid_remove()
            if empty_state is not None:
                empty_state.grid(row=0, column=0, sticky='nsew')
            tab['status_var'].set(tab['spec'].get('empty_message') or self._mw_t('empty.default', default='No items to display.'))
        self._update_my_work_action_states(key)

    def _update_my_work_tab_label(self, key):
        tab = self._my_work_tabs.get(key)
        if not tab:
            return
        tab_id = self._my_work_tab_ids.get(key)
        if tab_id is None or not hasattr(self, 'my_work_notebook'):
            return
        short = tab['spec'].get('short_label') or tab['spec'].get('title') or key
        count = tab.get('count', 0)
        label = self._mt_t('tab_label_fmt', default='{title} ({count})', title=short, count=count)
        try:
            self.my_work_notebook.tab(tab_id, text=label)
        except tk.TclError:
            pass

    def _show_my_work_help_popup(self, spec):
        title = spec.get('help_title') or spec.get('short_label') or ''
        description = spec.get('help_description') or ''
        action_hint = spec.get('help_action') or ''

        popup = tk.Toplevel(self.my_work_notebook.winfo_toplevel())
        popup.title(self._mt_t('help.title_fmt', default='About: {title}', title=title))
        popup.transient(self.my_work_notebook.winfo_toplevel())
        popup.resizable(False, False)

        body = ttk.Frame(popup, padding=(16, 14))
        body.pack(fill='both', expand=True)

        ttk.Label(body, text=title, font=SECTION_FONT).pack(anchor='w')
        ttk.Separator(body, orient='horizontal').pack(fill='x', pady=(6, 8))

        ttk.Label(
            body,
            text=self._mt_t('help.description_label', default='Description'),
            font=BODY_FONT,
            foreground='gray',
        ).pack(anchor='w')
        ttk.Label(body, text=description, font=BODY_FONT, wraplength=440, justify='left').pack(anchor='w', pady=(2, 10))

        ttk.Label(
            body,
            text=self._mt_t('help.action_label', default='What to do'),
            font=BODY_FONT,
            foreground='gray',
        ).pack(anchor='w')
        ttk.Label(body, text=action_hint, font=BODY_FONT, wraplength=440, justify='left').pack(anchor='w', pady=(2, 12))

        ttk.Button(
            body,
            text=self._mt_t('help.close', default='Close'),
            command=popup.destroy,
        ).pack(anchor='e')

        popup.update_idletasks()
        try:
            parent = self.my_work_notebook.winfo_toplevel()
            px = parent.winfo_rootx() + max(0, (parent.winfo_width() - popup.winfo_width()) // 2)
            py = parent.winfo_rooty() + max(0, (parent.winfo_height() - popup.winfo_height()) // 3)
            popup.geometry(f"+{px}+{py}")
        except Exception:
            pass
        popup.grab_set()
        popup.focus_set()

    def _load_my_work_editor_drafts_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['EDITOR']).get('my_drafts', [])

    def _load_my_work_editor_returned_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['EDITOR']).get('returned_changes', [])

    def _load_my_work_editor_fix_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['EDITOR']).get('submission_fixes', [])

    def _load_my_work_editor_submitted_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['EDITOR']).get('submitted_waiting', [])

    def _load_my_work_editor_due_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['EDITOR']).get('published_due_revision', [])

    def _load_my_work_reviewer_validation_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['REVIEWER']).get('validation_assigned', [])

    def _load_my_work_reviewer_periodic_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['REVIEWER']).get('periodic_assigned', [])

    def _load_my_work_reviewer_overdue_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['REVIEWER']).get('overdue_assigned', [])

    def _load_my_work_reviewer_recent_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['REVIEWER']).get('recently_reviewed', [])

    def _load_my_work_reviewer_returned_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['REVIEWER']).get('returned_sent_back', [])

    def _load_my_work_admin_stuck_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['ADMIN']).get('stuck_items', [])

    def _load_my_work_admin_broken_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['ADMIN']).get('broken_governance', [])

    def _load_my_work_admin_overdue_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['ADMIN']).get('overdue_issues', [])

    def _load_my_work_admin_exception_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['ADMIN']).get('exception_queue', [])

    def _load_my_work_admin_snapshot_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['ADMIN']).get('global_snapshot', [])

    def _load_my_work_viewer_recent_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['VIEWER']).get('recent_items', [])

    def _load_my_work_viewer_saved_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['VIEWER']).get('saved_items', [])

    def _load_my_work_viewer_published_rows(self):
        actor_id, _role = get_current_user(self)
        return self._my_work_queue_data(actor_id, ROLES['VIEWER']).get('accessible_published', [])

    def _load_my_work_empty_rows(self):
        return []

    def _my_work_type_label(self, row):
        if row.get('item_type') == 'process':
            return self._mw_t('type.process', default='Process')
        if row.get('item_type') == 'asset':
            asset_type = (row.get('asset_type') or row.get('entity_kind') or 'ADR').upper()
            return self._mw_t('type.' + asset_type.lower(), default=asset_type)
        if row.get('item_type') == 'summary':
            return self._mw_t('type.summary', default='Summary')
        return self._mw_t('type.search', default='Search')

    def _my_work_title_label(self, row, can_view):
        if row.get('item_type') == 'search':
            return row.get('title') or ''
        if row.get('item_type') == 'process':
            if can_view:
                return row.get('name') or row.get('title') or ''
            return self._mw_t('restricted.process_prefix_fmt', default='[Access denied] process #{id}', id=row.get('id'))
        if row.get('item_type') == 'asset':
            if can_view:
                return row.get('title') or ''
            return self._mw_t('restricted.asset_prefix_fmt', default='[Access denied] asset #{id}', id=row.get('id'))
        return row.get('title') or ''

    def _my_work_view_permission(self, row):
        actor_id, role = get_current_user(self)
        if row.get('item_type') == 'search':
            return False, self._mw_t('reason.search_informational', default='Search history entry is informational.')
        if row.get('item_type') == 'summary':
            return False, self._mw_t('reason.summary_informational', default='Summary row is informational.')
        if row.get('item_type') == 'process':
            return can_view_process(row, actor_id, role)
        return can_view_asset(row, actor_id, role)

    def _my_work_action_allowed(self, row, action):
        actor_id, role = get_current_user(self)
        if action == 'Bookmark':
            return row.get('item_type') in ('process', 'asset'), self._mw_t('reason.save_bookmark', default='Save this item in bookmarks.')
        if action == 'Remove bookmark':
            return row.get('item_type') in ('process', 'asset'), self._mw_t('reason.remove_bookmark', default='Remove saved bookmark.')
        if action in ('Open', 'Review', 'Fix'):
            if not bool(row.get('open_action_allowed', True)):
                return False, row.get('_view_reason') or self._mw_t('reason.read_only_unavailable', default='Read-only access is unavailable for this row.')
            if row.get('item_type') == 'process' and not get_process_by_id(row.get('id')):
                return False, self._mw_t('reason.process_unavailable_fmt', default='Process #{id} is no longer available.', id=row.get('id'))
            if row.get('item_type') == 'asset' and not get_knowledge_asset(row.get('id')):
                return False, self._mw_t('reason.asset_unavailable_fmt', default='Asset #{id} is no longer available.', id=row.get('id'))
            return self._my_work_view_permission(row)
        if action == 'Open for Revision':
            if not bool(row.get('workflow_action_allowed', True)):
                return False, self._mw_t('reason.no_workflow_action', default='No workflow action for this row.')
            if row.get('item_type') == 'process' and not get_process_by_id(row.get('id')):
                return False, item_missing_text('Process', row.get('id'))
            if row.get('item_type') == 'asset' and not get_knowledge_asset(row.get('id')):
                return False, item_missing_text('Asset', row.get('id'))
            return self._my_work_view_permission(row)
        if row.get('item_type') == 'search':
            return False, self._mw_t('reason.search_no_open', default='Search row has no open action.')
        if not bool(row.get('workflow_action_allowed', True)):
            return False, self._mw_t('reason.read_only', default='Read-only access.')
        if row.get('item_type') == 'process':
            process = get_process_by_id(row['id']) or {}
            if not process:
                return False, item_missing_text('Process', row.get('id'))
            if action == 'Submit for Review':
                return can_submit_for_review(process, actor_id, role), self._mw_t('reason.submit_draft', default='Submit draft into validation workflow.')
            if action == 'Approve Publish':
                return can_approve_publish(process, actor_id, role), self._mw_t('reason.approve_publish', default='Approve and publish validated item.')
            if action == 'Request Changes':
                return can_request_changes_entity('Process', process, actor_id, role)
            if action == 'Mark Reviewed':
                ok, reason = can_actor_mark_reviewed(actor_id, role, 'Process', process)
                return ok, self._mark_reviewed_reason_text(process, reason)
            if action == 'View Feedback':
                ok = int(process.get('has_pending_feedback') or 0) == 1
                return ok, self._mw_t('reason.open_feedback', default='Open latest review feedback.') if ok else self._mw_t('reason.no_feedback', default='No pending feedback.')
        else:
            asset = get_knowledge_asset(row['id']) or {}
            if not asset:
                return False, item_missing_text('Asset', row.get('id'))
            if action == 'Submit for Review':
                return can_submit_asset_for_review(asset, actor_id, role)
            if action == 'Approve Publish':
                return can_publish_asset(asset, actor_id, role)
            if action == 'Request Changes':
                return can_request_changes_entity((asset.get('asset_type') or 'ADR').upper(), asset, actor_id, role)
            if action == 'Mark Reviewed':
                kind = (asset.get('asset_type') or 'ADR').upper()
                ok, reason = can_actor_mark_reviewed(actor_id, role, kind, asset)
                return ok, self._mark_reviewed_reason_text(asset, reason)
            if action == 'View Feedback':
                ok = int(asset.get('has_pending_feedback') or 0) == 1
                return ok, self._mw_t('reason.open_feedback', default='Open latest review feedback.') if ok else self._mw_t('reason.no_feedback', default='No pending feedback.')
        return False, self._mw_t('reason.action_unavailable', default='Action unavailable.')

    def _my_work_selected_row(self, section_key):
        section = (getattr(self, '_my_work_tabs', {}) or {}).get(section_key)
        if not section:
            return None
        sel = section['tree'].selection()
        if not sel:
            return None
        return section['rows'].get(sel[0])

    def _update_my_work_action_states(self, section_key):
        section = (getattr(self, '_my_work_tabs', {}) or {}).get(section_key)
        if not section:
            return
        row = self._my_work_selected_row(section_key)
        if not row:
            for action, btn in section['buttons'].items():
                self._set_button_state(btn, False, self._mw_t('reason.select_item', default='Select an item to continue.'))
            section['status_var'].set(self._mw_t('hint.select_item', default='Select an item to continue.'))
            return
        is_read_only = bool(row.get('open_action_allowed', False)) and not bool(row.get('workflow_action_allowed', False))
        if is_read_only:
            section['status_var'].set(self._mw_t('hint.read_only', default='Read-only access: you can open this item, but workflow actions are not available.'))
        else:
            section['status_var'].set(self._mw_t('selected_fmt', default='Selected {type} #{id}', type=self._my_work_type_label(row), id=row.get('id')))
        for action, btn in section['buttons'].items():
            allowed, reason = self._my_work_action_allowed(row, action)
            self._set_button_state(btn, allowed, reason)

    def _my_work_open_row(self, row):
        if not bool(row.get('open_action_allowed', True)):
            messagebox.showwarning(self._mw_t('dialog.open_title', default='Open'), row.get('_view_reason') or self._mw_t('dialog.item_not_openable', default='Item is not openable.'))
            return
        allowed, reason = self._my_work_view_permission(row)
        if not allowed:
            messagebox.showwarning(self._mw_t('dialog.open_title', default='Open'), reason)
            return
        log_recent_activity(self.current_user_actor_id, row.get('item_type'), row.get('id'))
        self._governance_open_row({'type': 'Process' if row.get('item_type') == 'process' else self._my_work_type_label(row), 'id': row.get('id')})

    def _my_work_action(self, section_key, action):
        row = self._my_work_selected_row(section_key)
        if not row:
            return
        allowed, reason = self._my_work_action_allowed(row, action)
        if not allowed:
            messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), action_unavailable_text(action, reason))
            return
        if action in ('Open', 'Review', 'Fix'):
            self._my_work_open_row(row)
            return
        if action == 'Bookmark':
            add_bookmark(self.current_user_actor_id, row.get('item_type'), row.get('id'))
        elif action == 'Remove bookmark':
            remove_bookmark(self.current_user_actor_id, row.get('item_type'), row.get('id'))
        elif action == 'View Feedback':
            self._open_feedback_popup(row.get('item_type'), row.get('id'))
            return
        elif action == 'Request Changes':
            self._governance_request_changes_row({'type': 'Process' if row.get('item_type') == 'process' else self._my_work_type_label(row), 'id': row.get('id')})
        elif action == 'Submit for Review':
            if row.get('item_type') == 'process':
                process = get_process_by_id(row['id'])
                if not process:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), stale_action_text(action))
                    self.refresh_my_work()
                    return
                allowed = can_submit_for_review(process, self.current_user_actor_id, self._current_user_role())
                if not allowed:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), action_unavailable_text(action, stale_action_text(action)))
                    self.refresh_my_work()
                    return
                try:
                    update_process_status(row['id'], 'Under Review', actor_id=self.current_user_actor_id, context='My Work')
                except (PermissionError, ValueError):
                    return messagebox.showwarning(
                        self._mw_t('dialog.action_unavailable_title', default='Action unavailable'),
                        self.tr('model.process.dialog.refresh'),
                    )
            else:
                asset = get_knowledge_asset(row['id'])
                if not asset:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), stale_action_text(action))
                    self.refresh_my_work()
                    return
                allowed, reason = can_submit_asset_for_review(asset, self.current_user_actor_id, self._current_user_role())
                if not allowed:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), action_unavailable_text(action, reason))
                    self.refresh_my_work()
                    return
                update_knowledge_asset_status(row['id'], 'Under Review', actor_id=self.current_user_actor_id, context='My Work')
        elif action == 'Approve Publish':
            if row.get('item_type') == 'process':
                process = get_process_by_id(row['id'])
                if not process:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), stale_action_text(action))
                    self.refresh_my_work()
                    return
                allowed = can_approve_publish(process, self.current_user_actor_id, self._current_user_role())
                if not allowed:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), action_unavailable_text(action, stale_action_text(action)))
                    self.refresh_my_work()
                    return
                try:
                    update_process_status(row['id'], 'Published', actor_id=self.current_user_actor_id, context='My Work')
                except (PermissionError, ValueError):
                    return messagebox.showwarning(
                        self._mw_t('dialog.action_unavailable_title', default='Action unavailable'),
                        self.tr('model.process.dialog.refresh'),
                    )
            else:
                asset = get_knowledge_asset(row['id'])
                if not asset:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), stale_action_text(action))
                    self.refresh_my_work()
                    return
                allowed, reason = can_publish_asset(asset, self.current_user_actor_id, self._current_user_role())
                if not allowed:
                    messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), action_unavailable_text(action, reason))
                    self.refresh_my_work()
                    return
                try:
                    update_knowledge_asset_status(row['id'], 'Published', actor_id=self.current_user_actor_id, context='My Work')
                except AssetVersionConflict:
                    return messagebox.showwarning(
                        self._mw_t('dialog.action_unavailable_title', default='Action unavailable'),
                        self.tr('model.ka.dialog.version_conflict', default='This version cannot be published because its predecessor is no longer current.'),
                    )
        elif action == 'Open for Revision':
            self._my_work_open_row(row)
            return
        elif action == 'Mark Reviewed':
            if row.get('item_type') == 'process':
                entity = get_process_by_id(row['id']) or {}
                kind = 'Process'
            else:
                entity = get_knowledge_asset(row['id']) or {}
                kind = (entity.get('asset_type') or self._my_work_type_label(row) or 'ADR').upper()
            allowed, reason, reason_code = self._mark_reviewed_permission(kind, entity)
            self._log_review_action_execute(self.current_user_actor_id, kind, row['id'], allowed, reason_code)
            if not allowed:
                messagebox.showwarning(self._mw_t('dialog.action_unavailable_title', default='Action unavailable'), reason)
                return
            if row.get('item_type') == 'process':
                mark_process_reviewed(row['id'], actor_id=self.current_user_actor_id, context='My Work')
            else:
                mark_knowledge_asset_reviewed(row['id'], actor_id=self.current_user_actor_id, context='My Work')
        self.refresh_my_work()

    def refresh_my_work(self):
        if not hasattr(self, 'my_work_notebook'):
            return
        self._my_work_queue_cache = {}
        self._rebuild_my_work_tabs(force=False)
        for key, tab in self._my_work_tabs.items():
            tab['loaded'] = False
        self._refresh_all_my_work_tab_counts()
        key = self._my_work_tab_key_for_selected() or (self._my_work_tab_order[0] if getattr(self, '_my_work_tab_order', None) else None)
        if key:
            self._refresh_my_work_tab(key)
