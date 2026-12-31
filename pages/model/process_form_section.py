from data.clock import utc_now
import json
import importlib
import calendar
import sqlite3
import time
import logging
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox

import services.database_compat as db_api

from database import ROLES, cleanup_abandoned_untitled_drafts, normalize_role, normalize_status, insert_access_log_entry
from database import pending_process_revision
from data.process_impact import list_impact_reviews, process_is_referenced
from ui_components.process_impact_dialog import open_impact_reviews
from data.repositories.task_repo import create_access_group, get_access_groups, get_all_employees
from services.asset_service import get_knowledge_asset
from services.process_service import (
    clone_process_with_tasks,
    compute_next_review_date,
    delete_process_cascade,
    get_all_processes,
    get_process,
    get_process_by_id,
    get_process_catalog,
    get_tasks_by_process,
    insert_process,
    insert_task,
    rewrite_process_tasks,
    update_process,
    update_process_name,
    update_process_status,
    mark_process_reviewed,
)
from governance import (
    can_actor_mark_reviewed,
    can_edit_asset,
    can_view_process,
    filter_processes_for_view,
    can_approve_publish,
    can_create_new_version,
    can_delete_process,
    can_edit_process,
    can_edit_tasks,
    can_request_changes_entity,
    can_retire_entity,
    can_save_process,
    can_submit_for_review,
    explain_approve_publish,
    explain_create_new_version,
    explain_delete_process,
    explain_edit_tasks,
    explain_save_process,
    explain_submit_for_review,
    get_current_user,
    log_access_denied,
)
from ui_shared.forms.process_fields import build_process_governance_fields, get_process_field_options
from policy.rbac import CLASSIFICATIONS
from rendering.widgets import Tooltip, bind_mousewheel
from ui_shared.shared_ui import (
    build_action_bar as build_shared_action_bar,
    guarded_command as shared_guarded_command,
    set_button_enabled as set_shared_button_enabled,
    set_tooltip as set_shared_tooltip,
    compute_missing_prereqs,
    render_prereq_summary,
    set_indicator as set_prereq_indicator,
)
from ui_components.task_editor_dialog import open_task_editor
from ui_components.scrollable_frame import ScrollableFrame
from devtools.perf import timed
from ui_infra.ui_safe import safe_configure, safe_set_var, widget_exists


PADX, PADY = 12, 8
LOGGER = logging.getLogger(__name__)


# Lifecycle stage definitions for the visual indicator (PART 2).
LIFECYCLE_STAGES = (
    ('Draft', 'process.v2.lifecycle.draft', '#3b82f6'),
    ('Under Review', 'process.v2.lifecycle.under_review', '#f59e0b'),
    ('Published', 'process.v2.lifecycle.published', '#10b981'),
    ('Superseded', 'process.v2.lifecycle.superseded', '#6366f1'),
    ('Retired', 'process.v2.lifecycle.retired', '#6b7280'),
)


# Status filter values for the Process Designer combobox (PART 5).
STATUS_FILTER_VALUES = ('all', 'draft', 'under_review', 'published', 'superseded', 'retired')


# Field help popup keys (PART 1).
FIELD_HELP_KEYS = (
    'owner', 'validator', 'effective_date', 'review_frequency',
    'classification', 'access_group',
    'task_employee', 'task_category', 'task_subtype', 'task_classification',
)


def _help_text_for_field(tr, field_key):
    """Return (title, body) translated strings for a field's help popup."""
    title_key = f'process.help.{field_key}.title'
    body_key = f'process.help.{field_key}.body'
    return tr(title_key, default=field_key.replace('_', ' ').title()), tr(body_key, default='')


