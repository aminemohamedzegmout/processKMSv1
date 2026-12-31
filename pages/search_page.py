import tkinter as tk
from tkinter import ttk, messagebox
import time

import ttkbootstrap as tb

from services.asset_service import get_knowledge_assets_by_ids, insert_ka_feedback
from services.search_service import (
    insert_retrieval_metric,
    insert_search_feedback,
    run_unified_search,
)

from services.activity_service import add_bookmark, has_bookmark, remove_bookmark
from rendering.widgets import Tooltip
from ui_shared.shared_ui import (
    set_button_enabled as set_shared_button_enabled,
    set_tooltip as set_shared_tooltip,
)
from governance import can_view_asset, can_view_process, get_current_user, log_access_denied
from ui_infra.interaction_messages import access_denied_text
from ui_components.design_system import create_page_header, create_empty_state


PADX, PADY = 12, 8

# Map from `result_type` (returned by search_service) to a friendly icon and a
# localization key that yields the badge label. Anything not in this map falls
# back to a neutral marker.
TYPE_INFO = {
    'Process': ('⚙️', 'search.v2.type_badge.process', 'info'),
    'KA': ('\U0001f4c4', 'search.v2.type_badge.knowledge_article', 'success'),
    'ADR': ('\U0001f4cb', 'search.v2.type_badge.decision_record', 'warning'),
    'SOP': ('\U0001f4d1', 'search.v2.type_badge.procedure', 'info'),
    'FAQ': ('❓', 'search.v2.type_badge.faq', 'secondary'),
    'CHECKLIST': ('☑️', 'search.v2.type_badge.checklist', 'info'),
    'AAR': ('\U0001f4da', 'search.v2.type_badge.lessons_learned', 'secondary'),
}

# UI label (already-localized) → list of `result_type` values to keep.
def _type_filter_map(tr):
    return {
        tr('search.v2.filter.type.all', default='All types'): None,
        tr('search.v2.filter.type.processes', default='Processes'): {'Process'},
        tr('search.v2.filter.type.knowledge_articles', default='Knowledge Articles'): {'KA'},
        tr('search.v2.filter.type.decision_records', default='Decision Records'): {'ADR'},
        tr('search.v2.filter.type.procedures', default='Procedures'): {'SOP'},
        tr('search.v2.filter.type.faqs', default='FAQs'): {'FAQ'},
        tr('search.v2.filter.type.checklists', default='Checklists'): {'CHECKLIST'},
        tr('search.v2.filter.type.lessons_learned', default='Lessons Learned'): {'AAR'},
    }


def _status_filter_map(tr):
    return {
        tr('search.v2.filter.status.all', default='All statuses'): None,
        tr('search.v2.filter.status.published', default='Published'): {'Published'},
        tr('search.v2.filter.status.under_review', default='Under Review'): {'Under Review'},
        tr('search.v2.filter.status.draft', default='Draft'): {'Draft'},
        tr('status.superseded', default='Superseded'): {'Superseded'},
        tr('status.retired', default='Retired'): {'Retired'},
    }


def _open_help_popup(parent, title, body, close_label='Close'):
    """Modal-ish popup that displays a multiline help message."""
    top = tk.Toplevel(parent)
    top.title(title)
    top.transient(parent.winfo_toplevel())
    top.resizable(False, False)
    container = ttk.Frame(top, padding=16)
    container.pack(fill='both', expand=True)
    ttk.Label(container, text=title, font=('Segoe UI', 14, 'bold')).pack(anchor='w', pady=(0, 8))
    ttk.Label(
        container,
        text=body,
        font=('Segoe UI', 10),
        justify='left',
        wraplength=480,
    ).pack(anchor='w')
    ttk.Button(container, text=close_label, command=top.destroy).pack(anchor='e', pady=(12, 0))
    top.bind('<Escape>', lambda _e: top.destroy())
    top.update_idletasks()
    try:
        top.grab_set()
    except tk.TclError:
        pass
    top.focus_set()
    return top