class ProcessFormSectionMixin:
    # ── PART 1 / PART 11: Help popup infrastructure ───────────────────────
    def _show_help_popup(self, title, body):
        """Render a small modal dialog with a title and body text."""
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
        ttk.Label(outer, text=body, wraplength=420, justify='left').grid(row=1, column=0, sticky='w', pady=(0, 12))
        ttk.Button(
            outer,
            text=self.tr('process.help.close', default='Close'),
            command=dlg.destroy,
            style='Secondary.TButton',
        ).grid(row=2, column=0, sticky='e')
        try:
            dlg.update_idletasks()
            x = self.winfo_rootx() + max(20, (self.winfo_width() - dlg.winfo_width()) // 2)
            y = self.winfo_rooty() + max(20, (self.winfo_height() - dlg.winfo_height()) // 3)
            dlg.geometry(f'+{x}+{y}')
        except tk.TclError:
            pass

    def _show_field_help(self, field_key):
        title, body = _help_text_for_field(self.tr, field_key)
        self._show_help_popup(title, body)

    def _show_lifecycle_help(self):
        self._show_help_popup(
            self.tr('process.help.lifecycle.title', default='Process Lifecycle'),
            self.tr('process.help.lifecycle.body', default=''),
        )

    # ── PART 2: Lifecycle indicator ────────────────────────────────────────
    def _build_lifecycle_indicator(self, parent):
        wrap = ttk.Frame(parent, style='Card.TFrame', padding=(8, 6))
        wrap.grid_columnconfigure(0, weight=0)
        title_lbl = ttk.Label(
            wrap,
            text=self.tr('process.v2.lifecycle.title', default='Lifecycle'),
            font=('Segoe UI', 9, 'bold'),
        )
        title_lbl.grid(row=0, column=0, sticky='w', padx=(2, 8))

        # Help icon next to the lifecycle title — opens the lifecycle popup (PART 11).
        help_btn = ttk.Button(
            wrap,
            text=self.tr('process.help.icon', default='?'),
            width=2,
            style='Secondary.TButton',
            command=self._show_lifecycle_help,
        )
        help_btn.grid(row=0, column=1, sticky='w', padx=(0, 12))

        stages_frame = ttk.Frame(wrap)
        stages_frame.grid(row=0, column=2, sticky='ew')
        wrap.grid_columnconfigure(2, weight=1)

        self._lifecycle_stage_labels = []
        for idx, (stage_id, stage_key, _color) in enumerate(LIFECYCLE_STAGES):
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
            lbl.pack(side=tk.LEFT, padx=(0, 0))
            self._lifecycle_stage_labels.append((stage_id, lbl))
            if idx < len(LIFECYCLE_STAGES) - 1:
                arrow = ttk.Label(stages_frame, text=' → ', style='Muted.TLabel')
                arrow.pack(side=tk.LEFT, padx=2)

        return wrap

    def _update_lifecycle_indicator(self, status):
        """Highlight the currently active lifecycle stage."""
        if not getattr(self, '_lifecycle_stage_labels', None):
            return
        normalized = normalize_status(status or 'Draft')
        for stage_id, lbl in self._lifecycle_stage_labels:
            if not self._widget_is_alive(lbl):
                continue
            if stage_id == normalized:
                color = next((c for sid, _k, c in LIFECYCLE_STAGES if sid == stage_id), '#3b82f6')
                try:
                    lbl.configure(bg=color, fg='#ffffff', font=('Segoe UI', 9, 'bold'))
                except tk.TclError:
                    pass
            else:
                try:
                    lbl.configure(bg='#e5e7eb', fg='#6b7280', font=('Segoe UI', 9))
                except tk.TclError:
                    pass

    # ── PART 3: Next-step banner text ──────────────────────────────────────
    def _next_step_banner_text(self, process):
        status = normalize_status((process or {}).get('status') or 'Draft')
        if status == 'Draft':
            return self.tr(
                'process.v2.next_step.draft',
                default="What's next? Add tasks below, fill required fields, then click 'Submit for Review' to send for validation.",
            )
        if status == 'Under Review':
            validator_name = self._actor_name_by_id((process or {}).get('validator_actor_id'))
            if validator_name and validator_name != '—':
                return self.tr(
                    'process.v2.next_step.under_review',
                    default='This process is awaiting validation by {validator}. You cannot edit it during review.',
                    validator=validator_name,
                )
            return self.tr(
                'process.v2.next_step.under_review_no_validator',
                default='This process is awaiting validation. You cannot edit it during review.',
            )
        if status == 'Published':
            return self.tr(
                'process.v2.next_step.published',
                default="This process is officially active. To make changes, click 'Create New Version' to start a new draft.",
            )
        if status == 'Retired':
            return self.tr(
                'process.v2.next_step.retired',
                default='This process is archived. It cannot be edited but is preserved for audit purposes.',
            )
        if status == 'Superseded':
            return self.tr(
                'process.v2.next_step.superseded',
                default='This version has been superseded by a newer one.',
            )
        return ''

    # ── PART 8: Plain-English explain text ─────────────────────────────────
    def _plain_english_edit_reason(self, process, can_edit, can_view):
        if not can_view:
            return self.tr(
                'process.v2.explain.editable.cannot_view',
                default='You do not have permission to edit this process. Request access to view its content.',
            )
        if can_edit:
            return self.tr('process.v2.explain.editable.ok', default='You can edit this process.')
        status = normalize_status((process or {}).get('status') or 'Draft')
        if status == 'Under Review':
            validator_name = self._actor_name_by_id((process or {}).get('validator_actor_id'))
            return self.tr(
                'process.v2.explain.editable.cannot_under_review',
                default='Cannot edit because the process is currently Under Review by {validator}.',
                validator=validator_name,
            )
        if status == 'Published':
            return self.tr(
                'process.v2.explain.editable.cannot_published',
                default='Cannot edit because the process is Published. Click Create New Version to start a draft.',
            )
        if status == 'Retired':
            return self.tr(
                'process.v2.explain.editable.cannot_retired',
                default='Cannot edit because the process has been Retired.',
            )
        return self.tr(
            'process.v2.explain.editable.cannot_role',
            default='Cannot edit because your current role does not allow it.',
        )

    def _plain_english_publish_reason(self, process, can_publish, missing_fields, role):
        if can_publish:
            return self.tr('process.v2.explain.publish.ok', default='This process is ready to be published.')
        if missing_fields:
            return self.tr(
                'process.v2.explain.publish.cannot_fields',
                default='Cannot publish because required fields are missing: {fields}.',
                fields=', '.join(missing_fields),
            )
        normalized_role = normalize_role(role)
        if normalized_role not in (ROLES.get('REVIEWER'), ROLES.get('ADMIN')):
            return self.tr(
                'process.v2.explain.publish.cannot_role',
                default='Cannot publish because your role is not Reviewer or Admin.',
            )
        return self.tr(
            'process.v2.explain.publish.cannot_status',
            default='Cannot publish because the validator has not yet approved it.',
        )

    # ── PART 7b: Governance History info card update ─────────────────────
    def _update_timeline_info_card(self, process):
        if not hasattr(self, 'timeline_card_status_var'):
            return
        process = process or {}
        status = self.tr(f'status.{normalize_status(process.get("status") or "Draft").lower().replace(" ", "_")}', default=process.get('status') or 'Draft')
        try:
            self.timeline_card_status_var.set(status)
        except tk.TclError:
            return
        owner_name = self._actor_name_by_id(process.get('owner_actor_id'))
        if not owner_name or owner_name == '—':
            owner_name = self.tr('process.v2.timeline.info_card.no_owner', default='— no owner —')
        try:
            self.timeline_card_owner_var.set(owner_name)
        except tk.TclError:
            pass
        updated_at = (process.get('updated_at') or '').strip()
        try:
            self.timeline_card_updated_var.set(updated_at or self.tr('process.v2.timeline.info_card.no_date', default='—'))
        except tk.TclError:
            pass
        next_review = (process.get('next_review_date') or '').strip()
        if next_review:
            try:
                target = datetime.strptime(next_review[:10], '%Y-%m-%d').date()
                today = utc_now().date()
                delta = (target - today).days
                if delta > 0:
                    countdown = self.tr('process.v2.timeline.info_card.review_in_days', default='in {days} days', days=delta)
                elif delta == 0:
                    countdown = self.tr('process.v2.timeline.info_card.review_today', default='today')
                else:
                    countdown = self.tr('process.v2.timeline.info_card.review_overdue', default='overdue by {days} days', days=-delta)
                display = f'{next_review} ({countdown})'
            except (ValueError, TypeError):
                display = next_review
        else:
            display = self.tr('process.v2.timeline.info_card.no_date', default='—')
        try:
            self.timeline_card_next_review_var.set(display)
        except tk.TclError:
            pass

    # ── PART 10: Restricted-item lock overlay ──────────────────────────────
    def _show_restricted_overlay(self, process):
        if not hasattr(self, 'restricted_overlay'):
            return
        groups = {gid: name for gid, name in get_access_groups()}
        group_name = groups.get((process or {}).get('access_group_id'))
        if group_name:
            body = self.tr(
                'process.v2.restricted.body',
                default='You need to be a member of the {group} access group to view its content.',
                group=group_name,
            )
        else:
            body = self.tr(
                'process.v2.restricted.body_no_group',
                default='Request access from your administrator to view its content.',
            )
        try:
            self.restricted_overlay_body_var.set(body)
            self.restricted_overlay_title_var.set(self.tr('process.v2.restricted.title', default='Access Required'))
            if self._widget_is_alive(getattr(self, 'form_scroll', None)):
                self.form_scroll.grid_remove()
            self.restricted_overlay.grid(row=0, column=0, sticky='nsew', padx=PADX, pady=PADY)
        except tk.TclError:
            pass

    def _hide_restricted_overlay(self):
        if not hasattr(self, 'restricted_overlay'):
            return
        try:
            self.restricted_overlay.grid_remove()
            if self._widget_is_alive(getattr(self, 'form_scroll', None)):
                self.form_scroll.grid()
        except tk.TclError:
            pass


    def _current_user_name(self):
        actor_id = self.current_user_actor_id
        if actor_id is None:
            return ''
        return next((nm for eid, nm, *_ in get_all_employees() if eid == actor_id), '')

    def _default_draft_process_fields(self):
        return {
            'name': 'Untitled process',
            'description': '',
            'status': 'Draft',
            'version': 'v1.0',
            'owner': self._current_user_name(),
            'validator': '',
            'effective_date': '',
            'review_frequency_months': '',
            'next_review_date': '',
            'institution': '',
            'department': '',
            'classification': 'Internal',
            'access_group': '',
        }

    def _draft_has_changes(self):
        defaults = self._default_draft_process_fields()
        name = self.e_name.get().strip() if hasattr(self, 'e_name') else defaults['name']
        desc = self.t_desc.get('1.0', 'end').strip() if hasattr(self, 't_desc') else ''
        if name and name != defaults['name']:
            return True
        if desc:
            return True
        return bool(self.draft_tasks)

    def _sync_draft_tasks_from_loaded(self):
        if not self.is_draft_session:
            return
        employees = {nm: eid for eid, nm, *_ in get_all_employees()}
        groups = {name: gid for gid, name in get_access_groups()}
        rows = []
        for order_idx, itm in enumerate(self._loaded_tasks, start=1):
            emp, cat, sub, clsf, grp, lbl = self._task_from_string(itm)
            rows.append({
                'employee_id': employees.get(emp),
                'employee_name': emp,
                'category': cat,
                'subtype': sub,
                'label': lbl,
                'classification': clsf or 'Internal',
                'access_group': grp or '',
                'access_group_id': groups.get(grp or ''),
                'order': order_idx,
            })
        self.draft_tasks = rows

    def start_draft_session(self):
        self.is_draft_session = True
        self._set_selected_process_id(None)
        self.draft_process_fields = self._default_draft_process_fields()
        self.draft_tasks = []
        self._untitled_autocleared = {}

        self.e_name.delete(0, tk.END)
        self.e_name.insert(0, self.draft_process_fields['name'])
        self.t_desc.configure(state='normal')
        self.t_desc.delete('1.0', 'end')
        self.process_status.set(self.draft_process_fields['status'])
        self.process_version.set(self.draft_process_fields['version'])
        self.t_desc.insert('1.0', self.draft_process_fields['description'])
        self.owner_var.set(self.draft_process_fields['owner'])
        self.validator_var.set(self.draft_process_fields['validator'])
        self.effective_date_var.set(self.draft_process_fields['effective_date'])
        self.review_freq_var.set(str(self.draft_process_fields['review_frequency_months']))
        self.next_review_var.set(self.draft_process_fields['next_review_date'])
        self.process_institution_var.set(self.draft_process_fields['institution'])
        self.process_department_var.set(self.draft_process_fields['department'])
        self.process_classification.set(self.draft_process_fields['classification'])
        self.process_access_group_var.set(self.draft_process_fields['access_group'])
        self._loaded_tasks = []
        self.update_task_list()
        self._process_select_user_intent = False
        if hasattr(self, 'lst'):
            self._suppress_process_select_event = True
            try:
                self.lst.selection_set(())
                self.lst.focus('')
            finally:
                self._suppress_process_select_event = False
        self.refresh_permissions_ui(self._current_process_payload())

    def show_new_process_options(self):
        last_choice = (self.settings.get('process_new_default') or '').strip()
        quick_label = 'Quick New (classic)'
        wizard_label = 'New via Wizard (recommended)'
        if last_choice == 'quick':
            quick_label = 'Quick New (classic) • last used'
        elif last_choice == 'wizard':
            wizard_label = 'New via Wizard (recommended) • last used'

        # Tear down any previous instance — without this, navigating away
        # while the popup is open leaves an orphan menu floating across pages.
        prev = getattr(self, '_new_process_menu', None)
        if prev is not None:
            try:
                prev.unpost()
                prev.destroy()
            except tk.TclError:
                pass
        menu = tk.Menu(self, tearoff=0)
        self._new_process_menu = menu
        menu.add_command(label=quick_label, command=lambda: self._run_new_process_choice('quick'))
        menu.add_command(label=wizard_label, command=lambda: self._run_new_process_choice('wizard'))
        # Auto-cleanup on dismiss so the widget doesn't leak.
        menu.bind('<Unmap>', lambda _e, m=menu: self.after_idle(lambda: self._destroy_new_process_menu(m)))
        try:
            x = self.btn_new.winfo_rootx()
            y = self.btn_new.winfo_rooty() + self.btn_new.winfo_height()
            menu.tk_popup(x, y)
        finally:
            menu.grab_release()

    def _destroy_new_process_menu(self, menu):
        try:
            menu.unpost()
            menu.destroy()
        except tk.TclError:
            pass
        if getattr(self, '_new_process_menu', None) is menu:
            self._new_process_menu = None

    def _run_new_process_choice(self, choice):
        self._set_setting('process_new_default', choice)
        if choice == 'wizard':
            self.open_process_wizard_new()
            return
        self.new()

    def open_process_wizard_new(self):
        self.show_model('Process Wizard')
        self.reset_process_wizard_draft()
        self._process_wizard_current_step = 1
        self._refresh_process_wizard_ui()
        if hasattr(self, 'pw_name_entry'):
            self.pw_name_entry.focus_set()

    def reset_process_wizard_draft(self):
        self.process_wizard_draft = self._process_wizard_blank_draft()
        self.process_wizard_error_var.set('')

    def _next_untitled_process_name(self):
        base = 'Untitled process'
        existing = {
            (proc.get('name') or '').strip()
            for proc in get_process_catalog()
            if (proc.get('name') or '').strip().startswith(base)
        }
        if base not in existing:
            return base
        suffix = 2
        while f'{base} {suffix}' in existing:
            suffix += 1
        return f'{base} {suffix}'

    def new(self):
        if self.is_draft_session and self._draft_has_changes():
            if not messagebox.askyesno(
                self.tr('model.process.dialog.discard_draft_title', default='Discard draft'),
                self.tr('model.process.dialog.discard_unsaved', default='Discard current unsaved draft?'),
            ):
                return
        self.start_draft_session()
        for canvas_name in ('bpmn_canvas', 'inst_canvas', 'int_canvas', 'sys_canvas', 'heat_canvas'):
            canvas = getattr(self, canvas_name, None)
            if widget_exists(canvas):
                canvas.delete('all')

    def save(self):
        process = self._current_process_payload()
        if not self.is_draft_session:
            process = get_process_by_id(process.get('id'))
            if not process:
                return self._process_change_warning('refresh')
        actor_id, role = get_current_user(self)
        can_view, view_reason = can_view_process(process, actor_id, role)
        if not self.require_permission(can_view, f'Restricted. Request access from Admin. {view_reason}'):
            return
        if not self.require_permission(can_save_process(process, actor_id, role), 'Editing requires Draft status and Admin/Editor role.'):
            return
        name = self.e_name.get().strip() or 'Untitled process'
        if not self.e_name.get().strip():
            self.e_name.delete(0, tk.END)
            self.e_name.insert(0, name)
        desc = self.t_desc.get('1.0', 'end').strip()
        owner_id = self._actor_id_from_name(self.owner_var.get().strip(), field='owner')
        validator_id = self._actor_id_from_name(self.validator_var.get().strip(), field='validator')
        freq_raw = self.review_freq_var.get().strip()
        freq = int(freq_raw) if freq_raw.isdigit() else None
        access_group_id = {group_name: gid for gid, group_name in get_access_groups()}.get(self.process_access_group_var.get().strip())

        if self.is_draft_session:
            pid = insert_process(
                name,
                desc,
                actor_id=self.current_user_actor_id,
                status='Draft',
                version=self.process_version.get() or 'v1.0',
                classification=self.process_classification.get() or 'Internal',
                owner_actor_id=owner_id,
                validator_actor_id=validator_id,
                effective_date=self.effective_date_var.get().strip() or None,
                review_frequency_months=freq,
                next_review_date=self.next_review_var.get().strip() or None,
                institution=self.process_institution_var.get().strip() or None,
                department=self.process_department_var.get().strip() or None,
                access_group_id=access_group_id,
            )
            self._sync_draft_tasks_from_loaded()
            groups = {group_name: gid for gid, group_name in get_access_groups()}
            for task in self.draft_tasks:
                if task.get('employee_id') is None:
                    continue
                insert_task(
                    pid,
                    task.get('employee_id'),
                    task.get('category'),
                    task.get('subtype'),
                    task.get('label'),
                    actor_id=self.current_user_actor_id,
                    classification=task.get('classification') or 'Internal',
                    access_group_id=groups.get(task.get('access_group', '')),
                )
            self.is_draft_session = False
            self.draft_process_fields = {}
            self.draft_tasks = []
            self._invalidate_after_process_change(pid)
            self.refresh_list(caller='save_process')
            if self.lst.exists(str(pid)):
                self.lst.selection_set(str(pid))
                self.lst.see(str(pid))
                self.load_process_details(pid)
            return

        meta = dict(
            effective_date=self.effective_date_var.get().strip() or None,
            review_frequency_months=freq,
            next_review_date=self.next_review_var.get().strip() or None,
            owner_actor_id=owner_id,
            validator_actor_id=validator_id,
            classification=self.process_classification.get() or 'Internal',
            institution=self.process_institution_var.get().strip() or None,
            department=self.process_department_var.get().strip() or None,
            access_group_id=access_group_id,
        )
        pid = self._ensure_process_for_action()
        if pid is None:
            return
        if pid != process.get('id'):
            return self._process_change_warning('refresh')
        try:
            update_process(pid, name, desc, actor_id=self.current_user_actor_id, **meta)
        except (PermissionError, ValueError):
            return self._process_change_warning('refresh')
        can_edit_task_rows, _task_reason = can_edit_tasks(process, actor_id, role)
        if can_view and can_edit_task_rows:
            groups = {group_name: gid for gid, group_name in get_access_groups()}
            task_rows = []
            for itm in self._loaded_tasks:
                emp, cat, sub, clsf, grp, lbl = self._task_from_string(itm)
                aid = next(r[0] for r in get_all_employees() if r[1] == emp)
                task_rows.append({
                    'actor_id': aid,
                    'category': cat,
                    'subtype': sub,
                    'label': lbl,
                    'classification': clsf,
                    'access_group_id': groups.get(grp),
                })
            rewrite_process_tasks(pid, task_rows, actor_id=self.current_user_actor_id)
        self._invalidate_after_process_change(pid)
        self.refresh_all()
        if self.lst.exists(str(pid)):
            self.lst.selection_set(str(pid))
            self.lst.see(str(pid))
            self.load_process(None)

    def _can_read_current_process(self):
        process = self._current_process_payload()
        actor_id, role = get_current_user(self)
        return can_view_process(process, actor_id, role)


    def _can_edit_current_process(self):
        process = self._current_process_payload()
        actor_id, role = get_current_user(self)
        return can_edit_process(process, actor_id, role)


    def require_permission(self, condition, message):
        if not condition:
            messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), message)
            return False
        return True


    def _ensure_process_for_action(self):
        if self.is_draft_session:
            return None
        pid = self._ensure_selected_process_id(auto_select=True)
        if pid is not None:
            return pid
        if hasattr(self, 'lst') and self.lst.get_children():
            pid = self._auto_select_first_process()
            if pid is not None:
                self.load_process_details(pid)
                return pid
        messagebox.showwarning(
            self.tr('model.process.dialog.process_title', default='Process'),
            self.tr('model.process.dialog.no_process_available', default='No process available. Click New to create one.'),
        )
        return None


    def _task_edit_permission(self):
        if self.is_draft_session:
            return True, 'Enabled in unsaved draft session.'

        process_id = self._ensure_process_for_action()
        if process_id is None:
            return False, 'Blocked. No process available. Click New to create one.'

        process = get_process(process_id)
        if not process:
            return False, 'Blocked. Selected process no longer exists.'

        actor_id, role = get_current_user(self)
        role_used = normalize_role(role)
        status_used = normalize_status((process or {}).get('status'))
        allowed, reason = can_edit_tasks(process, actor_id, role_used)

        if role_used == ROLES['EDITOR'] and status_used == 'Draft':
            LOGGER.debug('can_edit_tasks role=%s status=%s allowed=%s', role_used, status_used, allowed)
            if not allowed:
                LOGGER.debug('can_edit_tasks mismatch role=%s status=%s normalized_role=%s normalized_status=%s reason=%s', role_used, status_used, normalize_role(role_used), normalize_status(status_used), reason)

        return allowed, reason


    def _require_task_edit_permission(self):
        allowed, blocked_message = self._task_edit_permission()
        return self.require_permission(allowed, blocked_message)


    def _task_editor_actor_options(self):
        return [(eid, name) for eid, name, *_ in get_all_employees()]


    def _task_editor_defaults(self, classification=None, access_group=''):
        return {
            'category': 'Task',
            'subtype': 'User Task',
            'classification': classification or 'Internal',
            'access_group': access_group or '',
        }


    def add_element(self):
        if not self._require_task_edit_permission():
            return

        def _on_save(task):
            entry = self._task_to_string(
                task.get('actor_name', ''),
                task.get('category') or 'Task',
                task.get('subtype') or 'User Task',
                task.get('label') or '',
                task.get('classification') or 'Internal',
                task.get('access_group') or '',
            )
            self._loaded_tasks.append(entry)
            self._render_task_sequence(filter_text=self._get_task_filter())
            self._ensure_task_visible_after_change(entry)
            self._sync_draft_tasks_from_loaded()

        open_task_editor(
            self,
            mode='add',
            actor_options=self._task_editor_actor_options(),
            classification_options=CLASSIFICATIONS,
            access_group_options=[''] + [name for _, name in get_access_groups()],
            category_options=self.subtypes,
            defaults=self._task_editor_defaults(
                self.process_classification.get() if hasattr(self, 'process_classification') else 'Internal',
                self.process_access_group_var.get() if hasattr(self, 'process_access_group_var') else '',
            ),
            on_save=_on_save,
            tr=self.tr,
        )


    def _task_to_string(self, actor, category, subtype, label, classification='Internal', access_group=''):
        return f"{actor}|{category}|{subtype}|{classification}|{access_group}:{label}"


    def _task_from_string(self, item):
        front, lbl = item.split(':', 1)
        parts = front.split('|')
        if len(parts) == 3:
            emp, cat, sub = parts
            clsf, grp = 'Internal', ''
        else:
            emp, cat, sub, clsf, grp = (parts + ['Internal', ''])[:5]
        return emp, cat, sub, clsf or 'Internal', grp or '', lbl


    def _parse_loaded_tasks(self):
        steps = []
        for itm in self._loaded_tasks:
            emp, cat, sub, clsf, grp, lbl = self._task_from_string(itm)
            steps.append({'actor': emp, 'category': cat, 'subtype': sub, 'classification': clsf, 'access_group': grp, 'label': lbl})
        return steps


    def _ensure_task_visible_after_change(self, task_item):
        current_filter = self._get_task_filter()
        if not current_filter:
            return
        if current_filter in (task_item or '').lower():
            return
        self.task_search.set('')
        self._render_task_sequence(filter_text='')
        messagebox.showinfo(
            self.tr('model.process.dialog.task_filter_cleared_title', default='Task filter cleared'),
            self.tr('model.process.dialog.task_filter_cleared_msg', default='Task added/updated, but it did not match the current filter. Filter was cleared to show all tasks.'),
        )

    def _build_form_tab(self, frm):
        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        split = ttk.Panedwindow(frm, orient=tk.HORIZONTAL)
        split.grid(row=0, column=0, sticky='nsew')

        left_panel = ttk.Frame(split, style='Card.TFrame', width=340)
        left_panel.grid_rowconfigure(4, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)
        split.add(left_panel, weight=0)

        top_left = ttk.Frame(left_panel)
        top_left.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 2))
        top_left.grid_columnconfigure(0, weight=1)
        ttk.Label(top_left, text=self.tr('model.process.designer_title', default='Process Designer'), style='Title.TLabel').grid(row=0, column=0, sticky='w')
        self.btn_new = ttk.Button(top_left, text=self.tr('model.process.button.new', default='🆕 New'), command=self.show_new_process_options, style='Action.TButton')
        self.btn_new.grid(row=0, column=1, sticky='e')

        ttk.Label(left_panel, text=self.tr('model.process.designer_subtitle', default='Create and edit process definitions and task sequence.'), style='Muted.TLabel').grid(
            row=1, column=0, sticky='w', padx=PADX, pady=(0, PADY)
        )

        search_wrap = ttk.Frame(left_panel)
        search_wrap.grid(row=2, column=0, sticky='ew', padx=PADX, pady=(2, 0))
        search_wrap.grid_columnconfigure(1, weight=1)
        ttk.Label(search_wrap, text=self.tr('model.process.search_label', default='Search:')).grid(row=0, column=0, sticky='w', padx=(0, 8))
        self.process_search = tk.StringVar()
        e_s = ttk.Entry(search_wrap, textvariable=self.process_search)
        e_s.grid(row=0, column=1, sticky='ew')
        self.process_search.trace_add('write', lambda *a: self.debounce('process_search', 300, self.update_process_list))

        # PART 5c: Replace two checkboxes with a single status filter combobox.
        filters = ttk.Frame(left_panel)
        filters.grid(row=3, column=0, sticky='ew', padx=PADX, pady=(6, 0))
        filters.grid_columnconfigure(1, weight=1)
        ttk.Label(
            filters,
            text=self.tr('process.v2.filter.show_label', default='Show:'),
        ).grid(row=0, column=0, sticky='w', padx=(0, 6))
        self.status_filter_var = tk.StringVar(value='all')
        # Backwards-compatibility shims: legacy refresh code still reads these.
        self.show_draft_var = tk.BooleanVar(value=True)
        self.show_review_var = tk.BooleanVar(value=True)
        status_filter_labels = [
            self.tr('process.v2.filter.option.all', default='All'),
            self.tr('process.v2.filter.option.draft', default='Draft only'),
            self.tr('process.v2.filter.option.under_review', default='Under Review only'),
            self.tr('process.v2.filter.option.published', default='Published only'),
            self.tr('process.v2.filter.option.superseded', default='Superseded only'),
            self.tr('process.v2.filter.option.retired', default='Retired only'),
        ]
        self._status_filter_label_to_value = dict(zip(status_filter_labels, STATUS_FILTER_VALUES))
        self._status_filter_value_to_label = dict(zip(STATUS_FILTER_VALUES, status_filter_labels))
        self.status_filter_label_var = tk.StringVar(value=status_filter_labels[0])
        status_combo = ttk.Combobox(
            filters,
            state='readonly',
            values=status_filter_labels,
            textvariable=self.status_filter_label_var,
        )
        status_combo.grid(row=0, column=1, sticky='ew')
        status_combo.bind('<<ComboboxSelected>>', lambda _e: self._on_status_filter_changed())

        f_list = ttk.Frame(left_panel, style='Card.TFrame')
        f_list.grid(row=4, column=0, sticky='nsew', padx=PADX, pady=(8, PADY))
        f_list.grid_rowconfigure(0, weight=1)
        f_list.grid_columnconfigure(0, weight=1)

        self.lst = ttk.Treeview(f_list, columns=('id', 'name'), show='headings', selectmode='browse')
        self.lst.heading('id', text=self.tr('model.process.heading.id', default='ID'))
        self.lst.heading('name', text=self.tr('model.process.heading.process_name', default='Process Name'))
        self.lst.column('id', width=80, anchor='center', stretch=False)
        self.lst.column('name', width=320, anchor='w', stretch=True)
        self.lst.grid(row=0, column=0, sticky='nsew')

        sb = ttk.Scrollbar(f_list, orient='vertical', command=self.lst.yview)
        sb.grid(row=0, column=1, sticky='ns')
        self.lst.configure(yscrollcommand=sb.set)
        self.lst.bind('<<TreeviewSelect>>', self.on_process_selected)
        self.lst.bind('<ButtonRelease-1>', lambda _e: setattr(self, '_process_select_user_intent', True), add='+')
        self._apply_table_stripes(self.lst)
        bind_mousewheel(self.lst, self.lst)
        self.all_procs = []
        # PART 5b: removed the technical "Selected process ID: X" text.
        # selected_process_id_var still exists for legacy callers but is not displayed.
        self.selected_process_id_var = tk.StringVar(value='')

        # PART 5d: empty state shown when no processes match the search/filter.
        self.process_list_empty_var = tk.StringVar(value='')
        self.process_list_empty_lbl = ttk.Label(
            left_panel,
            textvariable=self.process_list_empty_var,
            style='Muted.TLabel',
            wraplength=300,
            justify='left',
        )
        self.process_list_empty_lbl.grid(row=5, column=0, sticky='ew', padx=PADX, pady=(2, PADY))

        self.btn_impact = ttk.Button(left_panel, command=lambda: open_impact_reviews(self))
        self.btn_impact.grid(row=6, column=0, sticky='ew', padx=PADX, pady=(0, PADY))
        self._refresh_impact_button()

        right_panel = ttk.Frame(split, style='TFrame')
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_rowconfigure(1, weight=0)
        right_panel.grid_columnconfigure(0, weight=1)
        split.add(right_panel, weight=1)

        self.form_scroll = ScrollableFrame(right_panel)
        self.form_scroll.grid(row=0, column=0, sticky='nsew')
        content = self.form_scroll.content
        content.grid_columnconfigure(0, weight=1)

        # PART 10: Restricted-item lock overlay. Hidden by default; shown
        # in place of the form when the user can't view a Restricted process.
        self.restricted_overlay = ttk.Frame(right_panel, style='Card.TFrame', padding=24)
        self.restricted_overlay_title_var = tk.StringVar(value=self.tr('process.v2.restricted.title', default='Access Required'))
        self.restricted_overlay_body_var = tk.StringVar(value='')
        tk.Label(
            self.restricted_overlay,
            text='🔒',
            font=('Segoe UI', 48),
            fg='#9ca3af',
        ).pack(pady=(20, 8))
        ttk.Label(
            self.restricted_overlay,
            textvariable=self.restricted_overlay_title_var,
            font=('Segoe UI', 16, 'bold'),
            anchor='center',
        ).pack(pady=(0, 8))
        ttk.Label(
            self.restricted_overlay,
            textvariable=self.restricted_overlay_body_var,
            wraplength=480,
            justify='center',
            anchor='center',
        ).pack(pady=(0, 16))
        self.btn_restricted_overlay_request = ttk.Button(
            self.restricted_overlay,
            text=self.tr('process.v2.restricted.request_button', default='Request Access'),
            style='Action.TButton',
            command=lambda: self._open_request_access_dialog(self._current_process_payload()),
        )
        self.btn_restricted_overlay_request.pack(pady=(0, 12))

        # PART 2: Lifecycle indicator + PART 3: Next-step banner above the form.
        lifecycle_wrap = ttk.Frame(content)
        lifecycle_wrap.grid(row=0, column=0, sticky='ew', padx=PADX, pady=(PADY, 4))
        lifecycle_wrap.grid_columnconfigure(0, weight=1)
        lifecycle_panel = self._build_lifecycle_indicator(lifecycle_wrap)
        lifecycle_panel.grid(row=0, column=0, sticky='ew')

        self.next_step_banner_var = tk.StringVar(value=self._next_step_banner_text({'status': 'Draft'}))
        self.next_step_banner_lbl = tk.Label(
            lifecycle_wrap,
            textvariable=self.next_step_banner_var,
            anchor='w',
            justify='left',
            wraplength=820,
            padx=10,
            pady=8,
            font=('Segoe UI', 9),
            bg='#eff6ff',
            fg='#1e3a8a',
        )
        self.next_step_banner_lbl.grid(row=1, column=0, sticky='ew', pady=(6, 0))

        form = ttk.Frame(content)
        form.grid(row=1, column=0, sticky='nsew', padx=PADX, pady=(PADY, PADY))
        form.columnconfigure(0, weight=1)

        details = ttk.LabelFrame(form, text=self.tr('model.process.section.details', default='Process Details'))
        details.grid(row=0, column=0, sticky='ew', pady=(0, PADY))
        details.columnconfigure(0, weight=0)
        details.columnconfigure(1, weight=1)
        details.columnconfigure(2, weight=0)

        self.process_bookmark_var = tk.StringVar(value=self.tr('model.process.button.bookmark', default='☆ Bookmark'))
        self.btn_process_bookmark = ttk.Button(details, textvariable=self.process_bookmark_var, style='Secondary.TButton', command=self._toggle_process_bookmark)
        self.btn_process_bookmark.grid(row=0, column=0, sticky='w', padx=(10, 8), pady=(10, 2))

        self.badge_label = tk.Label(details, textvariable=self.status_badge_var, padx=8, pady=2, font=('Segoe UI', 9, 'bold'))
        self.badge_label.grid(row=0, column=1, sticky='w', padx=(0, 10), pady=(10, 2))
        ttk.Label(details, textvariable=self.state_guidance_var, style='Muted.TLabel').grid(row=1, column=1, sticky='w', padx=(0, 10), pady=(0, 6))
        self.process_feedback_banner_lbl = ttk.Label(details, textvariable=self.process_feedback_banner_var, style='warning.Inverse.TLabel')
        self.process_feedback_banner_lbl.grid(row=0, column=2, sticky='e', padx=(0, 10), pady=(10, 2))
        self.process_feedback_preview_lbl = ttk.Label(details, textvariable=self.process_feedback_preview_var, style='Muted.TLabel')
        self.process_feedback_preview_lbl.grid(row=1, column=2, sticky='e', padx=(0, 10), pady=(0, 6))
        self.btn_process_view_feedback = ttk.Button(details, text=self.tr('model.process.button.view_feedback', default='View feedback'), style='Secondary.TButton', command=lambda: self._open_feedback_popup('process', self.selected_process_id))
        self.btn_process_view_feedback.grid(row=2, column=2, sticky='ne', padx=(0, 10), pady=(2, 6))

        ttk.Label(details, text=self.tr('model.process.field.name', default='Name:')).grid(row=2, column=0, sticky='e', padx=(10, 8), pady=(2, 6))
        self.e_name = ttk.Entry(details)
        self.e_name.grid(row=2, column=1, sticky='ew', padx=(0, 10), pady=(2, 6))
        self._bind_name_entry_events()

        ttk.Label(details, text=self.tr('model.process.field.desc', default='Desc:')).grid(row=3, column=0, sticky='ne', padx=(10, 8), pady=6)
        self.t_desc = tk.Text(details, height=4, relief='solid', borderwidth=1)
        self.t_desc.grid(row=3, column=1, sticky='ew', padx=(0, 10), pady=6)

        meta = ttk.LabelFrame(form, text=self.tr('model.process.section.governance', default='Governance'))
        meta.grid(row=1, column=0, sticky='ew', pady=(0, PADY))
        meta.columnconfigure(0, weight=0)
        meta.columnconfigure(1, weight=1)

        self.process_field_options = get_process_field_options(db_api)
        self._process_owner_id_by_label = {label: eid for eid, label in self.process_field_options['owners']}
        self._process_validator_id_by_label = {label: eid for eid, label in self.process_field_options['validators']}
        governance_handles = build_process_governance_fields(
            meta,
            self.process_field_options,
            {
                'status': 'Draft',
                'status_values': self.process_statuses,
                'version': 'v1.0',
                'owner': '',
                'validator': '',
                'effective_date': '',
                'review_frequency_months': '',
                'next_review_date': '',
                'institution': '',
                'department': '',
                'classification': 'Internal',
                'access_group': '',
                'publish_ready_var': self.publish_ready_var,
            },
            {
                'include_status': True,
                'include_version': True,
                'on_status_change': lambda _e: self.debounce('permissions_refresh', 120, self.refresh_permissions_ui),
                'on_review_freq_change': lambda _e: self._recompute_next_review(),
                'on_institution_change': lambda _e: self._on_process_institution_change(),
                'create_date_input': self._create_date_input,
                'open_effective_picker': self.open_effective_date_picker,
                'tr': self.tr,
                # PART 1 / PART 4: Sub-grouped layout + per-field help popups.
                'help_handler': self._show_field_help,
                'use_subgroups': True,
            },
        )
        self.process_status = governance_handles['status_var']
        self.cb_status = governance_handles['status_combo']
        self.process_version = governance_handles['version_var']
        self.e_version = governance_handles['version_entry']
        self.owner_var = governance_handles['owner_var']
        self.cb_owner = governance_handles['owner_combo']
        self.owner_validation_lbl = governance_handles['owner_indicator']
        self.owner_id_var = governance_handles['owner_id_var']
        self.validator_var = governance_handles['validator_var']
        self.cb_validator = governance_handles['validator_combo']
        self.validator_validation_lbl = governance_handles['validator_indicator']
        self.validator_id_var = governance_handles['validator_id_var']
        self.effective_date_var = governance_handles['effective_date_var']
        self.e_effective = governance_handles['effective_date']
        self.btn_date_picker = governance_handles['effective_button']
        self.effective_validation_lbl = governance_handles['effective_indicator']
        self.review_freq_var = governance_handles['review_freq_var']
        self.e_review_freq = governance_handles['review_freq']
        self.next_review_var = governance_handles['next_review_var']
        self.e_next_review = governance_handles['next_review_date']
        self.process_institution_var = governance_handles['institution_var']
        self.cb_process_institution = governance_handles['institution_combo']
        self.process_department_var = governance_handles['department_var']
        self.cb_process_department = governance_handles['department_combo']
        self.process_classification = governance_handles['classification_var']
        self.cb_process_classification = governance_handles['classification_combo']
        self.process_access_group_var = governance_handles['access_group_var']
        self.cb_process_access_group = governance_handles['access_group_combo']
        self.publish_ready_lbl = governance_handles['publish_ready_label']
        self._process_apply_department_values = governance_handles['apply_department_values']

        # PART 6c: Tasks → "Process Steps" — clearer for non-technical users.
        tasks_box = ttk.LabelFrame(
            form,
            text=self.tr('process.v2.section.process_steps', default='Process Steps'),
        )
        tasks_box.grid(row=2, column=0, sticky='nsew', pady=(0, PADY))
        tasks_box.grid_rowconfigure(3, weight=1)
        tasks_box.grid_columnconfigure(0, weight=0)
        tasks_box.grid_columnconfigure(1, weight=1)

        ttk.Label(
            tasks_box,
            text=self.tr(
                'process.v2.section.process_steps_subtitle',
                default='Each step is one action in the process. Steps run top to bottom.',
            ),
            style='Muted.TLabel',
            wraplength=720,
            justify='left',
        ).grid(row=0, column=0, columnspan=2, sticky='w', padx=10, pady=(8, 4))

        ttk.Label(tasks_box, text=self.tr('model.process.filter_tasks_label', default='Filter Tasks:')).grid(row=1, column=0, sticky='e', padx=(10, 8), pady=(2, 6))
        self.task_search = tk.StringVar()
        e_ts = ttk.Entry(tasks_box, textvariable=self.task_search)
        e_ts.grid(row=1, column=1, sticky='ew', padx=(0, 10), pady=(2, 6))
        self.task_search.trace_add('write', lambda *a: self.debounce('task_search', 250, self.update_task_list))

        task_btns = ttk.Frame(tasks_box)
        task_btns.grid(row=2, column=0, columnspan=2, sticky='w', padx=10, pady=(0, 6))
        task_buttons = build_shared_action_bar(task_btns, self._form_palette(), [
            {'name': 'add', 'text': self.tr('model.process.button.add_task', default='➕ Add Task'), 'command': self.add_element, 'kind': 'primary'},
            {'name': 'edit', 'text': self.tr('model.process.button.edit_task', default='✏️ Edit Task'), 'command': self.edit_task, 'kind': 'primary'},
            {'name': 'delete', 'text': self.tr('model.process.button.delete_task', default='🗑️ Delete Task'), 'command': self.delete_task, 'kind': 'danger'},
            {'name': 'up', 'text': self.tr('model.process.button.move_up', default='↑ Move Up'), 'command': lambda: self._move_selected_task(-1), 'kind': 'primary'},
            {'name': 'down', 'text': self.tr('model.process.button.move_down', default='↓ Move Down'), 'command': lambda: self._move_selected_task(1), 'kind': 'primary'},
        ], dark_mode=self.dark_mode)
        self.btn_add_task = task_buttons['add']
        self.btn_edit_task = task_buttons['edit']
        self.btn_delete_task = task_buttons['delete']
        self.btn_move_up = task_buttons['up']
        self.btn_move_down = task_buttons['down']

        seq_wrap = ttk.Frame(tasks_box, style='Card.TFrame')
        seq_wrap.grid(row=3, column=0, columnspan=2, sticky='nsew', padx=10, pady=(0, 10))
        seq_wrap.grid_rowconfigure(0, weight=1)
        seq_wrap.grid_columnconfigure(0, weight=1)

        self.seq = ttk.Treeview(
            seq_wrap,
            columns=('employee', 'category', 'subtype', 'classification', 'access_group', 'label'),
            show='headings',
            selectmode='browse'
        )
        # PART 6b: clicking a column header opens a help popup explaining what the field means.
        column_help_keys = {
            'employee': 'task_employee',
            'category': 'task_category',
            'subtype': 'task_subtype',
            'classification': 'task_classification',
        }
        for col, title, width in [
            ('employee', self.tr('model.process.heading.employee', default='Employee'), 160),
            ('category', self.tr('model.process.heading.category', default='Category'), 110),
            ('subtype', self.tr('model.process.heading.subtype', default='Subtype'), 120),
            ('classification', self.tr('model.process.heading.classification', default='Classification'), 110),
            ('access_group', self.tr('model.process.heading.group', default='Group'), 110),
            ('label', self.tr('model.process.heading.task_label', default='Task Label'), 260)
        ]:
            help_key = column_help_keys.get(col)
            if help_key:
                self.seq.heading(col, text=f'{title}  ?', command=lambda k=help_key: self._show_field_help(k))
            else:
                self.seq.heading(col, text=title)
            self.seq.column(col, width=width, anchor='w', stretch=(col == 'label'))
        self.seq.grid(row=0, column=0, sticky='nsew')

        # Drag & Drop
        self.seq.bind('<Button-1>', self.on_task_click)
        self.seq.bind('<B1-Motion>', self.on_task_drag)
        self.seq.bind('<ButtonRelease-1>', self.on_task_drop)

        # Context Menu
        self.menu = tk.Menu(self, tearoff=0)
        self.menu.add_command(label=self.tr('model.process.menu.edit_task', default='Edit Task'), command=self.edit_task)
        self.menu.add_command(label=self.tr('model.process.menu.delete_task', default='Delete Task'), command=self.delete_task)
        self.seq.bind('<Button-3>', lambda e: self.menu.tk_popup(e.x_root, e.y_root))

        seq_sb = ttk.Scrollbar(seq_wrap, orient='vertical', command=self.seq.yview)
        seq_sb.grid(row=0, column=1, sticky='ns')
        self.seq.configure(yscrollcommand=seq_sb.set)

        # PART 6a: empty state shown when no tasks are defined for this process.
        self.tasks_empty_var = tk.StringVar(value='')
        self.tasks_empty_lbl = ttk.Label(
            tasks_box,
            textvariable=self.tasks_empty_var,
            style='Muted.TLabel',
            wraplength=720,
            justify='left',
        )
        self.tasks_empty_lbl.grid(row=4, column=0, columnspan=2, sticky='w', padx=10, pady=(0, 8))

        # PART 7b: compact info card above the timeline (status / owner / dates).
        self.timeline_info_card = ttk.Frame(form, style='Card.TFrame', padding=10)
        self.timeline_info_card.grid(row=3, column=0, sticky='ew', pady=(0, 4))
        for col_idx in range(4):
            self.timeline_info_card.grid_columnconfigure(col_idx, weight=1)

        def _info_cell(col, label_key, default_label, var_attr):
            ttk.Label(
                self.timeline_info_card,
                text=self.tr(label_key, default=default_label),
                style='Muted.TLabel',
                font=('Segoe UI', 8, 'bold'),
            ).grid(row=0, column=col, sticky='w', padx=(0, 6))
            var = tk.StringVar(value='—')
            setattr(self, var_attr, var)
            ttk.Label(
                self.timeline_info_card,
                textvariable=var,
                font=('Segoe UI', 10, 'bold'),
                wraplength=200,
                justify='left',
            ).grid(row=1, column=col, sticky='w', padx=(0, 6), pady=(2, 0))

        _info_cell(0, 'process.v2.timeline.info_card.status', 'Status', 'timeline_card_status_var')
        _info_cell(1, 'process.v2.timeline.info_card.owner', 'Owner', 'timeline_card_owner_var')
        _info_cell(2, 'process.v2.timeline.info_card.last_updated', 'Last updated', 'timeline_card_updated_var')
        _info_cell(3, 'process.v2.timeline.info_card.next_review', 'Next review', 'timeline_card_next_review_var')

        process_timeline = self._build_timeline_panel(form)
        process_timeline.grid(row=4, column=0, sticky='nsew', pady=(0, PADY))

        # PART 8: Explain section — plain English, no "Editable: No —" jargon.
        explain_box = ttk.LabelFrame(form, text=self.tr('model.process.section.explain', default='Explain'))
        explain_box.grid(row=5, column=0, sticky='ew', pady=(0, 4))
        explain_box.grid_columnconfigure(0, weight=1)
        self.debug_user_var = tk.StringVar(value=self.tr('model.process.debug.current_user_default', default='Current user: —'))
        self.debug_process_var = tk.StringVar(value=self.tr('model.process.debug.selected_process_default', default='Selected process: —'))
        self.explain_edit_var = tk.StringVar(value='')
        self.explain_publish_var = tk.StringVar(value='')
        self.restricted_banner_var = tk.StringVar(value='')
        ttk.Label(explain_box, textvariable=self.debug_user_var, style='Muted.TLabel').grid(row=0, column=0, sticky='w', padx=8, pady=(6, 2))
        ttk.Label(explain_box, textvariable=self.debug_process_var, style='Muted.TLabel').grid(row=1, column=0, sticky='w', padx=8, pady=2)
        self.explain_heading_lbl = ttk.Label(
            explain_box,
            text=self.tr('process.v2.explain.heading', default='Why these buttons are disabled:'),
            style='Muted.TLabel',
        )
        self.explain_heading_lbl.grid(row=2, column=0, sticky='w', padx=8, pady=(6, 2))
        ttk.Label(
            explain_box,
            textvariable=self.explain_edit_var,
            style='Muted.TLabel',
            wraplength=820,
            justify='left',
        ).grid(row=3, column=0, sticky='w', padx=24, pady=2)
        ttk.Label(
            explain_box,
            textvariable=self.explain_publish_var,
            style='Muted.TLabel',
            wraplength=820,
            justify='left',
        ).grid(row=4, column=0, sticky='w', padx=24, pady=(2, 6))
        ttk.Label(explain_box, textvariable=self.restricted_banner_var, style='Muted.TLabel').grid(row=5, column=0, sticky='w', padx=8, pady=(0, 6))
        self.action_help_var = tk.StringVar(value=self.tr('model.process.action_help_hint', default="Action help: hover any button to see why it's enabled/disabled."))
        ttk.Label(form, textvariable=self.action_help_var, style='Muted.TLabel').grid(row=6, column=0, sticky='w', pady=(0, PADY))

        # PART 9: Action button row split into role-based groups: Editor / Reviewer / Admin.
        self.action_bar_wrap = ttk.Frame(right_panel)
        self.action_bar_wrap._theme_panel = False
        self.action_bar_wrap.grid(row=1, column=0, sticky='ew', padx=PADX, pady=(0, PADY))
        for col_idx in range(7):
            self.action_bar_wrap.grid_columnconfigure(col_idx, weight=0)
        self.action_bar_wrap.grid_columnconfigure(6, weight=1)

        editor_group = ttk.Frame(self.action_bar_wrap)
        editor_group.grid(row=0, column=0, sticky='w')
        ttk.Label(
            editor_group,
            text=self.tr('process.v2.actions.editor_label', default='Editor actions'),
            style='Muted.TLabel',
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 2))
        editor_buttons = build_shared_action_bar(editor_group, self._form_palette(), [
            {'name': 'save', 'text': self.tr('model.process.button.save', default='💾 Save'), 'command': self.save, 'kind': 'primary'},
            {'name': 'submit', 'text': self.tr('model.process.button.submit_review', default='Submit for Review'), 'command': self.submit_for_review, 'kind': 'primary'},
            {'name': 'discard', 'text': self.tr('model.process.button.discard_draft', default='Discard Draft'), 'command': self.discard_draft, 'kind': 'secondary'},
        ], dark_mode=self.dark_mode)

        ttk.Separator(self.action_bar_wrap, orient='vertical').grid(row=0, column=1, sticky='ns', padx=12, pady=14)

        reviewer_group = ttk.Frame(self.action_bar_wrap)
        reviewer_group.grid(row=0, column=2, sticky='w')
        ttk.Label(
            reviewer_group,
            text=self.tr('process.v2.actions.reviewer_label', default='Reviewer actions'),
            style='Muted.TLabel',
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 2))
        reviewer_buttons = build_shared_action_bar(reviewer_group, self._form_palette(), [
            {'name': 'publish', 'text': self.tr('model.process.button.approve_publish', default='Approve Publish'), 'command': self.approve_publish, 'kind': 'primary'},
            {'name': 'reviewed', 'text': self.tr('model.process.button.mark_reviewed', default='Mark Reviewed'), 'command': self.mark_reviewed, 'kind': 'secondary'},
        ], dark_mode=self.dark_mode)

        ttk.Separator(self.action_bar_wrap, orient='vertical').grid(row=0, column=3, sticky='ns', padx=12, pady=14)

        admin_group = ttk.Frame(self.action_bar_wrap)
        admin_group.grid(row=0, column=4, sticky='w')
        ttk.Label(
            admin_group,
            text=self.tr('process.v2.actions.admin_label', default='Admin actions'),
            style='Muted.TLabel',
            font=('Segoe UI', 8, 'bold'),
        ).pack(anchor='w', pady=(0, 2))
        admin_buttons = build_shared_action_bar(admin_group, self._form_palette(), [
            {'name': 'version', 'text': self.tr('model.process.button.create_version', default='Create New Version'), 'command': lambda: self.create_new_version('minor'), 'kind': 'primary'},
            {'name': 'retire', 'text': self.tr('model.process.button.retire', default='Retire'), 'command': self.retire_process, 'kind': 'primary'},
            {'name': 'delete', 'text': self.tr('model.process.button.delete', default='🗑️ Delete'), 'command': self.delete_process, 'kind': 'danger'},
        ], dark_mode=self.dark_mode)

        self.btn_save = editor_buttons['save']
        self.btn_submit_review = editor_buttons['submit']
        self.btn_discard_draft = editor_buttons['discard']
        self.btn_publish = reviewer_buttons['publish']
        self.btn_mark_reviewed = reviewer_buttons['reviewed']
        self.btn_clone_minor = admin_buttons['version']
        self.btn_retire = admin_buttons['retire']
        self.btn_delete = admin_buttons['delete']
        # Keep a reference to the editor button row for legacy theme refresh code.
        self.action_bar = editor_buttons['_action_bar']

        self.btn_discard_draft.pack_forget()
        self.btn_clone_major = self.btn_clone_minor
        self.btn_request_access = ttk.Button(right_panel, text=self.tr('model.process.button.request_access', default='Request Access'), command=lambda: self._open_request_access_dialog(self._current_process_payload()))
        self.btn_request_access.grid(row=2, column=0, sticky='e', padx=PADX, pady=(0, PADY))

        self._register_guarded_button(self.btn_save, self.save, 'Action.TButton', 'DisabledAction.TButton', kind='primary')
        self._register_guarded_button(self.btn_add_task, self.add_element, 'Action.TButton', 'DisabledAction.TButton', kind='primary')
        self._register_guarded_button(self.btn_edit_task, self.edit_task, kind='primary')
        self._register_guarded_button(self.btn_delete_task, self.delete_task, kind='danger')
        self._register_guarded_button(self.btn_move_up, lambda: self._move_selected_task(-1), kind='primary')
        self._register_guarded_button(self.btn_move_down, lambda: self._move_selected_task(1), kind='primary')
        self._register_guarded_button(self.btn_submit_review, self.submit_for_review, 'Action.TButton', 'DisabledAction.TButton', kind='primary')
        self._register_guarded_button(self.btn_publish, self.approve_publish, 'Action.TButton', 'DisabledAction.TButton', kind='primary')
        self._register_guarded_button(self.btn_clone_minor, lambda: self.create_new_version('minor'), 'Action.TButton', 'DisabledAction.TButton', kind='primary')
        self._register_guarded_button(self.btn_retire, self.retire_process, 'Action.TButton', 'DisabledAction.TButton', kind='primary')
        self._register_guarded_button(self.btn_mark_reviewed, self.mark_reviewed, 'Secondary.TButton', 'DisabledAction.TButton', kind='secondary')
        self._register_guarded_button(self.btn_delete, self.delete_process, 'Danger.TButton', 'DisabledDanger.TButton', kind='danger')
        self._register_guarded_button(self.btn_discard_draft, self.discard_draft, 'Secondary.TButton', 'DisabledAction.TButton', kind='secondary')
        self._register_guarded_button(self.btn_date_picker, self.open_effective_date_picker, 'Secondary.TButton', 'DisabledAction.TButton')
        self._register_guarded_button(self.btn_request_access, lambda: self._open_request_access_dialog(self._current_process_payload()), 'Secondary.TButton', 'Secondary.TButton')

        self._attach_process_traces()

        self.after_idle(
            lambda: self._widget_is_alive(split) and split.sashpos(0, 340)
        )

        self._action_tooltips = {
            self.btn_save: Tooltip(self.btn_save, self.tr('model.process.tooltip.save', default='Save draft changes')),
            self.btn_delete: Tooltip(self.btn_delete, self.tr('model.process.tooltip.delete', default='Delete an unreferenced draft (owning editor or administrator)')),
            self.btn_discard_draft: Tooltip(self.btn_discard_draft, self.tr('model.process.tooltip.discard', default='Discard empty untitled draft')),
            self.btn_add_task: Tooltip(self.btn_add_task, self.tr('model.process.tooltip.add_task', default='Add task')),
            self.btn_edit_task: Tooltip(self.btn_edit_task, self.tr('model.process.tooltip.edit_task', default='Edit selected task')),
            self.btn_delete_task: Tooltip(self.btn_delete_task, self.tr('model.process.tooltip.delete_task', default='Delete selected task')),
            self.btn_move_up: Tooltip(self.btn_move_up, self.tr('model.process.tooltip.move_up', default='Move selected task up')),
            self.btn_move_down: Tooltip(self.btn_move_down, self.tr('model.process.tooltip.move_down', default='Move selected task down')),
            self.btn_submit_review: Tooltip(self.btn_submit_review, self.tr('model.process.tooltip.submit_review', default='Submit draft for review')),
            self.btn_publish: Tooltip(self.btn_publish, self.tr('model.process.tooltip.approve_publish', default='Approve and publish')),
            self.btn_clone_minor: Tooltip(self.btn_clone_minor, self.tr('model.process.tooltip.create_version', default='Create next minor version from published process')),
            self.btn_retire: Tooltip(self.btn_retire, self.tr('model.process.tooltip.retire', default='Retire process')),
            self.btn_mark_reviewed: Tooltip(self.btn_mark_reviewed, self.tr('model.process.tooltip.mark_reviewed', default='Mark review completion for published process')),
            self.btn_date_picker: Tooltip(self.btn_date_picker, self.tr('model.process.tooltip.date_picker', default='Pick date from calendar')),
            self.btn_request_access: Tooltip(self.btn_request_access, self.tr('model.process.tooltip.request_access', default='Contact Admin to request access.')),
            self.btn_process_bookmark: Tooltip(self.btn_process_bookmark, self.tr('model.process.tooltip.bookmark', default='Save this item to My Work.')),
        }
        self.refresh_permissions_ui()
        self.apply_theme_to_process_form_widgets()

    def _set_selected_process_id(self, pid):
        if self.selected_process_id is not None and pid != self.selected_process_id:
            self.previous_process_id = self.selected_process_id
        self.selected_process_id = pid
        self.current_id = pid
        self._set_setting('last_selected_process_id', pid)
        if hasattr(self, 'selected_process_id_var'):
            shown = 'None' if pid is None else str(pid)
            self.selected_process_id_var.set(self.tr('model.process.selected_id_template', default='Selected process ID: {value}', value=shown))

    def _selected_pid_from_tree(self):
        tree = getattr(self, 'lst', None)
        if not self._widget_is_alive(tree):
            return None
        try:
            sel = tree.selection()
        except tk.TclError:
            return None
        if not sel:
            return None
        try:
            return int(sel[0])
        except (TypeError, ValueError):
            return None

    def _auto_select_first_process(self):
        if not hasattr(self, 'lst'):
            return None
        rows = self.lst.get_children()
        if not rows:
            self._set_selected_process_id(None)
            return None
        preferred = self.settings.get('last_selected_process_id')
        target = str(preferred) if preferred is not None and self.lst.exists(str(preferred)) else rows[0]
        self.lst.selection_set(target)
        self.lst.focus(target)
        self.lst.see(target)
        try:
            pid = int(target)
        except (TypeError, ValueError):
            return None
        self._set_selected_process_id(pid)
        return pid

    def _ensure_selected_process_id(self, auto_select=False):
        pid = self._selected_pid_from_tree()
        if pid is not None:
            self._set_selected_process_id(pid)
            return pid
        if self.selected_process_id is not None and hasattr(self, 'lst') and self.lst.exists(str(self.selected_process_id)):
            self.lst.selection_set(str(self.selected_process_id))
            self.lst.focus(str(self.selected_process_id))
            self.lst.see(str(self.selected_process_id))
            return self.selected_process_id
        if auto_select:
            return self._auto_select_first_process()
        return self.selected_process_id

    def on_process_selected(self, _event=None):
        if self._suppress_process_select_event:
            return
        sel_pid = self._selected_pid_from_tree()
        if self.is_draft_session and sel_pid is None:
            self._process_select_user_intent = False
            return
        if self.is_draft_session and sel_pid is not None:
            user_intent = self._process_select_user_intent
            self._process_select_user_intent = False
            if not user_intent:
                self._suppress_process_select_event = True
                try:
                    self.lst.selection_set(())
                    self.lst.focus('')
                finally:
                    self._suppress_process_select_event = False
                return
            if self._draft_has_changes() and (
                not messagebox.askyesno(
                    self.tr('model.process.dialog.discard_draft_title', default='Discard draft'),
                    self.tr('model.process.dialog.discard_and_open_selected', default='Discard current unsaved draft and open selected process?'),
                )
            ):
                self._suppress_process_select_event = True
                try:
                    self.lst.selection_set(())
                    self.lst.focus('')
                finally:
                    self._suppress_process_select_event = False
                return
        self._apply_selected_process()

    def _apply_selected_process(self):
        sel = self.lst.selection()
        if not sel:
            if self.is_draft_session:
                self.refresh_permissions_ui(self._current_process_payload())
                return
            pid = self._ensure_selected_process_id(auto_select=True)
            self.refresh_process_form_view(pid, reason='tree_select')
            return
        item = sel[0]
        try:
            pid = int(item)
        except (TypeError, ValueError):
            self.refresh_process_form_view(None, reason='tree_select_invalid')
            return
        self._set_selected_process_id(pid)
        self.refresh_process_form_view(pid, reason='tree_select')

    def load_process_tasks(self, pid):
        if pid is None:
            self._loaded_tasks = []
            self.update_task_list()
            return
        groups_by_id = {gid: name for gid, name in get_access_groups()}
        tasks = [
            self._task_to_string(
                t['actor'],
                t['category'],
                t['subtype'],
                t['label'],
                t.get('classification') or 'Internal',
                groups_by_id.get(t.get('access_group_id'), ''),
            )
            for t in get_tasks_by_process(pid)
        ]
        self._loaded_tasks = tasks.copy()
        self.update_task_list()

    def refresh_process_permissions_ui(self, pid=None):
        process = None
        if pid is not None:
            process = get_process_by_id(pid)
        self.refresh_permissions_ui(process)

    def _reload_current_process(self):
        pid = self._ensure_selected_process_id()
        if pid is None:
            self.refresh_permissions_ui()
            return
        latest = get_process_by_id(pid)
        if not latest:
            return
        self.process_status.set(latest.get('status') or 'Draft')
        self.process_version.set(latest.get('version') or 'v1.0')
        self.refresh_permissions_ui(latest)
        self.refresh_list(caller='reload_current_process')
        if self.lst.exists(str(pid)):
            self.lst.selection_set(str(pid))
            self.lst.see(str(pid))

    def _should_skip_form_reload(self, target_pid):
        return bool(
            self._editing_text_field
            and self._editing_process_id == target_pid
            and target_pid == self.selected_process_id
        )

    def _refresh_debug_panel(self, process=None, role=None, edit_reason='', publish_reason='', can_edit=False, can_publish=False, missing_publish_fields=None, can_view=True):
        required_debug_vars = (
            'debug_user_var',
            'debug_process_var',
            'explain_edit_var',
            'explain_publish_var',
        )
        if any(not hasattr(self, var_name) for var_name in required_debug_vars):
            LOGGER.debug('[ui-safe] skip debug panel refresh: panel not built')
            return

        actor_id, current_role = get_current_user(self)
        by_id = {eid: nm for eid, nm, *_ in get_all_employees()}
        actor_name = by_id.get(actor_id, '—')
        role = normalize_role(role or current_role)
        process = process or self._current_process_payload()
        process_name = '—'
        if self._widget_is_alive(getattr(self, 'e_name', None)):
            try:
                process_name = self.e_name.get().strip() or '—'
            except tk.TclError:
                process_name = '—'
        classification = '—'
        process_classification = getattr(self, 'process_classification', None)
        if process_classification is not None:
            try:
                classification = process_classification.get() or '—'
            except tk.TclError:
                classification = '—'
        try:
            self.debug_user_var.set(self.tr(
                'model.process.debug.current_user',
                default='Current user: {name} ({role})',
                name=actor_name,
                role=role,
            ))
            self.debug_process_var.set(self.tr(
                'model.process.debug.selected_process',
                default='Selected process: {name} | version={v} | status={s} | classification={c}',
                name=process_name,
                v=process.get('version'),
                s=process.get('status'),
                c=classification,
            ))
            # PART 8: replace technical "Editable: No — {reason}" with plain English.
            edit_msg = self._plain_english_edit_reason(process, can_edit, can_view)
            self.explain_edit_var.set('• ' + edit_msg)
            publish_msg = self._plain_english_publish_reason(
                process,
                can_publish,
                missing_publish_fields or [],
                role,
            )
            self.explain_publish_var.set('• ' + publish_msg)
            if hasattr(self, 'explain_heading_lbl') and self._widget_is_alive(self.explain_heading_lbl):
                if can_edit and can_publish:
                    # All actions enabled — hide the heading to keep the panel tidy.
                    self.explain_heading_lbl.grid_remove()
                else:
                    self.explain_heading_lbl.grid()
        except (AttributeError, tk.TclError, RuntimeError):
            return

    def _current_process_payload(self):
        def _get_var_value(name, default=''):
            var = getattr(self, name, None)
            if var is None:
                return default
            try:
                return var.get()
            except Exception:
                return default

        active_process_id = self.selected_process_id
        if not self.is_draft_session:
            tree_pid = self._selected_pid_from_tree()
            if tree_pid is not None:
                active_process_id = tree_pid

        status_value = _get_var_value('process_status', 'Draft')
        version_value = _get_var_value('process_version', 'v1.0')
        owner_name = (_get_var_value('owner_var', '') or '').strip()
        validator_name = (_get_var_value('validator_var', '') or '').strip()
        effective_date = (_get_var_value('effective_date_var', '') or '').strip() or None
        institution = (_get_var_value('process_institution_var', '') or '').strip() or None
        department = (_get_var_value('process_department_var', '') or '').strip() or None
        classification = _get_var_value('process_classification', 'Internal') or 'Internal'
        access_group_name = (_get_var_value('process_access_group_var', '') or '').strip()

        return {
            'id': None if self.is_draft_session else active_process_id,
            'status': 'Draft' if self.is_draft_session else (status_value or 'Draft'),
            'version': version_value or 'v1.0',
            'owner_actor_id': self._actor_id_from_name(owner_name, field='owner'),
            'validator_actor_id': self._actor_id_from_name(validator_name, field='validator'),
            'effective_date': effective_date,
            'institution': institution,
            'department': department,
            'classification': classification,
            'access_group_id': {name: gid for gid, name in get_access_groups()}.get(access_group_name),
        }

    def _accessible_processes(self):
        actor_id, role = get_current_user(self)
        return [p for p in filter_processes_for_view(self._get_search_process_catalog(), actor_id, role) if p.get('_can_view')]

    def _get_search_process_catalog(self, force_reload=False):
        if force_reload or not self._search_process_catalog:
            self._search_process_catalog = get_process_catalog()
            self._search_processes_by_id = {p['id']: p for p in self._search_process_catalog}
        return self._search_process_catalog

    def _invalidate_search_process_catalog(self):
        self._search_process_catalog = []
        self._search_processes_by_id = {}

    def _build_interactions_from_tasks(self, task_rows):
        counts = {}
        for a, b in zip(task_rows, task_rows[1:]):
            key = (a.get('actor'), b.get('actor'))
            counts[key] = counts.get(key, 0) + 1
        return [{'from': x, 'to': y, 'weight': w} for (x, y), w in counts.items()]

    def _invalidate_after_process_change(self, process_id=None):
        if process_id:
            self.cache.invalidate_process(process_id)
        self.cache.invalidate_global()
        self._mark_ka_selectors_dirty(processes=True)
        self._invalidate_search_process_catalog()

    def _is_process_read_only(self):
        process = self._current_process_payload()
        actor_id, role = get_current_user(self)
        return not can_edit_process(process, actor_id, role)

    def refresh_permissions_ui(self, process=None):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_model_tab_active('Process Form'):
            LOGGER.debug('[ui-safe] skip refresh_permissions_ui: Process Form tab not active')
            return
        required_widgets = (
            getattr(self, 't_desc', None),
            getattr(self, 'e_name', None),
            getattr(self, 'cb_status', None),
            getattr(self, 'cb_owner', None),
            getattr(self, 'cb_validator', None),
            getattr(self, 'e_effective', None),
        )
        if not all(widget_exists(w) for w in required_widgets):
            LOGGER.debug('[ui-safe] skip refresh_permissions_ui: widgets missing')
            return
        if process is None:
            process = self._current_process_payload()
        elif not self.is_draft_session:
            tree_pid = self._selected_pid_from_tree()
            if tree_pid is not None and tree_pid != self.selected_process_id:
                self._set_selected_process_id(tree_pid)
        process_id = (process or {}).get('id')
        if process_id:
            latest = get_process_by_id(process_id)
            if latest:
                process = latest
        actor_id, role = get_current_user(self)
        can_view, view_reason = can_view_process(process, actor_id, role)
        can_edit, edit_reason = explain_save_process(process, role, actor_id=actor_id)
        can_edit_task_items, edit_tasks_reason = explain_edit_tasks(process, role, actor_id=actor_id)
        if self.is_draft_session:
            can_edit_task_items = True
            edit_tasks_reason = 'Enabled in unsaved draft session.'
        can_submit, submit_reason = explain_submit_for_review(process, role, actor_id=actor_id)
        can_publish_now, publish_reason = explain_approve_publish(process, role, actor_id=actor_id)
        missing_publish_fields = self._missing_publish_fields()
        if not can_publish_now and missing_publish_fields:
            publish_reason = f"Disabled: missing fields: {', '.join(missing_publish_fields)}."
        can_new_version, new_version_reason = explain_create_new_version(process, role, actor_id=actor_id)
        can_delete_now, delete_reason = explain_delete_process(process, role, actor_id=actor_id)
        has_selected_process = self.selected_process_id is not None
        can_delete_now = has_selected_process and can_delete_now
        if can_delete_now and process_is_referenced(process_id):
            can_delete_now = False
            delete_reason = self.tr('model.process.dialog.referenced')
        can_retire, retire_reason = can_retire_entity('Process', process, actor_id, role)
        if not can_retire:
            retire_reason = self.tr('model.process.dialog.retire_denied')
        if process_id and (can_retire or can_new_version) and pending_process_revision(process_id):
            can_retire = can_new_version = False
            retire_reason = new_version_reason = self.tr('model.process.dialog.pending')
        can_new_version = can_new_version and can_view and has_selected_process
        if not has_selected_process:
            delete_reason = f"Disabled: process must be saved before delete. {delete_reason}"

        if not can_view:
            edit_reason = f"Restricted. Request access from Admin. {view_reason}"
            edit_tasks_reason = edit_reason
            can_edit = False
            can_edit_task_items = False
            can_delete_now = False
            delete_reason = f"Disabled: {view_reason}"
            safe_set_var(self.restricted_banner_var, 'Restricted. Request access from Admin.')
        else:
            safe_set_var(self.restricted_banner_var, '')
        safe_configure(self.t_desc, state='normal' if (can_view and can_edit) else 'disabled')
        menu_state = 'normal' if (can_view and can_edit_task_items) else 'disabled'
        try:
            self.menu.entryconfigure(self.tr('model.process.menu.edit_task', default='Edit Task'), state=menu_state)
            self.menu.entryconfigure(self.tr('model.process.menu.delete_task', default='Delete Task'), state=menu_state)
        except Exception:
            pass

        safe_configure(self.cb_status, state='disabled')
        for w in (self.e_name, self.cb_owner, self.cb_validator, self.e_effective, self.e_review_freq, self.cb_process_institution, self.cb_process_department, self.cb_process_classification, self.cb_process_access_group):
            safe_configure(w, state='normal' if (can_view and can_edit) else 'disabled')

        self._set_button_state(self.btn_save, can_edit, edit_reason)
        self._set_button_state(self.btn_date_picker, can_edit, edit_reason)
        self._set_button_state(self.btn_add_task, can_edit_task_items, edit_tasks_reason)
        self._set_button_state(getattr(self, 'btn_edit_task', None), can_edit_task_items, edit_tasks_reason)
        self._set_button_state(getattr(self, 'btn_delete_task', None), can_edit_task_items, edit_tasks_reason)
        self._set_button_state(getattr(self, 'btn_move_up', None), can_edit_task_items, edit_tasks_reason)
        self._set_button_state(getattr(self, 'btn_move_down', None), can_edit_task_items, edit_tasks_reason)
        self._set_button_state(self.btn_submit_review, can_submit, submit_reason)
        self._set_button_state(self.btn_publish, can_publish_now, publish_reason)
        self._set_button_state(self.btn_clone_minor, can_new_version, new_version_reason)
        self._set_button_state(self.btn_clone_major, can_new_version, new_version_reason)
        self._set_button_state(self.btn_delete, can_delete_now, delete_reason)
        can_discard, discard_reason = self._can_discard_draft(process)
        if can_discard:
            if widget_exists(self.btn_discard_draft) and not self.btn_discard_draft.winfo_manager():
                self.btn_discard_draft.pack(side=tk.LEFT, padx=(8, 0), pady=0)
        else:
            if widget_exists(self.btn_discard_draft):
                self.btn_discard_draft.pack_forget()
        self._set_button_state(self.btn_discard_draft, can_discard, discard_reason)
        can_mark_reviewed = False
        reviewed_reason = 'Disabled: select a saved process first.'
        if has_selected_process:
            can_mark_reviewed, reviewed_reason, _reviewed_code = self._mark_reviewed_permission('Process', process)
        self._set_button_state(self.btn_mark_reviewed, can_mark_reviewed, reviewed_reason)
        self._set_button_state(self.btn_retire, has_selected_process and can_view and can_retire, retire_reason)
        self._set_button_state(getattr(self, 'btn_request_access', None), not can_view, view_reason)
        safe_set_var(self.action_help_var, self.tr('model.process.action_help_hint', default="Action help: hover any button to see why it's enabled/disabled."))
        self._update_status_badge(process, role)
        self._refresh_governance_markers()
        # PART 2 / PART 3: keep lifecycle indicator + next-step banner in sync.
        self._update_lifecycle_indicator((process or {}).get('status'))
        if hasattr(self, 'next_step_banner_var'):
            self.next_step_banner_var.set(self._next_step_banner_text(process or {}))
        # PART 7b: keep timeline info card in sync.
        self._update_timeline_info_card(process or {})
        self._refresh_debug_panel(process, role, edit_reason, publish_reason, can_edit, can_publish_now, missing_publish_fields=missing_publish_fields, can_view=can_view)


    def _actor_name_by_id(self, actor_id):
        if not actor_id:
            return '—'
        _emp_rows, by_actor_id, _by_actor_name = self._employees_index()
        return (by_actor_id.get(actor_id) or ('', str(actor_id)))[1]

    def _mark_reviewed_reason_text(self, row, reason):
        assigned = self._actor_name_by_id((row or {}).get('validator_actor_id'))
        base = {
            'entity_not_found': 'Selected item could not be loaded.',
            'not_visible_to_actor': 'You do not have visibility for this item.',
            'status_not_published': 'Mark Reviewed requires Published status.',
            'next_review_date_missing': 'Mark Reviewed requires a next review date.',
            'assigned_validator_missing': 'Mark Reviewed requires an assigned periodic reviewer.',
            'viewer_cannot_mark_reviewed': 'Viewer role cannot mark items reviewed.',
            'admin_override': 'Enabled: Admin override is active.',
            'assigned_validator_is_different_actor': 'You are not the assigned reviewer for this item.',
            'role_not_allowed_for_mark_reviewed': 'Your role is not allowed to mark reviewed.',
            'assigned_validator_match': 'Enabled: you are the assigned periodic reviewer.',
        }.get(reason, reason or 'Action unavailable.')
        return f"Assigned periodic reviewer: {assigned}. {base}"

    def _mark_reviewed_permission(self, entity_kind, row):
        role = self._current_user_role()
        allowed, reason = can_actor_mark_reviewed(self.current_user_actor_id, role, entity_kind, row)
        return allowed, self._mark_reviewed_reason_text(row, reason), reason

    def _log_review_action_execute(self, actor_id, kind, entity_id, allowed, reason):
        LOGGER.debug('[review-action] execute actor=%s kind=%s id=%s allowed=%s reason=%s', actor_id, kind, entity_id, allowed, reason)


    def _register_guarded_button(self, button, command, enabled_style='Action.TButton', disabled_style='DisabledAction.TButton', kind='primary'):
        self._guarded_actions[button] = {
            'enabled': True,
            'reason': '',
            'command': command,
            'enabled_style': enabled_style,
            'disabled_style': disabled_style,
            'kind': kind,
        }
        button.configure(command=shared_guarded_command(button, command, blocked_handler=self._on_guarded_blocked))
        self._set_button_state(button, True, '')

    def _on_guarded_blocked(self, reason):
        message = reason or 'This action is unavailable right now.'
        self.action_help_var.set(message)
        try:
            self.bell()
        except Exception:
            pass
        messagebox.showwarning(self.tr('my_work.dialog.action_unavailable_title', default='Action unavailable'), message)

    def _set_process_edit_state(self):
        self.refresh_permissions_ui()

    def _set_button_state(self, button, enabled, reason):
        if button is None:
            return
        guarded = self._guarded_actions.get(button)
        if guarded:
            guarded['enabled'] = enabled
            guarded['reason'] = reason
            set_shared_button_enabled(button, enabled, kind=guarded.get('kind', 'primary'), reason=reason, theme=self._form_palette(), dark_mode=self.dark_mode)
        else:
            set_shared_button_enabled(button, enabled, kind='primary', reason=reason, theme=self._form_palette(), dark_mode=self.dark_mode)
        tip = self._action_tooltips.get(button)
        if tip:
            tip.text = reason
        else:
            set_shared_tooltip(button, reason)

    def _create_date_input(self, parent, date_var, width=18):
        if self._dateentry_supported is False:
            return ttk.Entry(parent, textvariable=date_var, width=width)
        if importlib.util.find_spec('tkcalendar') is None:
            self._dateentry_supported = False
            return ttk.Entry(parent, textvariable=date_var, width=width)
        tkcalendar_mod = importlib.import_module('tkcalendar')
        date_entry_cls = getattr(tkcalendar_mod, 'DateEntry', None)
        if date_entry_cls is None:
            self._dateentry_supported = False
            return ttk.Entry(parent, textvariable=date_var, width=width)
        self._patch_tkcalendar_dateentry_destroy(date_entry_cls)
        try:
            widget = date_entry_cls(parent, textvariable=date_var, date_pattern='yyyy-mm-dd', width=width)
            self._dateentry_supported = True
            return widget
        except Exception as exc:
            self._dateentry_supported = False
            if not self._tkcalendar_fallback_logged:
                LOGGER.debug('[ui] tkcalendar DateEntry unavailable, falling back to Entry: %s', exc)
                self._tkcalendar_fallback_logged = True
            return ttk.Entry(parent, textvariable=date_var, width=width)

    def _patch_tkcalendar_dateentry_destroy(self, date_entry_cls):
        if getattr(date_entry_cls, '_kms_destroy_guard_patched', False):
            return
        original_destroy = getattr(date_entry_cls, 'destroy', None)
        if original_destroy is None:
            return

        def _guarded_destroy(widget):
            try:
                original_destroy(widget)
            except AttributeError as exc:
                if '_determine_downarrow_name_after_id' in str(exc):
                    tk.Widget.destroy(widget)
                    return
                raise

        date_entry_cls.destroy = _guarded_destroy
        date_entry_cls._kms_destroy_guard_patched = True

    def _on_process_institution_change(self):
        self._refresh_process_department_values()

    def _refresh_process_department_values(self):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_model_tab_active('Process Form'):
            return
        if hasattr(self, '_process_apply_department_values'):
            self._process_apply_department_values()

    def _recompute_next_review(self):
        eff = self.effective_date_var.get().strip() or None
        raw_freq = self.review_freq_var.get().strip()
        freq = None
        if raw_freq:
            try:
                freq = int(raw_freq)
            except ValueError:
                freq = None
        try:
            next_dt = compute_next_review_date(eff, freq)
        except Exception:
            next_dt = None
        self.next_review_var.set(next_dt or '')

    def _open_calendar_date_picker(self, date_var, title=None, on_select=None):
        if title is None:
            title = self.tr('model.process.calendar.select_effective_date',
                            default='Select Effective Date')
        base = (date_var.get() or '').strip()
        try:
            current = datetime.strptime(base, '%Y-%m-%d') if base else utc_now()
        except ValueError:
            current = utc_now()

        dlg = tk.Toplevel(self)
        dlg.title(title)
        dlg.resizable(False, False)
        dlg.grab_set()

        month_var = tk.StringVar(value=f"{current.year:04d}-{current.month:02d}")

        header = ttk.Frame(dlg)
        header.pack(fill='x', padx=10, pady=(10, 6))
        ttk.Button(header, text='◀', width=3, command=lambda: redraw(-1)).pack(side=tk.LEFT)
        ttk.Label(header, textvariable=month_var, width=14, anchor='center').pack(side=tk.LEFT, padx=8)
        ttk.Button(header, text='▶', width=3, command=lambda: redraw(1)).pack(side=tk.LEFT)

        cal_frame = ttk.Frame(dlg)
        cal_frame.pack(fill='both', expand=True, padx=10, pady=(0, 10))

        def select_day(day):
            date_var.set(f'{current.year:04d}-{current.month:02d}-{day:02d}')
            if on_select:
                on_select()
            dlg.destroy()

        def redraw(delta_month=0):
            nonlocal current
            if delta_month:
                m0 = current.month - 1 + delta_month
                year = current.year + m0 // 12
                month = m0 % 12 + 1
                current = current.replace(year=year, month=month, day=1)
            else:
                current = current.replace(day=1)
            month_var.set(f"{current.year:04d}-{current.month:02d}")

            for w in cal_frame.winfo_children():
                w.destroy()

            days = [
                self.tr('model.process.calendar.day_mo', default='Mo'),
                self.tr('model.process.calendar.day_tu', default='Tu'),
                self.tr('model.process.calendar.day_we', default='We'),
                self.tr('model.process.calendar.day_th', default='Th'),
                self.tr('model.process.calendar.day_fr', default='Fr'),
                self.tr('model.process.calendar.day_sa', default='Sa'),
                self.tr('model.process.calendar.day_su', default='Su'),
            ]
            for i, d in enumerate(days):
                ttk.Label(cal_frame, text=d, anchor='center', width=4).grid(row=0, column=i, padx=1, pady=1)

            for r, week in enumerate(calendar.monthcalendar(current.year, current.month), start=1):
                for c, day in enumerate(week):
                    if day == 0:
                        ttk.Label(cal_frame, text=' ', width=4).grid(row=r, column=c, padx=1, pady=1)
                    else:
                        ttk.Button(cal_frame, text=str(day), width=4, style='Secondary.TButton', command=lambda d=day: select_day(d)).grid(row=r, column=c, padx=1, pady=1)

        redraw(0)

    def open_effective_date_picker(self):
        if self._is_process_read_only():
            return
        title = self.tr('model.process.calendar.select_effective_date',
                        default='Select Effective Date')
        self._open_calendar_date_picker(self.effective_date_var, title=title, on_select=self._recompute_next_review)

    def open_process_wizard_effective_date_picker(self):
        if not hasattr(self, 'pw_effective'):
            return
        title = self.tr('model.process.calendar.select_effective_date',
                        default='Select Effective Date')
        self._open_calendar_date_picker(
            self.pw_effective,
            title=title,
            on_select=self._process_wizard_calc_next_review,
        )

    def _recompute_adr_next_review(self):
        eff = self.ka_effective_var.get().strip() if hasattr(self, 'ka_effective_var') else ''
        raw_freq = self.ka_review_freq_var.get().strip() if hasattr(self, 'ka_review_freq_var') else ''
        freq = int(raw_freq) if raw_freq.isdigit() else None
        try:
            next_dt = compute_next_review_date(eff or None, freq)
        except Exception:
            next_dt = None
        if hasattr(self, 'ka_next_review_var'):
            self.ka_next_review_var.set(next_dt or '')

    def _is_adr_read_only(self):
        if not self.current_asset_id:
            return False, 'No ADR selected.'
        asset = get_knowledge_asset(self.current_asset_id)
        if not asset:
            return True, 'Selected ADR could not be loaded.'
        allowed, reason = can_edit_asset(asset, self.current_user_actor_id, self._current_user_role())
        if not allowed:
            return True, reason
        return False, ''

    def open_adr_effective_date_picker(self):
        title = self.tr('model.process.calendar.select_adr_effective_date',
                        default='Select ADR Effective Date')
        if not self.current_asset_id:
            # Keep parity with process creation behavior: allow date picking before full metadata is populated.
            self._open_calendar_date_picker(self.ka_effective_var, title=title, on_select=self._recompute_adr_next_review)
            return
        read_only, reason = self._is_adr_read_only()
        if read_only:
            messagebox.showwarning(self.tr('common.dialog.warning_title', default='Warning'), reason)
            return
        self._open_calendar_date_picker(self.ka_effective_var, title=title, on_select=self._recompute_adr_next_review)


    def _actor_id_from_name(self, name, field='owner'):
        if not name:
            return None
        mapping = self._process_owner_id_by_label if field == 'owner' else self._process_validator_id_by_label
        if not mapping:
            self.process_field_options = get_process_field_options(db_api)
            self._process_owner_id_by_label = {label: eid for eid, label in self.process_field_options['owners']}
            self._process_validator_id_by_label = {label: eid for eid, label in self.process_field_options['validators']}
            mapping = self._process_owner_id_by_label if field == 'owner' else self._process_validator_id_by_label
        return mapping.get(name)

    def _validate_publish_requirements(self):
        owner_id = self._actor_id_from_name(self.owner_var.get().strip(), field='owner')
        validator_id = self._actor_id_from_name(self.validator_var.get().strip(), field='validator')
        if not owner_id or not validator_id:
            messagebox.showwarning(
                self.tr('common.dialog.validation_title', default='Validation'),
                self.tr('model.process.dialog.owner_validator_required', default='Owner and validator are required to publish.'),
            )
            return False
        if not self.effective_date_var.get().strip():
            messagebox.showwarning(
                self.tr('common.dialog.validation_title', default='Validation'),
                self.tr('model.process.dialog.effective_date_required', default='Effective date is required to publish.'),
            )
            return False
        return True

    def submit_for_review(self):
        pid = self._ensure_process_for_action()
        if pid is None:
            return
        process = get_process_by_id(pid)
        if not process:
            return messagebox.showwarning(
                self.tr('model.process.dialog.process_title', default='Process'),
                self.tr('model.process.dialog.selected_process_missing', default='Selected process no longer exists.'),
            )
        actor_id, role = get_current_user(self)
        if not self.require_permission(can_submit_for_review(process, actor_id, role), 'Requires Editor or Admin.'):
            return
        try:
            update_process_status(pid, 'Under Review', actor_id=self.current_user_actor_id)
        except (PermissionError, ValueError):
            return self._process_change_warning('refresh')
        self._invalidate_after_process_change(pid)
        self._reload_current_process()

    def approve_publish(self):
        pid = self._ensure_process_for_action()
        if pid is None:
            return
        process = get_process_by_id(pid)
        if not process:
            return messagebox.showwarning(
                self.tr('model.process.dialog.process_title', default='Process'),
                self.tr('model.process.dialog.selected_process_missing', default='Selected process no longer exists.'),
            )
        actor_id, role = get_current_user(self)
        if not self.require_permission(
            can_approve_publish(process, actor_id, role),
            'Requires Reviewer or Admin, and Owner/Validator/Effective date must be set.'
        ):
            return
        try:
            update_process_status(pid, 'Published', actor_id=actor_id)
        except (ValueError, PermissionError):
            return self._process_change_warning('refresh')
        previous = process.get('supersedes_process_id')
        if previous:
            self._invalidate_after_process_change(previous)
        self._refresh_impact_button()
        self._invalidate_after_process_change(pid)
        self._reload_current_process()

    def mark_reviewed(self):
        pid = self._ensure_process_for_action()
        if pid is None:
            return
        proc = get_process_by_id(pid)
        if not proc:
            return messagebox.showwarning(
                self.tr('model.process.dialog.process_title', default='Process'),
                self.tr('model.process.dialog.selected_process_missing', default='Selected process no longer exists.'),
            )
        allowed, reason, reason_code = self._mark_reviewed_permission('Process', proc)
        self._log_review_action_execute(self.current_user_actor_id, 'Process', pid, allowed, reason_code)
        if not allowed:
            return messagebox.showwarning(self.tr('model.process.dialog.review_title', default='Review'), reason)
        mark_process_reviewed(pid, actor_id=self.current_user_actor_id)
        self._invalidate_after_process_change(pid)
        self._reload_current_process()
        self.refresh_monthly_review()
        messagebox.showinfo(
            self.tr('model.process.dialog.review_title', default='Review'),
            self.tr('model.process.dialog.review_timestamp_updated', default='Review timestamp updated.'),
        )

    def create_new_version(self, bump_type='minor'):
        pid = self._ensure_process_for_action()
        if pid is None:
            return
        process = get_process_by_id(pid)
        if not process:
            return messagebox.showwarning(
                self.tr('model.process.dialog.process_title', default='Process'),
                self.tr('model.process.dialog.selected_process_missing', default='Selected process no longer exists.'),
            )
        actor_id, role = get_current_user(self)
        if not self.require_permission(can_create_new_version(process, actor_id, role), 'Only Published processes can create a new version for Admin/Editor roles.'):
            return
        if pending_process_revision(pid):
            return self._process_change_warning('pending')
        try:
            new_id = clone_process_with_tasks(pid, bump_type=bump_type, actor_id=actor_id)
        except (PermissionError, ValueError):
            return self._process_change_warning('refresh')
        self._invalidate_after_process_change(pid)
        if not new_id:
            return
        if hasattr(self, 'status_filter_var'):
            self.status_filter_var.set('all')
            self.status_filter_label_var.set(self._status_filter_value_to_label['all'])
            self.show_draft_var.set(True)
            self.show_review_var.set(True)
            self.process_search.set('')
        self.refresh_all()
        if not self.lst.exists(str(new_id)):
            self._refresh_list_now(caller='create_new_version')
        if self.lst.exists(str(new_id)):
            self.lst.selection_set(str(new_id))
            self.lst.see(str(new_id))
            self.load_process(None)
        self.refresh_permissions_ui({'id': new_id})

    def _refresh_impact_button(self):
        button = getattr(self, 'btn_impact', None)
        if not widget_exists(button):
            return
        actor_id, role = get_current_user(self)
        if role in ('Admin', 'Reviewer'):
            count = len(list_impact_reviews(actor_id))
            button.configure(text=self.tr('impact.button', count=count))
            button.grid()
        else:
            button.grid_remove()

    def _process_change_warning(self, key):
        messagebox.showwarning(
            self.tr('model.process.dialog.process_title', default='Process'),
            self.tr('model.process.dialog.' + key),
        )

    def retire_process(self):
        pid = self._ensure_process_for_action()
        if pid is None:
            return
        process = get_process_by_id(pid)
        actor_id, role = get_current_user(self)
        if not process or not can_retire_entity('Process', process, actor_id, role)[0]:
            return self._process_change_warning('retire_denied')
        if pending_process_revision(pid):
            return self._process_change_warning('pending')
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr('model.process.dialog.confirm_retire'),
        ):
            return
        try:
            update_process_status(pid, 'Retired', actor_id=actor_id)
        except (PermissionError, ValueError):
            return self._process_change_warning('refresh')
        self._invalidate_after_process_change(pid)
        self._reload_current_process()
        self._refresh_impact_button()
        self.refresh_list(caller='retire_process')

    def _on_status_filter_changed(self):
        """PART 5c: handler for the new Show: status filter combobox."""
        label = self.status_filter_label_var.get()
        value = self._status_filter_label_to_value.get(label, 'all')
        self.status_filter_var.set(value)
        # Keep legacy show_draft_var/show_review_var in sync so existing list
        # filtering keeps working until callers are migrated.
        self.show_draft_var.set(value in ('all', 'draft'))
        self.show_review_var.set(value in ('all', 'under_review'))
        self.refresh_list(caller='status_filter_change')

    def _status_filter_includes(self, status):
        """Return True if this status passes the active status filter."""
        value = (self.status_filter_var.get() if hasattr(self, 'status_filter_var') else 'all') or 'all'
        if value == 'all':
            return True
        normalized = normalize_status(status or 'Draft')
        if value == 'draft':
            return normalized == 'Draft'
        if value == 'under_review':
            return normalized == 'Under Review'
        if value == 'published':
            return normalized == 'Published'
        if value == 'superseded':
            return normalized == 'Superseded'
        if value == 'retired':
            return normalized == 'Retired'
        return True

    def update_process_list(self):
        if not self._widget_is_alive(getattr(self, 'lst', None)):
            return 0
        f = self.process_search.get().lower()
        active_pid = self.selected_process_id
        old_display_columns = self.lst.cget('displaycolumns')
        self.lst.configure(displaycolumns=())
        try:
            for row in self.lst.get_children():
                self.lst.delete(row)
            row_idx = 0
            for proc in self.all_procs:
                label = self._format_process_list_label(proc)
                if f and f not in proc.get('name', '').lower() and f not in label.lower():
                    continue
                row_tag = 'even' if row_idx % 2 == 0 else 'odd'
                self.lst.insert('', 'end', iid=str(proc['id']), values=(proc['id'], label), tags=(row_tag,))
                row_idx += 1
        finally:
            self.lst.configure(displaycolumns=old_display_columns)
            self.lst.update_idletasks()

        # PART 5d: empty-state message when no processes match search/filter.
        if hasattr(self, 'process_list_empty_var'):
            if row_idx == 0 and (f or (hasattr(self, 'status_filter_var') and self.status_filter_var.get() != 'all')):
                self.process_list_empty_var.set(self.tr(
                    'process.v2.empty.no_results',
                    default='No processes match your filters. Try clearing the search or changing the status filter.',
                ))
            else:
                self.process_list_empty_var.set('')

        target_pid = None
        if self.is_draft_session:
            self._set_selected_process_id(None)
            self.refresh_permissions_ui(self._current_process_payload())
            return row_idx
        if active_pid is not None and self.lst.exists(str(active_pid)):
            target_pid = active_pid
        elif self.settings.get('last_selected_process_id') is not None and self.lst.exists(str(self.settings.get('last_selected_process_id'))):
            target_pid = self.settings.get('last_selected_process_id')
        else:
            rows = self.lst.get_children()
            if rows:
                try:
                    target_pid = int(rows[0])
                except (TypeError, ValueError):
                    target_pid = None

        if target_pid is not None and self.lst.exists(str(target_pid)):
            self._suppress_process_select_event = True
            try:
                self.lst.selection_set(str(target_pid))
                self.lst.focus(str(target_pid))
                self.lst.see(str(target_pid))
            finally:
                self._suppress_process_select_event = False
            self._set_selected_process_id(target_pid)
        else:
            self._set_selected_process_id(None)

        return row_idx

    def update_task_list(self):
        self._render_task_sequence(filter_text=self._get_task_filter())
        self._sync_draft_tasks_from_loaded()

    def _get_task_filter(self):
        if hasattr(self, 'task_search'):
            return self.task_search.get().lower()
        return ""

    def _render_task_sequence(self, filter_text=""):
        self._task_row_to_index = {}
        for row in self.seq.get_children():
            self.seq.delete(row)
        row_idx = 0
        for idx, itm in enumerate(self._loaded_tasks):
            if filter_text and filter_text not in itm.lower():
                continue
            emp, cat, sub, clsf, grp, lbl = self._task_from_string(itm)
            row_tag = 'even' if row_idx % 2 == 0 else 'odd'
            row_id = str(row_idx)
            self.seq.insert('', 'end', iid=row_id, values=(emp, cat, sub, clsf, grp, lbl.strip()), tags=(row_tag,))
            self._task_row_to_index[row_id] = idx
            row_idx += 1
        self._apply_table_stripes(self.seq)
        # PART 6a: empty state when no tasks are present.
        if hasattr(self, 'tasks_empty_var'):
            if not self._loaded_tasks:
                self.tasks_empty_var.set(self.tr(
                    'process.v2.empty.no_tasks',
                    default="No tasks defined yet. Click 'Add Task' to define the first step of this process.",
                ))
            else:
                self.tasks_empty_var.set('')

    def _move_selected_task(self, delta):
        if not self._require_task_edit_permission():
            return
        sel = self.seq.selection()
        if not sel:
            return
        idx = self._task_row_to_index.get(sel[0])
        if idx is None:
            return
        target = idx + delta
        if target < 0 or target >= len(self._loaded_tasks):
            return
        items = list(self._loaded_tasks)
        items[idx], items[target] = items[target], items[idx]
        self._loaded_tasks = items
        self._render_task_sequence(filter_text=self._get_task_filter())
        self._sync_draft_tasks_from_loaded()

    _drag_idx = None
    def on_task_click(self, e):
        row = self.seq.identify_row(e.y)
        self._drag_idx = self._task_row_to_index.get(row) if row else None
    def on_task_drag(self, e):
        allowed, _reason = self._task_edit_permission()
        if not allowed:
            return
        if self._drag_idx is None:
            return
        row = self.seq.identify_row(e.y)
        if not row:
            return
        i = self._task_row_to_index.get(row)
        if i is None:
            return
        if i != self._drag_idx:
            items = list(self._loaded_tasks)
            items[self._drag_idx], items[i] = items[i], items[self._drag_idx]
            self._loaded_tasks = items
            self._render_task_sequence(filter_text=self._get_task_filter())
            self._sync_draft_tasks_from_loaded()
            self._drag_idx = i
    def on_task_drop(self, e):
        if not self._require_task_edit_permission():
            return
        self._loaded_tasks = list(self._loaded_tasks)
        self._sync_draft_tasks_from_loaded()

    def edit_task(self):
        if not self._require_task_edit_permission():
            return
        sel = self.seq.selection()
        if not sel:
            return
        idx = self._task_row_to_index.get(sel[0])
        if idx is None:
            return
        itm = self._loaded_tasks[idx]
        emp, cat, sub, clsf, grp, lbl = self._task_from_string(itm)

        def _on_save(task):
            new = self._task_to_string(
                task.get('actor_name', ''),
                task.get('category') or 'Task',
                task.get('subtype') or 'User Task',
                task.get('label') or '',
                task.get('classification') or 'Internal',
                task.get('access_group') or '',
            )
            self._loaded_tasks[idx] = new
            self._render_task_sequence(filter_text=self._get_task_filter())
            self._ensure_task_visible_after_change(new)
            self._sync_draft_tasks_from_loaded()

        open_task_editor(
            self,
            mode='edit',
            initial_task={
                'actor_name': emp,
                'category': cat,
                'subtype': sub,
                'classification': clsf,
                'access_group': grp,
                'label': lbl.strip(),
            },
            actor_options=self._task_editor_actor_options(),
            classification_options=CLASSIFICATIONS,
            access_group_options=[''] + [name for _, name in get_access_groups()],
            category_options=self.subtypes,
            defaults=self._task_editor_defaults(
                self.process_classification.get() if hasattr(self, 'process_classification') else 'Internal',
                self.process_access_group_var.get() if hasattr(self, 'process_access_group_var') else '',
            ),
            on_save=_on_save,
            tr=self.tr,
        )

    def delete_task(self):
        if not self._require_task_edit_permission():
            return
        sel = self.seq.selection()
        if not sel: return
        idx = self._task_row_to_index.get(sel[0])
        if idx is None:
            return
        self._loaded_tasks.pop(idx)
        self._render_task_sequence(filter_text=self._get_task_filter())
        self._sync_draft_tasks_from_loaded()

    def delete_process(self):
        if self.is_draft_session:
            if self._draft_has_changes() and (
                not messagebox.askyesno(
                    self.tr('model.process.dialog.discard_draft_title', default='Discard draft'),
                    self.tr('model.process.dialog.discard_unsaved', default='Discard current unsaved draft?'),
                )
            ):
                return
            self.start_draft_session()
            return

        pid = self._ensure_process_for_action()
        if pid is None:
            return
        process = get_process_by_id(pid)
        if not process:
            return messagebox.showwarning(
                self.tr('model.process.dialog.process_title', default='Process'),
                self.tr('model.process.dialog.selected_process_missing', default='Selected process no longer exists.'),
            )
        actor_id, role = get_current_user(self)
        can_view, view_reason = can_view_process(process, actor_id, role)
        if not can_view:
            messagebox.showwarning(
                self.tr('common.dialog.warning_title', default='Warning'),
                self.tr('model.process.dialog.restricted_request_access', default='Restricted. Request access from Admin. {reason}', reason=view_reason),
            )
            return
        if (process.get('status') or 'Draft') != 'Draft':
            messagebox.showwarning(
                self.tr('common.dialog.warning_title', default='Warning'),
                self.tr('model.process.dialog.delete_only_draft', default='Only drafts can be deleted.'),
            )
            return
        if not can_delete_process(process, actor_id, role):
            return self._process_change_warning('delete_denied')
        if process_is_referenced(pid):
            return self._process_change_warning('referenced')
        if not messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr('model.process.dialog.confirm_delete_process', default='Delete process?'),
        ):
            return
        try:
            delete_process_cascade(pid, actor_id=actor_id)
        except sqlite3.IntegrityError:
            return self._process_change_warning('referenced')
        except PermissionError:
            return self._process_change_warning('delete_denied')
        except sqlite3.Error as exc:
            messagebox.showerror(
                self.tr('model.process.dialog.delete_failed_title', default='Delete failed'),
                self.tr('model.process.dialog.delete_failed_msg', default='Unable to delete Draft process #{id}: {error}', id=pid, error=exc),
            )
            return
        self._invalidate_after_process_change(pid)
        self.refresh_list(caller='delete_process')
        if not self.all_procs:
            self.start_draft_session()
        elif self.lst.get_children():
            self.lst.selection_set(self.lst.get_children()[0])
            self._apply_selected_process()

    def discard_draft(self):
        pid = self._ensure_process_for_action()
        if pid is None:
            return
        process = get_process_by_id(pid)
        can_discard, discard_reason = self._can_discard_draft(process)
        if not can_discard:
            self.require_permission(False, discard_reason)
            return
        if not messagebox.askyesno(
            self.tr('model.process.dialog.confirm_discard_title', default='Confirm discard'),
            self.tr('model.process.dialog.confirm_discard_msg', default='Discard this empty untitled draft? This cannot be undone.'),
        ):
            return
        fallback_pid = self.previous_process_id
        try:
            delete_process_cascade(pid, actor_id=self.current_user_actor_id, context='Discard Draft')
        except sqlite3.IntegrityError:
            return self._process_change_warning('referenced')
        except PermissionError:
            return self._process_change_warning('delete_denied')
        self._invalidate_after_process_change(pid)
        self.refresh_list(caller='discard_draft')
        if fallback_pid and self.lst.exists(str(fallback_pid)):
            self.lst.selection_set(str(fallback_pid))
            self.lst.focus(str(fallback_pid))
            self.lst.see(str(fallback_pid))
            self._apply_selected_process()
        else:
            rows = self.lst.get_children()
            if rows:
                self.lst.selection_set(rows[0])
                self.lst.focus(rows[0])
                self._apply_selected_process()
            else:
                self.new()

    def delete(self):
        self.delete_process()

    def refresh_list(self, caller='unknown', debounce_ms=200):
        if getattr(self, '_ui_rebuilding', False):
            return
        LOGGER.debug('[perf] load_processes_list requested caller=%s', caller)
        if self._loading_process_list:
            LOGGER.debug('[perf] load_processes_list skipped caller=%s reason=already_loading', caller)
            return
        if self._process_list_debounce_after_id is not None:
            try:
                self.after_cancel(self._process_list_debounce_after_id)
            except Exception:
                pass
            self._process_list_debounce_after_id = None

        def _run():
            self._process_list_debounce_after_id = None
            self._refresh_list_now(caller=caller)

        self._process_list_debounce_after_id = self._after(max(0, int(debounce_ms)), _run)

    def _refresh_list_now(self, caller='unknown'):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_model_tab_active('Process Form'):
            return
        if self._loading_process_list:
            LOGGER.debug('[perf] load_processes_list skipped caller=%s reason=already_loading_now', caller)
            return
        self._loading_process_list = True
        self._refresh_impact_button()
        LOGGER.debug('[perf] load_processes_list start caller=%s', caller)
        try:
            with timed('load_processes_list', caller=caller):
                with timed('process_query'):
                    all_rows = self._get_search_process_catalog(force_reload=True)
                with timed('process_filter_python'):
                    actor_id, role = get_current_user(self)
                    rows = []
                    # PART 5c: status filter combobox supersedes the legacy
                    # show_draft / show_review checkboxes when present.
                    include_draft = getattr(self, 'show_draft_var', None).get() if hasattr(self, 'show_draft_var') else True
                    include_review = getattr(self, 'show_review_var', None).get() if hasattr(self, 'show_review_var') else True
                    status_filter_active = (
                        hasattr(self, 'status_filter_var')
                        and (self.status_filter_var.get() or 'all') != 'all'
                    )
                    for proc in filter_processes_for_view(all_rows, actor_id, role):
                        status = proc.get('status') or 'Draft'
                        if status_filter_active and not self._status_filter_includes(status):
                            continue
                        if status == 'Draft' and not include_draft:
                            continue
                        if status == 'Under Review' and not include_review:
                            continue
                        rows.append(proc)
                    rows.sort(key=self._process_row_sort_key)
                    self.all_procs = rows
                task_total = sum(int(p.get('task_count') or 0) for p in self.all_procs)
                LOGGER.debug('[perf] processes loaded=%s task_count_total=%s', len(self.all_procs), task_total)
                tree_started = time.perf_counter()
                if not widget_exists(getattr(self, 'lst', None)):
                    LOGGER.debug('[ui-safe] skipped process tree insert: widget not available')
                    inserted = 0
                else:
                    inserted = self.update_process_list()
                tree_ms = (time.perf_counter() - tree_started) * 1000
                LOGGER.debug('[perf] tree_insert ms=%.1f rows=%s', tree_ms, inserted)
                if self.selected_process_id is not None and not self.is_draft_session:
                    self.load_process_details(self.selected_process_id)
                if not self.all_procs:
                    self.start_draft_session()
        finally:
            self._loading_process_list = False

    def load_process(self, _):
        self._apply_selected_process()

    def clear_process_details_ui(self):
        if hasattr(self, 'e_name'):
            original_state = str(self.e_name.cget('state'))
            if original_state in ('readonly', 'disabled'):
                self.e_name.configure(state='normal')
            self.e_name.delete(0, tk.END)
            if original_state in ('readonly', 'disabled'):
                self.e_name.configure(state=original_state)
        if hasattr(self, 't_desc'):
            original_state = str(self.t_desc.cget('state'))
            self.t_desc.configure(state='normal')
            self.t_desc.delete('1.0', 'end')
            if original_state == 'disabled':
                self.t_desc.configure(state='disabled')
        self._loaded_tasks = []
        self.update_task_list()
        self._render_feedback_banner('process', {})
        self._refresh_process_bookmark_ui()

    def set_process_badge(self, text, style='muted'):
        palette = self._form_palette()
        style_map = {
            'muted': (palette['muted_fg'], palette['panel2']),
            'info': ('#ffffff', palette['accent_bg']),
            'warning': (palette['warning_fg'], palette['panel2']),
            'archived': (palette['muted_fg'], palette['panel2']),
        }
        fg, bg = style_map.get(style, style_map['muted'])
        self.badge_label.configure(text=text, fg=fg, bg=bg)
        self.status_badge_var.set(text)

    def set_name_desc(self, name, description):
        if self._widget_is_alive(getattr(self, 'e_name', None)):
            try:
                original_state = str(self.e_name.cget('state'))
                if original_state in ('readonly', 'disabled'):
                    self.e_name.configure(state='normal')
                self.e_name.delete(0, tk.END)
                self.e_name.insert(0, name or '')
                if original_state in ('readonly', 'disabled'):
                    self.e_name.configure(state=original_state)
            except (tk.TclError, RuntimeError):
                pass
        if self._widget_is_alive(getattr(self, 't_desc', None)):
            try:
                original_state = str(self.t_desc.cget('state'))
                self.t_desc.configure(state='normal')
                self.t_desc.delete('1.0', 'end')
                self.t_desc.insert('1.0', description or '')
                if original_state == 'disabled':
                    self.t_desc.configure(state='disabled')
            except (tk.TclError, RuntimeError):
                pass

    def set_governance_fields(self, proc, restricted=False):
        self.process_status.set(proc.get('status') or 'Draft')
        self.process_version.set(proc.get('version') or 'v1.0')
        self.process_classification.set(proc.get('classification') or 'Internal')
        if restricted:
            self.owner_var.set('Restricted')
            self.validator_var.set('Restricted')
            self.effective_date_var.set('Restricted')
            self.review_freq_var.set('Restricted')
            self.next_review_var.set('Restricted')
            self.process_institution_var.set('Restricted')
            self.process_department_var.set('Restricted')
            self.process_access_group_var.set('Restricted')
            return
        names_by_id = {eid: nm for eid, nm, _, _, _, _ in get_all_employees()}
        self.owner_var.set(names_by_id.get(proc.get('owner_actor_id'), ''))
        self.validator_var.set(names_by_id.get(proc.get('validator_actor_id'), ''))
        self.effective_date_var.set(proc.get('effective_date') or '')
        self.review_freq_var.set(str(proc.get('review_frequency_months') or ''))
        self.next_review_var.set(proc.get('next_review_date') or '')
        self.process_institution_var.set(proc.get('institution') or '')
        self._refresh_process_department_values()
        self.process_department_var.set(proc.get('department') or '')
        groups = {gid: name for gid, name in get_access_groups()}
        self.process_access_group_var.set(groups.get(proc.get('access_group_id'), ''))

    def update_action_buttons(self, proc, can_edit, edit_reason):
        self.refresh_permissions_ui(proc)

    def update_status_badge(self, status, can_edit, role):
        role = normalize_role(role)
        status = normalize_status(status)
        can_edit = bool(can_edit) and role != ROLES['VIEWER']
        if status == 'Draft':
            if can_edit:
                text = self.tr('ui.status_badge.draft_editable', default='DRAFT — editable')
            else:
                text = self.tr('ui.status_badge.draft_readonly', default='DRAFT — read-only')
            style = 'info' if can_edit else 'muted'
        elif status == 'Under Review':
            text = self.tr('ui.status_badge.under_review', default='UNDER REVIEW — locked')
            style = 'warning'
        elif status == 'Published':
            text = self.tr('ui.status_badge.published', default='PUBLISHED — read-only')
            style = 'info'
        elif status == 'Superseded':
            text = self.tr('ui.status_badge.superseded', default='SUPERSEDED — archived')
            style = 'archived'
        elif status == 'Retired':
            text = self.tr('ui.status_badge.retired', default='RETIRED — archived')
            style = 'archived'
        else:
            text = self.tr('model.process.no_process_selected', default='No process selected')
            style = 'muted'
        self.set_process_badge(text=text, style=style)

    def refresh_process_form_view(self, pid, reason):
        if getattr(self, '_ui_rebuilding', False):
            return
        if not self.is_model_tab_active('Process Form'):
            LOGGER.debug('[ui-safe] skip refresh_process_form_view: Process Form tab not active')
            return
        actor_id, role = get_current_user(self)
        LOGGER.debug('[ui] refresh_process_form_view pid=%s reason=%s actor=%s role=%s', pid, reason, actor_id, role)
        if pid is None:
            self.clear_process_details_ui()
            self.set_process_badge(text=self.tr('model.process.no_process_selected', default='No process selected'), style='muted')
            self.refresh_permissions_ui({'id': None, 'status': 'Draft'})
            self._render_timeline('Process', None, None)
            self._refresh_process_bookmark_ui()
            return

        self.is_draft_session = False
        self.draft_process_fields = {}
        self.draft_tasks = []
        self._set_selected_process_id(pid)
        self._bind_name_entry_events()

        proc = get_process_by_id(pid)
        if not proc:
            LOGGER.debug('[ui] refresh_process_form_view missing pid=%s', pid)
            self.clear_process_details_ui()
            self.set_process_badge(text=self.tr('model.process.no_process_selected', default='No process selected'), style='muted')
            self._refresh_process_bookmark_ui()
            return

        LOGGER.debug('[ui] proc db name=%s status=%s version=%s', proc.get('name') or '', proc.get('status') or 'Draft', proc.get('version') or 'v1.0')
        allowed, view_reason = can_view_process(proc, actor_id, role)
        LOGGER.debug('[ui] can_view=%s reason=%s', allowed, view_reason)

        if not allowed:
            # PART 10: Show the lock overlay instead of empty "Restricted" fields.
            self._show_restricted_overlay(proc)
            restricted = self._restricted_process_placeholder(proc, view_reason)
            self.set_name_desc(restricted['name'], f"Restricted content. {view_reason}")
            self.set_governance_fields(proc, restricted=True)
            self.load_process_tasks(pid)
            can_edit, edit_reason = can_edit_process(proc, actor_id, role), f"Restricted. Request access from Admin. {view_reason}"
            self.update_action_buttons(restricted, can_edit, edit_reason)
            self.action_help_var.set(edit_reason)
            self.update_status_badge(proc.get('status'), can_edit, role)
            self._render_feedback_banner('process', proc)
            self._refresh_process_bookmark_ui()
            return

        self._hide_restricted_overlay()
        self.set_name_desc(proc.get('name') or '', proc.get('description') or '')
        self.set_governance_fields(proc)
        self.load_process_tasks(pid)
        can_edit, edit_reason = can_edit_process(proc, actor_id, role), ''
        self.update_action_buttons(proc, can_edit, edit_reason)
        self.update_status_badge(proc.get('status'), can_edit, role)
        self._render_feedback_banner('process', proc)
        self._refresh_process_bookmark_ui()
        self._refresh_debug_panel(proc, role)
        self._render_timeline('Process', pid, proc)
        if proc.get('classification') in ('Confidential', 'Restricted'):
            insert_access_log_entry(actor_id, 'process', pid,
                                    proc.get('classification'), 'view')
        if hasattr(self, 'bpmn_cb'):
            self.refresh_bpmn_list()
        if hasattr(self, 'inter_cb'):
            self.refresh_interactions_list()
        if self._loaded_tasks and hasattr(self, 'inst_cb'):
            inst = self._loaded_tasks[0].split('|')[0]
            if inst in self.inst_cb['values']:
                self.inst_cb.set(inst)
                self.load_institution()

    def load_process_details(self, pid):
        if getattr(self, '_ui_rebuilding', False):
            return
        self.refresh_process_form_view(pid, reason='load_process_details')

    def _bind_name_entry_events(self):
        if not self._widget_is_alive(getattr(self, 'e_name', None)):
            return
        self.e_name.bind('<KeyPress>', self._on_name_keypress)
        self.e_name.bind('<<Paste>>', self._on_name_paste)
        self.e_name.bind('<Control-v>', self._on_name_paste)
        self.e_name.bind('<FocusIn>', self._on_name_focus_in)
        self.e_name.bind('<KeyRelease>', self._on_name_key_release)
        self.e_name.bind('<FocusOut>', self._on_name_focus_out)
        if self._widget_is_alive(getattr(self, 't_desc', None)):
            self.t_desc.bind('<FocusIn>', self._on_desc_focus_in)
            self.t_desc.bind('<KeyRelease>', self._on_desc_key_release)
            self.t_desc.bind('<FocusOut>', self._on_desc_focus_out)

    def _selected_process_is_untitled(self):
        pid = self.selected_process_id
        if pid is None:
            return False
        proc = get_process_by_id(pid) or {}
        name = (proc.get('name') or '').strip()
        return bool(name) and name.startswith('Untitled')

    def _on_name_focus_in(self, _event=None):
        self._editing_text_field = True
        self._editing_process_id = self.selected_process_id

    def _on_name_key_release(self, _event=None):

        if self.is_draft_session:
            return
        self._editing_text_field = True
        self._editing_process_id = self.selected_process_id
        self._text_dirty_fields.add('name')
        pid = self.selected_process_id
        if pid is None:
            return
        process = self._current_process_payload()
        actor_id, role = get_current_user(self)
        if not can_edit_process(process, actor_id, role) or (process.get('status') != 'Draft'):
            return
        current_name = self.e_name.get().strip()
        if not current_name:
            current_name = 'Untitled process'
        display_name = self._format_process_display({
            'name': current_name,
            'version': self.process_version.get() or 'v1.0',
            'status': self.process_status.get() or 'Draft',
            'classification': self.process_classification.get() or 'Internal',
        })
        if self._name_live_update_after_id:
            self.after_cancel(self._name_live_update_after_id)
        self._name_live_update_after_id = self._after(120, lambda p=pid, dn=display_name: self._apply_live_name_update(p, dn))

    def _on_name_keypress(self, event):

        if self.is_draft_session:
            return
        self._editing_text_field = True
        self._editing_process_id = self.selected_process_id
        self._text_dirty_fields.add('name')
        if not event.char or len(event.char) != 1:
            return
        pid = self.selected_process_id
        if pid is None:
            return
        if self._untitled_autocleared.get(pid):
            return
        if not self._selected_process_is_untitled():
            return
        # Avoid manual delete/insert on each key press (can feel like
        # character-by-character overwrite on some platforms). Instead,
        # select the placeholder text once and let normal Entry behavior
        # replace it with the user's typed input.
        self.e_name.selection_range(0, tk.END)
        self.e_name.icursor(tk.END)
        self._untitled_autocleared[pid] = True

    def _on_name_paste(self, _event=None):

        if self.is_draft_session:
            return
        pid = self.selected_process_id
        if pid is None:
            return
        if self._untitled_autocleared.get(pid):
            return
        if not self._selected_process_is_untitled():
            return
        try:
            clip = self.clipboard_get()
        except tk.TclError:
            clip = ''
        self.e_name.delete(0, tk.END)
        self.e_name.insert(0, clip)
        self._untitled_autocleared[pid] = True
        return 'break'

    def _apply_live_name_update(self, pid, display_name):
        self._name_live_update_after_id = None
        self.process_field_options = {}
        self._process_owner_id_by_label = {}
        self._process_validator_id_by_label = {}
        self.update_list_row_title(pid, display_name)
        self._schedule_name_autosave(pid)

    def update_list_row_title(self, pid, display_name):
        if not hasattr(self, 'lst'):
            return
        iid = str(pid)
        if not self.lst.exists(iid):
            return
        values = self.lst.item(iid, 'values')
        proc_id = values[0] if values else pid
        self.lst.item(iid, values=(proc_id, display_name))
        current_sel = self.lst.selection()
        if not current_sel or current_sel[0] != iid:
            self.lst.selection_set(iid)
        self.lst.focus(iid)
        self.lst.see(iid)

    def _schedule_name_autosave(self, pid):
        if self._name_autosave_after_id:
            self.after_cancel(self._name_autosave_after_id)
        self._name_autosave_after_id = self._after(800, lambda p=pid: self._autosave_process_name(p))

    def _autosave_process_name(self, pid):
        self._name_autosave_after_id = None
        if pid != self.selected_process_id:
            return
        process = self._current_process_payload()
        actor_id, role = get_current_user(self)
        if not can_edit_process(process, actor_id, role) or (process.get('status') != 'Draft'):
            return
        current_name = self.e_name.get().strip() or 'Untitled process'
        current = get_process_by_id(pid) or {}
        if (current.get('name') or '').strip() == current_name:
            return
        try:
            update_process_name(pid, current_name, actor_id=self.current_user_actor_id, context='Process Form Autosave')
        except PermissionError:
            return self._process_change_warning('refresh')
        self._invalidate_after_process_change(pid)

    def _on_name_focus_out(self, _event=None):
        self._editing_text_field = False
        self._editing_process_id = None
        if not self.e_name.get().strip():
            self.e_name.delete(0, tk.END)
            self.e_name.insert(0, 'Untitled process')
        if self._name_live_update_after_id:
            self.after_cancel(self._name_live_update_after_id)
            self._name_live_update_after_id = None
        self.process_field_options = {}
        self._process_owner_id_by_label = {}
        self._process_validator_id_by_label = {}

    def _on_desc_focus_in(self, _event=None):
        self._editing_text_field = True
        self._editing_process_id = self.selected_process_id

    def _on_desc_key_release(self, _event=None):
        self._editing_text_field = True
        self._editing_process_id = self.selected_process_id
        self._text_dirty_fields.add('desc')

    def _on_desc_focus_out(self, _event=None):
        self._editing_text_field = False
        self._editing_process_id = None

    def _missing_publish_fields(self):
        return compute_missing_prereqs(
            self._actor_id_from_name(self.owner_var.get().strip(), field='owner'),
            self._actor_id_from_name(self.validator_var.get().strip(), field='validator'),
            self.effective_date_var.get().strip(),
        )

    def _refresh_governance_markers(self):
        required = ('owner_validation_lbl', 'validator_validation_lbl', 'effective_validation_lbl', 'publish_ready_lbl')
        if not all(self._widget_is_alive(getattr(self, name, None)) for name in required):
            return
        palette = self._form_palette()
        missing = set(self._missing_publish_fields())
        set_prereq_indicator(self.owner_validation_lbl, ok='Owner' not in missing, theme=palette)
        set_prereq_indicator(self.validator_validation_lbl, ok='Validator' not in missing, theme=palette)
        set_prereq_indicator(self.effective_validation_lbl, ok='Effective Date' not in missing, theme=palette)
        render_prereq_summary(self.publish_ready_lbl, sorted(missing), theme=palette)
        if hasattr(self, 'publish_ready_var'):
            try:
                self.publish_ready_var.set(self.publish_ready_lbl.cget('text'))
            except (tk.TclError, RuntimeError):
                pass

    def _update_status_badge(self, process, role):
        actor_id, _current_role = get_current_user(self)
        can_edit = can_edit_process(process or {}, actor_id, role)
        self.update_status_badge((process or {}).get('status'), can_edit, role)

    def _can_discard_draft(self, process=None):
        process = process or self._current_process_payload()
        pid = (process or {}).get('id')
        if not pid:
            return False, 'Disabled: select a process first.'
        actor_id, role = get_current_user(self)
        can_edit, _reason = explain_save_process(process, role, actor_id=actor_id)
        if not can_edit:
            return False, 'Disabled: editing permission required.'
        status = normalize_status((process or {}).get('status'))
        if status != 'Draft':
            return False, 'Disabled: Discard Draft is available only for Draft status.'
        if not can_delete_process(process, actor_id, role):
            return False, self.tr('model.process.dialog.delete_denied')
        if process_is_referenced(pid):
            return False, self.tr('model.process.dialog.referenced')
        task_count = len(get_tasks_by_process(pid))
        if task_count != 0:
            return False, 'Disabled: draft has tasks. Remove tasks first.'
        latest = get_process_by_id(pid) or process or {}
        current_name = (latest.get('name') or self.e_name.get() or '').strip()
        if current_name not in ('', 'Untitled process'):
            return False, 'Disabled: draft has a custom name.'
        return True, 'Discard this empty untitled draft.'