class SearchPageMixin:
    def _sch(self, key, default=None, **kwargs):
        return self.tr(f'search.{key}', default=default, **kwargs)

    def _v2(self, key, default=None, **kwargs):
        return self.tr(f'search.v2.{key}', default=default, **kwargs)

    # ------------------------------------------------------------------
    # Bookmark helpers (unchanged behaviour, used by other pages too).
    # ------------------------------------------------------------------
    def _bookmark_button_text(self, item_type, item_id):
        if not self._bookmark_feature_enabled() or not self.current_user_actor_id or not item_id:
            return self._sch('bookmark.off', default='☆ Bookmark')
        return self._sch('bookmark.on', default='⭐ Bookmarked') if has_bookmark(self.current_user_actor_id, item_type, item_id) else self._sch('bookmark.off', default='☆ Bookmark')

    def _refresh_process_bookmark_ui(self):
        if not hasattr(self, 'btn_process_bookmark'):
            return
        enabled = self._bookmark_feature_enabled() and self.selected_process_id is not None
        self.process_bookmark_var.set(self._bookmark_button_text('process', self.selected_process_id))
        self._set_button_state(
            self.btn_process_bookmark,
            enabled,
            self._sch('hint.save_to_my_work', default='Save this item to My Work.') if enabled else self._sch('hint.select_process_first', default='Select a process first.'),
        )

    def _refresh_asset_bookmark_ui(self):
        if not hasattr(self, 'ka_btn_bookmark'):
            return
        enabled = self._bookmark_feature_enabled() and self.current_asset_id is not None and not self.ka_is_draft_session
        self.ka_bookmark_var.set(self._bookmark_button_text('asset', self.current_asset_id))
        self._set_button_state(
            self.ka_btn_bookmark,
            enabled,
            self._sch('hint.save_to_my_work', default='Save this item to My Work.') if enabled else self._sch('hint.open_saved_asset_first', default='Open a saved asset first.'),
        )

    def _toggle_process_bookmark(self):
        pid = self.selected_process_id
        if not self._bookmark_feature_enabled() or not pid:
            return
        if has_bookmark(self.current_user_actor_id, 'process', pid):
            remove_bookmark(self.current_user_actor_id, 'process', pid)
        else:
            add_bookmark(self.current_user_actor_id, 'process', pid)
        self._refresh_process_bookmark_ui()
        self.refresh_my_work()

    def _toggle_asset_bookmark(self):
        aid = self.current_asset_id
        if not self._bookmark_feature_enabled() or not aid:
            return
        if has_bookmark(self.current_user_actor_id, 'asset', aid):
            remove_bookmark(self.current_user_actor_id, 'asset', aid)
        else:
            add_bookmark(self.current_user_actor_id, 'asset', aid)
        self._refresh_asset_bookmark_ui()
        self.refresh_my_work()

    def _selected_search_row(self):
        sel = self.search_results_tv.selection() if hasattr(self, 'search_results_tv') else []
        if not sel:
            return None, None
        return self._row_to_item(sel[0])

    def _row_to_item(self, iid):
        meta = (getattr(self, '_search_row_meta', {}) or {}).get(iid)
        if not meta:
            return None, None
        item_type = 'process' if meta.get('result_type') == 'Process' else 'asset'
        return item_type, meta.get('item_id')

    def _toggle_search_row_bookmark(self):
        item_type, item_id = self._selected_search_row()
        if not item_type or not self._bookmark_feature_enabled():
            return
        selected = self.search_results_tv.selection() if hasattr(self, 'search_results_tv') else []
        restricted_reason = getattr(self, '_search_restricted_reasons', {}).get(selected[0]) if selected else None
        if restricted_reason:
            messagebox.showwarning(self._sch('dialog.bookmark_unavailable_title', default='Bookmark unavailable'), restricted_reason)
            return
        if has_bookmark(self.current_user_actor_id, item_type, item_id):
            remove_bookmark(self.current_user_actor_id, item_type, item_id)
        else:
            add_bookmark(self.current_user_actor_id, item_type, item_id)
        self.refresh_my_work()
        self._refresh_preview_bookmark_button()

    def _on_search_result_context_menu(self, event):
        if not self._bookmark_feature_enabled() or not hasattr(self, 'search_results_tv'):
            return
        row_id = self.search_results_tv.identify_row(event.y)
        if not row_id:
            return
        self.search_results_tv.selection_set(row_id)
        self.search_results_tv.focus(row_id)
        item_type, item_id = self._selected_search_row()
        if not item_type:
            return
        has_bm = has_bookmark(self.current_user_actor_id, item_type, item_id)
        restricted_reason = getattr(self, '_search_restricted_reasons', {}).get(row_id)
        menu = tk.Menu(self, tearoff=0)
        if restricted_reason:
            menu.add_command(label=self._sch('bookmark.unavailable_restricted', default='Bookmark unavailable (restricted)'), state='disabled')
        else:
            menu.add_command(label=self._sch('bookmark.remove', default='Remove bookmark') if has_bm else self._sch('bookmark.add', default='Bookmark'), command=self._toggle_search_row_bookmark)
        menu.tk_popup(event.x_root, event.y_root)

    # ------------------------------------------------------------------
    # Page layout
    # ------------------------------------------------------------------
    def _build_search_tab(self, frm):
        frm.grid_columnconfigure(0, weight=1)
        frm.grid_rowconfigure(4, weight=1)

        self._search_row_meta = {}
        self._search_restricted_reasons = {}
        self._search_filter_cache = []
        self._feedback_toast_after_id = None
        self._search_preview_iid = None
        self._search_has_run = False

        # ---- Row 0: page header + help icon ----
        header_row = ttk.Frame(frm)
        header_row.grid(row=0, column=0, sticky='ew')
        header_row.grid_columnconfigure(0, weight=1)
        header = create_page_header(
            header_row,
            'search.page.title',
            'search.page.subtitle',
            tr_func=self.tr,
        )
        header.grid(row=0, column=0, sticky='ew')
        help_btn = ttk.Button(
            header_row,
            text=self._v2('help.icon', default='?'),
            width=3,
            command=self._open_search_help,
        )
        help_btn.grid(row=0, column=1, sticky='ne', padx=(0, PADX), pady=(8, 0))
        Tooltip(help_btn, self._v2('help.tooltip', default='How search works'))

        # ---- Row 1: prominent search bar ----
        ask_row = ttk.Frame(frm)
        ask_row.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(PADY, 6))
        ask_row.grid_columnconfigure(1, weight=1)
        ttk.Label(
            ask_row,
            text=self._v2('search.icon', default='\U0001f50d'),
            font=('Segoe UI', 18),
        ).grid(row=0, column=0, padx=(0, 8))
        self.q_var = tk.StringVar()
        self.search_entry = ttk.Entry(
            ask_row,
            textvariable=self.q_var,
            font=('Segoe UI', 13),
        )
        self.search_entry.grid(row=0, column=1, sticky='ew', ipady=6)
        self._search_placeholder = self._v2(
            'search.placeholder',
            default="Try: 'tax calculation', 'onboarding process', 'incident response'",
        )
        self._set_search_placeholder()
        self.search_entry.bind('<FocusIn>', self._on_search_entry_focus_in)
        self.search_entry.bind('<FocusOut>', self._on_search_entry_focus_out)
        self.search_entry.bind('<Return>', lambda _e: self.do_ask())
        try:
            ask_btn = tb.Button(
                ask_row,
                text=self._v2('search.button', default='\U0001f50d  Ask'),
                bootstyle='primary',
                command=self.do_ask,
                width=14,
            )
        except Exception:
            ask_btn = ttk.Button(
                ask_row,
                text=self._v2('search.button', default='\U0001f50d  Ask'),
                command=self.do_ask,
                width=14,
            )
        ask_btn.grid(row=0, column=2, padx=(10, 0), ipady=4)
        self._search_ask_btn = ask_btn

        # ---- Row 2: filter row ----
        filter_row = ttk.Frame(frm)
        filter_row.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(0, 6))
        ttk.Label(filter_row, text=self._v2('filter.type.label', default='Type:')).grid(row=0, column=0, padx=(0, 6))
        self.search_type_filter_var = tk.StringVar(value=self._v2('filter.type.all', default='All types'))
        type_values = list(_type_filter_map(self.tr).keys())
        self._type_filter_combo = ttk.Combobox(
            filter_row,
            textvariable=self.search_type_filter_var,
            values=type_values,
            state='readonly',
            width=22,
        )
        self._type_filter_combo.grid(row=0, column=1, padx=(0, 16))
        self._type_filter_combo.bind('<<ComboboxSelected>>', lambda _e: self._apply_filters())

        ttk.Label(filter_row, text=self._v2('filter.status.label', default='Status:')).grid(row=0, column=2, padx=(0, 6))
        self.search_status_filter_var = tk.StringVar(value=self._v2('filter.status.all', default='All statuses'))
        status_values = list(_status_filter_map(self.tr).keys())
        self._status_filter_combo = ttk.Combobox(
            filter_row,
            textvariable=self.search_status_filter_var,
            values=status_values,
            state='readonly',
            width=18,
        )
        self._status_filter_combo.grid(row=0, column=3)
        self._status_filter_combo.bind('<<ComboboxSelected>>', lambda _e: self._apply_filters())

        # ---- Row 3: results summary (hidden until first search) ----
        self.search_results_summary_var = tk.StringVar(value='')
        self._summary_label = ttk.Label(
            frm,
            textvariable=self.search_results_summary_var,
            font=('Segoe UI', 10, 'bold'),
        )
        self._summary_label.grid(row=3, column=0, sticky='w', padx=PADX, pady=(2, 4))
        self._summary_label.grid_remove()

        # ---- Row 4: split area (results 60% | preview 40%) ----
        split = ttk.Frame(frm)
        split.grid(row=4, column=0, sticky='nsew', padx=PADX, pady=(0, 4))
        split.grid_columnconfigure(0, weight=3, uniform='split')
        split.grid_columnconfigure(1, weight=2, uniform='split')
        split.grid_rowconfigure(0, weight=1)

        self._results_holder = ttk.Frame(split)
        self._results_holder.grid(row=0, column=0, sticky='nsew', padx=(0, 6))
        self._results_holder.grid_rowconfigure(0, weight=1)
        self._results_holder.grid_columnconfigure(0, weight=1)
        self._build_results_treeview(self._results_holder)
        self._build_empty_states(self._results_holder)

        self._preview_pane = ttk.Frame(split, relief='groove', borderwidth=1, padding=(12, 12))
        self._preview_pane.grid(row=0, column=1, sticky='nsew')
        self._build_preview_pane(self._preview_pane)

        # ---- Row 5: feedback row (hidden until a result is opened) ----
        self.feedback_row = ttk.Frame(frm)
        self.feedback_row.grid(row=5, column=0, sticky='ew', padx=PADX, pady=(0, PADY))
        self.feedback_row.grid_columnconfigure(2, weight=1)
        ttk.Label(
            self.feedback_row,
            text=self._v2('feedback.context_label', default='Was this result useful? Tell us:'),
            font=('Segoe UI', 10, 'bold'),
        ).grid(row=0, column=0, sticky='w', padx=(0, 10))
        feedback_buttons = ttk.Frame(self.feedback_row)
        feedback_buttons.grid(row=0, column=1, sticky='w')
        self.btn_search_solved = ttk.Button(feedback_buttons, text=self._sch('feedback.solved', default='Solved ✅'), command=lambda: self._log_search_feedback(True))
        self.btn_search_solved.grid(row=0, column=0, padx=(0, 6))
        self.btn_search_not_solved = ttk.Button(feedback_buttons, text=self._sch('feedback.not_solved', default='Not solved ❌'), command=lambda: self._log_search_feedback(False))
        self.btn_search_not_solved.grid(row=0, column=1, padx=(0, 6))
        self.btn_search_unsolved = self.btn_search_not_solved
        self.btn_ka_helpful = ttk.Button(feedback_buttons, text=self._sch('feedback.helpful', default='Helpful ✅'), command=lambda: self._record_search_ka_feedback(True))
        self.btn_ka_helpful.grid(row=0, column=2, padx=(0, 6))
        self.btn_ka_not_helpful = ttk.Button(feedback_buttons, text=self._sch('feedback.not_helpful', default='Not helpful ❌'), command=lambda: self._record_search_ka_feedback(False))
        self.btn_ka_not_helpful.grid(row=0, column=3, padx=(0, 6))
        feedback_help = ttk.Button(
            feedback_buttons,
            text=self._v2('feedback.help.icon', default='?'),
            width=3,
            command=self._open_feedback_help,
        )
        feedback_help.grid(row=0, column=4, padx=(8, 0))
        Tooltip(feedback_help, self._v2('feedback.help.tooltip', default='About feedback'))

        try:
            self.search_feedback_toast = tb.Label(
                self.feedback_row,
                text='',
                bootstyle='inverse-success',
                anchor='center',
                padding=(10, 6),
            )
        except Exception:
            self.search_feedback_toast = ttk.Label(
                self.feedback_row,
                text='',
                anchor='center',
                background='#16a34a',
                foreground='white',
                padding=(10, 6),
            )
        self.search_feedback_toast.grid(row=1, column=0, columnspan=3, sticky='ew', pady=(8, 0))
        self.search_feedback_toast.grid_remove()

        # Backwards-compat StringVars used by the old layout (other pages may
        # still reference them). They are no longer surfaced in the UI but
        # keeping them avoids AttributeError if external code touches them.
        self.search_feedback_status_var = tk.StringVar(value='')
        self.search_empty_var = tk.StringVar(value='')

        self._set_button_state(self.btn_search_solved, False, self._sch('hint.run_ask', default='Run Ask first'))
        self._set_button_state(self.btn_search_not_solved, False, self._sch('hint.run_ask', default='Run Ask first'))
        self._set_button_state(self.btn_ka_helpful, False, self._sch('hint.open_ka_first', default='Open a Knowledge Article result first'))
        self._set_button_state(self.btn_ka_not_helpful, False, self._sch('hint.open_ka_first', default='Open a Knowledge Article result first'))

        self.feedback_row.grid_remove()

        self._show_initial_empty_state()
        self._render_preview_empty()

    # ------------------------------------------------------------------
    # Sub-builders
    # ------------------------------------------------------------------
    def _build_results_treeview(self, parent):
        cols = ('asset_type', 'item_id', 'name', 'status', 'version', 'classification')
        self._results_tv_frame = ttk.Frame(parent)
        self._results_tv_frame.grid(row=0, column=0, sticky='nsew')
        self._results_tv_frame.grid_columnconfigure(0, weight=1)
        self._results_tv_frame.grid_rowconfigure(0, weight=1)

        self.search_results_tv = ttk.Treeview(
            self._results_tv_frame,
            columns=cols,
            show='headings',
            selectmode='browse',
        )
        headings = {
            'asset_type': self._sch('table.type', default='Type'),
            'item_id': 'ID',
            'name': self._sch('table.name', default='Name'),
            'status': self._sch('table.status', default='Status'),
            'version': self._sch('table.version', default='Version'),
            'classification': self._sch('table.classification', default='Classification'),
        }
        # Tighter widths so the classification column never gets clipped on
        # the right, even when the right-side preview pane uses 40% of the
        # available width.
        widths = {
            'asset_type': 80,
            'item_id': 60,
            'name': 240,
            'status': 110,
            'version': 70,
            'classification': 110,
        }
        anchors = {'item_id': 'center', 'version': 'center', 'status': 'center'}
        for col in cols:
            self.search_results_tv.heading(col, text=headings[col])
            self.search_results_tv.column(col, width=widths[col], anchor=anchors.get(col, 'w'), stretch=(col == 'name'))
        self.search_results_tv.grid(row=0, column=0, sticky='nsew')
        tv_sb = ttk.Scrollbar(self._results_tv_frame, orient='vertical', command=self.search_results_tv.yview)
        tv_sb.grid(row=0, column=1, sticky='ns')
        self.search_results_tv.configure(yscrollcommand=tv_sb.set)
        self.search_results_tv.tag_configure('restricted', foreground='#9ca3af')

        self.search_results_tv.bind('<Double-1>', self._on_search_result_open)
        self.search_results_tv.bind('<<TreeviewSelect>>', self._on_search_selection_change)
        self.search_results_tv.bind('<Button-3>', self._on_search_result_context_menu)
        self.search_results_tv.bind('<Return>', self._on_search_result_open)
        self.search_results_tv.bind('<KP_Enter>', self._on_search_result_open)

    def _build_empty_states(self, parent):
        # Both empty-state frames share the cell that the treeview occupies;
        # only one widget is `grid()`-ed at any time.
        self._empty_initial = create_empty_state(
            parent,
            icon='\U0001f50d',
            message_key='search.v2.empty.initial.title',
            tr_func=self.tr,
            anchor='center',
        )
        ttk.Label(
            self._empty_initial.winfo_children()[0],
            text=self._v2('empty.initial.subtitle', default='Search across all processes and knowledge assets you have access to.'),
            foreground='gray',
            wraplength=420,
            justify='center',
        ).pack(pady=(2, 0))

        self._empty_no_results = ttk.Frame(parent)
        no_inner = ttk.Frame(self._empty_no_results)
        no_inner.place(relx=0.5, rely=0.5, anchor='center')
        ttk.Label(no_inner, text='❓', font=('Segoe UI', 24)).pack(pady=(0, 4))
        self._no_results_title_var = tk.StringVar(value='')
        ttk.Label(
            no_inner,
            textvariable=self._no_results_title_var,
            font=('Segoe UI', 11),
            foreground='gray',
            wraplength=420,
            justify='center',
        ).pack(pady=(0, 6))
        ttk.Label(
            no_inner,
            text=self._v2('empty.no_results.subtitle', default='Try different keywords or check your spelling.'),
            font=('Segoe UI', 10),
            foreground='gray',
            wraplength=420,
            justify='center',
        ).pack()

    def _build_preview_pane(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(99, weight=1)

        self._preview_empty_frame = ttk.Frame(parent)
        self._preview_empty_frame.grid(row=0, column=0, sticky='nsew')
        empty_inner = ttk.Frame(self._preview_empty_frame)
        empty_inner.place(relx=0.5, rely=0.5, anchor='center')
        ttk.Label(empty_inner, text='\U0001f4d6', font=('Segoe UI', 22), foreground='gray').pack(pady=(0, 6))
        ttk.Label(
            empty_inner,
            text=self._v2('preview.empty', default='Select a result to see details'),
            font=('Segoe UI', 11),
            foreground='gray',
            wraplength=320,
            justify='center',
        ).pack()

        self._preview_content_frame = ttk.Frame(parent)
        self._preview_content_frame.grid(row=0, column=0, sticky='nsew')
        self._preview_content_frame.grid_columnconfigure(0, weight=1)

        title_row = ttk.Frame(self._preview_content_frame)
        title_row.grid(row=0, column=0, sticky='ew', pady=(0, 6))
        title_row.grid_columnconfigure(2, weight=1)
        self._preview_icon_var = tk.StringVar(value='')
        ttk.Label(title_row, textvariable=self._preview_icon_var, font=('Segoe UI', 18)).grid(row=0, column=0, padx=(0, 6))
        try:
            self._preview_type_badge = tb.Label(title_row, text='', bootstyle='inverse-info', padding=(8, 2), font=('Segoe UI', 9))
        except Exception:
            self._preview_type_badge = ttk.Label(title_row, text='', background='#0ea5e9', foreground='white', padding=(8, 2), font=('Segoe UI', 9))
        self._preview_type_badge.grid(row=0, column=1, padx=(0, 8))

        self._preview_title_var = tk.StringVar(value='')
        ttk.Label(
            self._preview_content_frame,
            textvariable=self._preview_title_var,
            font=('Segoe UI', 14, 'bold'),
            wraplength=360,
            justify='left',
        ).grid(row=1, column=0, sticky='w', pady=(0, 4))

        self._preview_status_var = tk.StringVar(value='')
        try:
            self._preview_status_badge = tb.Label(self._preview_content_frame, textvariable=self._preview_status_var, bootstyle='inverse-secondary', padding=(8, 2), font=('Segoe UI', 9))
        except Exception:
            self._preview_status_badge = ttk.Label(self._preview_content_frame, textvariable=self._preview_status_var, background='#94a3b8', foreground='white', padding=(8, 2), font=('Segoe UI', 9))
        self._preview_status_badge.grid(row=2, column=0, sticky='w', pady=(0, 8))

        ttk.Label(
            self._preview_content_frame,
            text=self._v2('preview.summary_label', default='Summary'),
            font=('Segoe UI', 9, 'bold'),
            foreground='gray',
        ).grid(row=3, column=0, sticky='w')
        self._preview_summary_var = tk.StringVar(value='')
        ttk.Label(
            self._preview_content_frame,
            textvariable=self._preview_summary_var,
            wraplength=360,
            justify='left',
            font=('Segoe UI', 10),
        ).grid(row=4, column=0, sticky='w', pady=(0, 8))

        ttk.Label(
            self._preview_content_frame,
            text=self._v2('preview.owner_label', default='Owner'),
            font=('Segoe UI', 9, 'bold'),
            foreground='gray',
        ).grid(row=5, column=0, sticky='w')
        self._preview_owner_var = tk.StringVar(value='')
        ttk.Label(
            self._preview_content_frame,
            textvariable=self._preview_owner_var,
            font=('Segoe UI', 10),
        ).grid(row=6, column=0, sticky='w', pady=(0, 6))

        ttk.Label(
            self._preview_content_frame,
            text=self._v2('preview.updated_label', default='Last updated'),
            font=('Segoe UI', 9, 'bold'),
            foreground='gray',
        ).grid(row=7, column=0, sticky='w')
        self._preview_updated_var = tk.StringVar(value='')
        ttk.Label(
            self._preview_content_frame,
            textvariable=self._preview_updated_var,
            font=('Segoe UI', 10),
        ).grid(row=8, column=0, sticky='w', pady=(0, 6))

        ttk.Label(
            self._preview_content_frame,
            text=self._v2('preview.tags_label', default='Tags'),
            font=('Segoe UI', 9, 'bold'),
            foreground='gray',
        ).grid(row=9, column=0, sticky='w')
        self._preview_tags_var = tk.StringVar(value='')
        ttk.Label(
            self._preview_content_frame,
            textvariable=self._preview_tags_var,
            font=('Segoe UI', 10),
            wraplength=360,
            justify='left',
        ).grid(row=10, column=0, sticky='w', pady=(0, 8))

        self._preview_restricted_var = tk.StringVar(value='')
        try:
            self._preview_restricted_label = tb.Label(
                self._preview_content_frame,
                textvariable=self._preview_restricted_var,
                bootstyle='warning',
                padding=(8, 6),
                font=('Segoe UI', 10),
                wraplength=360,
                justify='left',
            )
        except Exception:
            self._preview_restricted_label = ttk.Label(
                self._preview_content_frame,
                textvariable=self._preview_restricted_var,
                background='#fde68a',
                foreground='#92400e',
                padding=(8, 6),
                font=('Segoe UI', 10),
                wraplength=360,
                justify='left',
            )
        self._preview_restricted_label.grid(row=11, column=0, sticky='ew', pady=(0, 8))
        self._preview_restricted_label.grid_remove()

        action_row = ttk.Frame(self._preview_content_frame)
        action_row.grid(row=12, column=0, sticky='w', pady=(4, 0))
        try:
            self._preview_open_btn = tb.Button(
                action_row,
                text=self._v2('preview.action.open', default='Open'),
                bootstyle='primary',
                command=self._on_search_result_open,
            )
            self._preview_bookmark_btn = tb.Button(
                action_row,
                text=self._v2('preview.action.bookmark', default='☆ Bookmark'),
                bootstyle='secondary-outline',
                command=self._toggle_search_row_bookmark,
            )
        except Exception:
            self._preview_open_btn = ttk.Button(
                action_row,
                text=self._v2('preview.action.open', default='Open'),
                command=self._on_search_result_open,
            )
            self._preview_bookmark_btn = ttk.Button(
                action_row,
                text=self._v2('preview.action.bookmark', default='☆ Bookmark'),
                command=self._toggle_search_row_bookmark,
            )
        self._preview_open_btn.grid(row=0, column=0, padx=(0, 6))
        self._preview_bookmark_btn.grid(row=0, column=1)

        # Initially the preview content is hidden — show empty state.
        self._preview_content_frame.grid_remove()

    # ------------------------------------------------------------------
    # State helpers
    # ------------------------------------------------------------------
    def _show_initial_empty_state(self):
        self._results_tv_frame.grid_remove()
        self._empty_no_results.grid_remove()
        self._empty_initial.grid(row=0, column=0, sticky='nsew')
        self._summary_label.grid_remove()

    def _show_no_results_state(self, query):
        self._results_tv_frame.grid_remove()
        self._empty_initial.grid_remove()
        self._no_results_title_var.set(
            self._v2('empty.no_results.title', default="No results found for '{query}'", query=query)
        )
        self._empty_no_results.grid(row=0, column=0, sticky='nsew')

    def _show_results_state(self):
        self._empty_initial.grid_remove()
        self._empty_no_results.grid_remove()
        self._results_tv_frame.grid(row=0, column=0, sticky='nsew')

    def _render_preview_empty(self):
        self._preview_content_frame.grid_remove()
        self._preview_empty_frame.grid(row=0, column=0, sticky='nsew')
        self._search_preview_iid = None

    # ------------------------------------------------------------------
    # Placeholder + popup helpers
    # ------------------------------------------------------------------
    def _set_search_placeholder(self):
        self.search_entry.delete(0, 'end')
        self.search_entry.insert(0, self._search_placeholder)
        try:
            self.search_entry.configure(foreground='#6b7280')
        except tk.TclError:
            pass

    def _on_search_entry_focus_in(self, _event=None):
        if self.search_entry.get() == self._search_placeholder:
            self.search_entry.delete(0, 'end')
            try:
                self.search_entry.configure(foreground='')
            except tk.TclError:
                pass

    def _on_search_entry_focus_out(self, _event=None):
        if not self.search_entry.get().strip():
            self._set_search_placeholder()

    def _open_search_help(self):
        _open_help_popup(
            self,
            self._v2('help.title', default='How search works'),
            self._v2('help.body', default=''),
            close_label=self._v2('help.close', default='Close'),
        )

    def _open_feedback_help(self):
        _open_help_popup(
            self,
            self._v2('feedback.help.title', default='About feedback'),
            self._v2('feedback.help.body', default=''),
            close_label=self._v2('help.close', default='Close'),
        )

    # ------------------------------------------------------------------
    # Search execution
    # ------------------------------------------------------------------
    def do_ask(self):
        raw_query = self.q_var.get().strip()
        if raw_query == self._search_placeholder:
            raw_query = ''
        query = raw_query.strip()
        self.q_var.set(query)
        if not query:
            return

        self.search_session_start_ts = time.time()
        self.last_search_query = query
        self.last_opened_result_process_id = None
        self.last_opened_result_asset_type = None
        self.last_opened_result_asset_id = None
        self._search_has_run = True

        actor_id, role = get_current_user(self)
        results = run_unified_search(query)
        self._get_search_process_catalog()
        by_id = self._search_processes_by_id
        asset_ids = [item.get('asset_id') for item in results if item.get('result_type') != 'Process']
        asset_rows = get_knowledge_assets_by_ids(asset_ids)
        assets_by_id = {asset['id']: asset for asset in asset_rows}

        normalized = []
        for item in results:
            if item['result_type'] == 'Process':
                pid = item['process_id']
                full_proc = by_id.get(pid, {'id': pid, 'classification': item.get('classification')})
                can_view, reason = can_view_process(full_proc, actor_id, role)
                normalized.append({
                    'result_type': 'Process',
                    'item_id': pid,
                    'name': item.get('name') or '',
                    'status': item.get('status') or '',
                    'version': item.get('version') or '',
                    'classification': item.get('classification') or '',
                    'description': full_proc.get('description', '') if isinstance(full_proc, dict) else '',
                    'owner_actor_id': full_proc.get('owner_actor_id') if isinstance(full_proc, dict) else None,
                    'effective_date': full_proc.get('effective_date') if isinstance(full_proc, dict) else None,
                    'can_view': can_view,
                    'reason': reason,
                })
            else:
                aid = item['asset_id']
                full_asset = assets_by_id.get(aid) or item
                can_view, reason = can_view_asset(full_asset, actor_id, role)
                asset_type = item.get('result_type') or 'ADR'
                normalized.append({
                    'result_type': asset_type,
                    'item_id': aid,
                    'name': item.get('title') or item.get('name') or '',
                    'status': item.get('status') or '',
                    'version': item.get('version') or '',
                    'classification': item.get('classification') or '',
                    'description': '',
                    'owner_actor_id': full_asset.get('owner_actor_id') if isinstance(full_asset, dict) else None,
                    'effective_date': full_asset.get('effective_date') if isinstance(full_asset, dict) else None,
                    'process_id': full_asset.get('process_id') if isinstance(full_asset, dict) else None,
                    'can_view': can_view,
                    'reason': reason,
                })

        self.last_search_results = results  # preserved for downstream metric/feedback code paths
        self._search_filter_cache = normalized

        # Hide feedback row + reset preview for a fresh search.
        self.feedback_row.grid_remove()
        self._render_preview_empty()
        self._hide_feedback_toast()

        self._apply_filters()

    def _apply_filters(self):
        if not self._search_has_run:
            return
        type_map = _type_filter_map(self.tr)
        status_map = _status_filter_map(self.tr)
        type_filter = type_map.get(self.search_type_filter_var.get())
        status_filter = status_map.get(self.search_status_filter_var.get())

        rows = self._search_filter_cache or []
        if type_filter is not None:
            rows = [r for r in rows if r.get('result_type') in type_filter]
        if status_filter is not None:
            rows = [r for r in rows if (r.get('status') or '') in status_filter]

        self._populate_treeview(rows)

        total = len(self._search_filter_cache)
        shown = len(rows)
        self._summary_label.grid()
        if shown == 0:
            query = self.last_search_query or ''
            self.search_results_summary_var.set(
                self._v2('results.count_zero', default='0 matching items')
            )
            self._show_no_results_state(query)
            self._render_preview_empty()
        else:
            if shown == total:
                self.search_results_summary_var.set(
                    self._v2('results.count_fmt', default='Results: {count} found', count=shown)
                )
            else:
                self.search_results_summary_var.set(
                    self._v2('results.count_filtered_fmt', default='Results: {shown} shown ({total} total)', shown=shown, total=total)
                )
            self._show_results_state()

    def _populate_treeview(self, rows):
        self.search_results_tv.delete(*self.search_results_tv.get_children())
        self._search_row_meta = {}
        self._search_restricted_reasons = {}
        for row in rows:
            asset_type_label = row['result_type']
            row_id = (
                f"process:{row['item_id']}"
                if asset_type_label == 'Process'
                else f"asset:{row['item_id']}"
            )
            can_view = row.get('can_view', True)
            display_name = row['name']
            if not can_view:
                display_name = '\U0001f512  ' + (
                    self._sch('restricted.process', default='[Access denied] process #{id}', id=row['item_id'])
                    if asset_type_label == 'Process'
                    else self._sch('restricted.asset', default='[Access denied] Asset #{id}', id=row['item_id'])
                )
                status = self._sch('restricted.status', default='Restricted')
                version = self._sch('common.none', default='—')
            else:
                status = self.tr_status(row['status'])
                version = row['version']
            self.search_results_tv.insert(
                '',
                'end',
                iid=row_id,
                values=(asset_type_label, row['item_id'], display_name, status, version, row['classification']),
            )
            if not can_view:
                self.search_results_tv.item(row_id, tags=('restricted',))
                self._search_restricted_reasons[row_id] = row.get('reason') or self._v2('lock.tooltip', default='')
            self._search_row_meta[row_id] = row

    # ------------------------------------------------------------------
    # Preview pane
    # ------------------------------------------------------------------
    def _render_preview_for_row(self, iid):
        meta = self._search_row_meta.get(iid)
        if not meta:
            self._render_preview_empty()
            return
        self._preview_empty_frame.grid_remove()
        self._preview_content_frame.grid(row=0, column=0, sticky='nsew')

        info = TYPE_INFO.get(meta['result_type'], ('', None, 'secondary'))
        icon, badge_key, badge_style = info
        self._preview_icon_var.set(icon)
        badge_text = self._v2_or_raw(badge_key) if badge_key else meta['result_type']
        try:
            self._preview_type_badge.configure(text=badge_text, bootstyle=f'inverse-{badge_style}')
        except tk.TclError:
            self._preview_type_badge.configure(text=badge_text)

        title_text = meta['name']
        if not meta.get('can_view', True):
            title_text = '\U0001f512  ' + title_text
        self._preview_title_var.set(title_text)

        status = meta.get('status') or self._sch('common.none', default='—')
        self._preview_status_var.set(status)

        if meta.get('can_view', True):
            self._preview_restricted_label.grid_remove()
            description = (meta.get('description') or '').strip()
            if description:
                excerpt = description[:200] + ('…' if len(description) > 200 else '')
            else:
                excerpt = self._v2('preview.no_excerpt', default='No preview available.')
            self._preview_summary_var.set(excerpt)
        else:
            self._preview_restricted_var.set(meta.get('reason') or self._v2('preview.restricted_message', default=''))
            self._preview_restricted_label.grid()
            self._preview_summary_var.set(self._v2('preview.restricted_message', default=''))

        owner_id = meta.get('owner_actor_id')
        if owner_id:
            self._preview_owner_var.set(self._lookup_actor_name(owner_id))
        else:
            self._preview_owner_var.set(self._v2('preview.unknown_owner', default='—'))

        effective = meta.get('effective_date') or ''
        self._preview_updated_var.set(effective or self._v2('preview.unknown_date', default='—'))

        # Tags aren't returned by the lightweight catalog/search rows; show
        # placeholder rather than fetching content per-selection. The full
        # tag list is visible after opening the item.
        self._preview_tags_var.set(self._v2('preview.no_tags', default='—'))

        # Action button states.
        if meta.get('can_view', True):
            self._set_button_state(
                self._preview_open_btn,
                True,
                self._sch('hint.open_selected_result', default='Open selected result'),
            )
        else:
            self._set_button_state(
                self._preview_open_btn,
                False,
                meta.get('reason') or self._v2('lock.tooltip', default=''),
            )
        self._search_preview_iid = iid
        self._refresh_preview_bookmark_button()

    def _refresh_preview_bookmark_button(self):
        if not hasattr(self, '_preview_bookmark_btn'):
            return
        meta = self._search_row_meta.get(self._search_preview_iid) if self._search_preview_iid else None
        if not meta:
            self._preview_bookmark_btn.configure(text=self._v2('preview.action.bookmark', default='☆ Bookmark'))
            return
        item_type = 'process' if meta['result_type'] == 'Process' else 'asset'
        if not self._bookmark_feature_enabled() or not self.current_user_actor_id or not meta.get('can_view', True):
            self._preview_bookmark_btn.configure(text=self._v2('preview.action.bookmark', default='☆ Bookmark'))
            return
        if has_bookmark(self.current_user_actor_id, item_type, meta['item_id']):
            self._preview_bookmark_btn.configure(text=self._v2('preview.action.bookmarked', default='⭐ Bookmarked'))
        else:
            self._preview_bookmark_btn.configure(text=self._v2('preview.action.bookmark', default='☆ Bookmark'))

    def _v2_or_raw(self, key):
        if not key:
            return ''
        try:
            return self.tr(key)
        except Exception:
            return key

    def _lookup_actor_name(self, actor_id):
        cache = getattr(self, '_search_actor_name_cache', None)
        if cache is None:
            cache = {}
            try:
                from data.repositories.governance_repo import get_actors_for_filter
                for row in get_actors_for_filter() or []:
                    cache[row[0]] = row[1]
            except Exception:
                pass
            self._search_actor_name_cache = cache
        return cache.get(actor_id) or f'#{actor_id}'

    # ------------------------------------------------------------------
    # Selection / open
    # ------------------------------------------------------------------
    def _on_search_selection_change(self, _event=None):
        selected = self.search_results_tv.selection() if hasattr(self, 'search_results_tv') else []
        if not selected:
            self._render_preview_empty()
            return
        self._render_preview_for_row(selected[0])

    def _on_search_result_open(self, _event=None):
        sel = self.search_results_tv.selection() if hasattr(self, 'search_results_tv') else []
        if not sel:
            return
        iid = sel[0]
        meta = self._search_row_meta.get(iid)
        if not meta:
            return
        asset_type = meta['result_type']
        item_id = meta['item_id']

        reason = self._search_restricted_reasons.get(iid)
        if reason:
            log_access_denied(
                self.current_user_actor_id,
                'process' if asset_type == 'Process' else 'knowledge_asset',
                item_id,
                reason,
                context='Search Open',
            )
            messagebox.showwarning(
                self._sch('dialog.access_restricted_title', default='Access restricted'),
                access_denied_text(reason),
            )
            return

        elapsed = None
        if self.search_session_start_ts is not None:
            elapsed = max(0.0, time.time() - self.search_session_start_ts)
        linked_process_id = item_id if asset_type == 'Process' else meta.get('process_id')
        insert_retrieval_metric(
            self.current_user_actor_id,
            self.last_search_query,
            elapsed,
            linked_process_id,
            asset_type=asset_type,
        )
        self.last_opened_result_process_id = linked_process_id
        self.last_opened_result_asset_type = asset_type
        self.last_opened_result_asset_id = item_id if asset_type != 'Process' else None

        # Reveal the contextual feedback row now that the user has actually
        # engaged with a result.
        self.feedback_row.grid()
        self._set_button_state(self.btn_search_solved, True, self._sch('hint.log_solved', default='Log solved for this query'))
        self._set_button_state(self.btn_search_not_solved, True, self._sch('hint.log_not_solved', default='Log not solved for this query'))
        is_ka = asset_type == 'KA'
        self._set_button_state(
            self.btn_ka_helpful,
            is_ka,
            self._sch('hint.log_ka_helpful', default='Log Knowledge Article helpful feedback') if is_ka else self._sch('hint.open_ka_first', default='Open a Knowledge Article result first'),
        )
        self._set_button_state(
            self.btn_ka_not_helpful,
            is_ka,
            self._sch('hint.log_ka_not_helpful', default='Log Knowledge Article not-helpful feedback') if is_ka else self._sch('hint.open_ka_first', default='Open a Knowledge Article result first'),
        )

        if asset_type == 'Process':
            self.open_process_read_view(item_id)
        else:
            self.open_asset_read_view(item_id)

    # ------------------------------------------------------------------
    # Feedback helpers
    # ------------------------------------------------------------------
    def _show_feedback_toast(self):
        try:
            self.search_feedback_toast.configure(text=self._v2('feedback.toast', default='Thanks for your feedback!'))
            self.search_feedback_toast.grid()
        except tk.TclError:
            return
        if self._feedback_toast_after_id is not None:
            try:
                self.after_cancel(self._feedback_toast_after_id)
            except Exception:
                pass
        self._feedback_toast_after_id = self.after(3500, self._hide_feedback_toast)

    def _hide_feedback_toast(self):
        if hasattr(self, 'search_feedback_toast'):
            try:
                self.search_feedback_toast.grid_remove()
            except tk.TclError:
                pass
        self._feedback_toast_after_id = None

    def _log_search_feedback(self, solved):
        query = (self.last_search_query or self.q_var.get().strip())
        if not query:
            return
        insert_search_feedback(
            self.current_user_actor_id,
            query,
            1 if solved else 0,
            process_id=self.last_opened_result_process_id,
        )
        self._set_button_state(self.btn_search_solved, False, self._sch('hint.submit_new_query', default='Submit a new query to provide more feedback'))
        self._set_button_state(self.btn_search_not_solved, False, self._sch('hint.submit_new_query', default='Submit a new query to provide more feedback'))
        self._show_feedback_toast()

    def _record_search_ka_feedback(self, helpful):
        if getattr(self, 'last_opened_result_asset_type', None) != 'KA':
            return
        aid = getattr(self, 'last_opened_result_asset_id', None)
        if not aid:
            return
        insert_ka_feedback(self.current_user_actor_id, aid, self.last_search_query, 1 if helpful else 0)
        self._set_button_state(self.btn_ka_helpful, False, self._sch('hint.submit_new_query', default='Submit a new query to provide more feedback'))
        self._set_button_state(self.btn_ka_not_helpful, False, self._sch('hint.submit_new_query', default='Submit a new query to provide more feedback'))
        self._show_feedback_toast()
