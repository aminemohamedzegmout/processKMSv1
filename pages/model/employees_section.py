import tkinter as tk
from tkinter import ttk, messagebox

import services.database_compat as db_api

from services.database_compat import (
    delete_employee,
    get_access_groups,
    get_actor_access_group_ids,
    get_all_employees,
    get_connection,
    insert_employee,
    set_actor_access_groups,
    update_employee,
)
from governance import get_current_user
from ui_shared.forms.process_fields import get_process_field_options
from rendering.widgets import bind_mousewheel
from devtools.perf import timed
from ui_components.design_system import (
    CARD_PAD,
    create_empty_state,
    create_help_button,
)

PADX, PADY = 12, 8

INITIAL_ADMIN_ACTOR_ID = 1
INITIAL_ADMIN_NAME = 'Initial Admin'


_ACCESS_GROUPS_HELP_DEFAULT_TITLE = 'About Access Groups'
_ACCESS_GROUPS_HELP_DEFAULT_BODY = (
    'Access Groups grant additional permissions on specific classified content beyond the user\'s base Role.\n\n'
    'How effective permissions are computed:\n'
    'A user can access a classified item if EITHER:\n'
    '- Their Role includes the required permission, OR\n'
    '- They are a member of an Access Group that includes that permission\n\n'
    'Example:\n'
    'A user with Role \'Viewer\' (read-only on non-classified content) who is added to the \'HR Confidential\' '
    'access group gains read access to HR Confidential items — without becoming an Editor or Admin.\n\n'
    'Tips:\n'
    '- Use Access Groups for content-specific permissions, not role-wide changes\n'
    '- Audit Access Group membership periodically — add it to your governance review meeting agenda\n'
    '- Removing a user from an Access Group is immediate; their access is revoked at the next page load\n'
    "- The 'access_groups' table is configured by Admins via the database or a separate Admin sub-page (not yet implemented in this version)"
)

_ROLES_HELP_DEFAULT_TITLE = 'About Roles'
_ROLES_HELP_DEFAULT_BODY = (
    'The Role field assigns a base permission set to the employee. Four roles exist:\n\n'
    '- Viewer — Read-only access to non-classified Knowledge Assets, Processes, and dashboards. '
    'Cannot create, edit, or comment.\n\n'
    '- Editor — Can create Drafts of Processes and Knowledge Assets, edit own drafts, submit for review. '
    'Can comment and submit feedback.\n\n'
    '- Reviewer — All Editor permissions, plus the ability to validate items in their Validation Queue '
    '(Approve Publish / Request Changes). Reviewer is typically assigned per-item via the Validator field, '
    'not via Role alone.\n\n'
    '- Admin — Full system access including all governance pages, the Administration page, the ability to '
    'manage other employees, and override capabilities.\n\n'
    'Roles are additive with Access Groups — see the Access Groups help for the full RBAC model.'
)

_ACCESS_GROUP_DESCRIPTIONS = {
    'HR Confidential': 'Grants read access to HR-classified items (e.g. personnel files, salary data).',
    'IT Restricted': 'Grants read access to IT-restricted items (e.g. infrastructure secrets, network plans).',
    'Compliance Team': 'Grants read access to compliance-restricted items (e.g. audit findings, regulatory submissions).',
    'Legal Privileged': 'Grants read access to legal-privileged items (e.g. counsel memos, litigation files).',
}


class EmployeesSectionMixin:
    def _build_employee_tab(self, frm):
        t = self.tr
        frm.grid_rowconfigure(0, weight=1)
        frm.grid_columnconfigure(0, weight=1)

        content = ttk.Frame(frm, padding=CARD_PAD)
        content.grid(row=0, column=0, sticky='nsew')
        content.grid_rowconfigure(3, weight=1)
        content.grid_columnconfigure(0, weight=1)

        title_row = ttk.Frame(content)
        title_row.grid(row=0, column=0, sticky='ew', pady=(0, 2))
        title_row.grid_columnconfigure(0, weight=1)
        ttk.Label(title_row, text=t('employees.title', default='Employees'), style='Title.TLabel').grid(
            row=0, column=0, sticky='w'
        )
        self.employees_tab_help_btn = create_help_button(
            title_row,
            on_click=lambda: self._show_admin_tab_help_popup('employees'),
        )
        self.employees_tab_help_btn.grid(row=0, column=1, sticky='e', padx=(8, 0))

        ttk.Label(
            content,
            text=t('admin.employees.intro', default='Manage team members, assign roles, and configure access groups.'),
            style='Muted.TLabel',
            wraplength=900,
        ).grid(row=1, column=0, sticky='w', pady=(0, 8))

        self.employees_bootstrap_banner_var = tk.StringVar(value='')
        self.employees_bootstrap_banner = ttk.Label(
            content,
            textvariable=self.employees_bootstrap_banner_var,
            style='Warning.TLabel',
            wraplength=900,
        )
        self.employees_bootstrap_banner.grid(row=2, column=0, sticky='ew', pady=(0, 6))
        self.employees_bootstrap_banner.grid_remove()

        f = ttk.Frame(content, style='Card.TFrame')
        f.grid(row=3, column=0, sticky='nsew', pady=(0, 8))
        cols = ('id', 'name', 'position', 'department', 'institution', 'role')
        self.emp_list = ttk.Treeview(f, columns=cols, show='headings', selectmode='browse')
        for col, title, width, anchor in [
            ('id', 'ID', 60, 'center'),
            ('name', t('common.field.name', default='Name'), 180, 'w'),
            ('position', t('common.field.position', default='Position'), 140, 'w'),
            ('department', t('process.field.department_plain', default='Department'), 150, 'w'),
            ('institution', t('process.field.institution_plain', default='Institution'), 150, 'w'),
            ('role', t('common.field.role', default='Role'), 100, 'center')
        ]:
            self.emp_list.heading(col, text=title)
            self.emp_list.column(col, width=width, anchor=anchor, stretch=(col != 'id'))
        f.grid_rowconfigure(0, weight=1)
        f.grid_columnconfigure(0, weight=1)
        self.emp_list.grid(row=0, column=0, sticky='nsew')
        sb = ttk.Scrollbar(f, orient='vertical', command=self.emp_list.yview)
        sb.grid(row=0, column=1, sticky='ns')
        self.emp_list.configure(yscrollcommand=sb.set)
        self.emp_list.bind('<<TreeviewSelect>>', self.on_emp_select)
        bind_mousewheel(self.emp_list, self.emp_list)

        # Empty-state placeholder (shown only when no employees are present)
        self.emp_empty_state = create_empty_state(
            f,
            icon='👥',
            title_key='administration.v2.empty.employees.title',
            body_key='administration.v2.empty.employees.body',
            tr_func=self.tr,
            anchor='top',
        )
        self.emp_empty_state.grid(row=0, column=0, columnspan=2, sticky='nsew')
        self.emp_empty_state.grid_remove()
        self._emp_table_widgets = (self.emp_list, sb)

        form_box = ttk.LabelFrame(content, text=t('employees.details', default='Employee Details'))
        form_box.grid(row=4, column=0, sticky='ew', pady=(0, 0))
        form_box.grid_columnconfigure(0, weight=0)
        form_box.grid_columnconfigure(1, weight=1)

        ttk.Label(form_box, text=t('common.field.name_colon', default='Name:')).grid(row=0, column=0, sticky='e', padx=(10, 8), pady=(10, 6))
        self.e_emp_name = ttk.Entry(form_box)
        self.e_emp_name.grid(row=0, column=1, sticky='ew', padx=(0, 10), pady=(10, 6))

        ttk.Label(form_box, text=t('common.field.position_colon', default='Position:')).grid(row=1, column=0, sticky='e', padx=(10, 8), pady=6)
        self.e_emp_pos = ttk.Combobox(form_box)
        self.e_emp_pos.grid(row=1, column=1, sticky='ew', padx=(0, 10), pady=6)

        ttk.Label(form_box, text=t('process.field.department', default='Department:')).grid(row=2, column=0, sticky='e', padx=(10, 8), pady=6)
        self.e_emp_dept = ttk.Combobox(form_box)
        self.e_emp_dept.grid(row=2, column=1, sticky='ew', padx=(0, 10), pady=6)

        ttk.Label(form_box, text=t('process.field.institution', default='Institution:')).grid(row=3, column=0, sticky='e', padx=(10, 8), pady=6)
        self.e_emp_inst = ttk.Combobox(form_box)
        self.e_emp_inst.grid(row=3, column=1, sticky='ew', padx=(0, 10), pady=6)

        # Role row with help button
        role_label_frame = ttk.Frame(form_box)
        role_label_frame.grid(row=4, column=0, sticky='e', padx=(10, 8), pady=6)
        ttk.Label(role_label_frame,
                  text=t('common.field.role_colon', default='Role:')).pack(side='left')
        self.e_emp_role_help_btn = create_help_button(
            role_label_frame,
            on_click=self._show_employees_roles_help_popup,
            size='tiny',
        )
        self.e_emp_role_help_btn.pack(side='left', padx=(4, 0))
        self.e_emp_role = ttk.Combobox(form_box, values=self.roles, state='readonly')
        self.e_emp_role.grid(row=4, column=1, sticky='ew', padx=(0, 10), pady=6)
        self.e_emp_role.set('Viewer')

        # Access Groups label with help button (replaces single Entry text input)
        groups_label_frame = ttk.Frame(form_box)
        groups_label_frame.grid(row=5, column=0, sticky='ne', padx=(10, 8), pady=6)
        ttk.Label(
            groups_label_frame,
            text=t('administration.v2.access_groups.label',
                   default='Access Groups') + ':',
        ).pack(side='left')
        self.e_emp_groups_help_btn = create_help_button(
            groups_label_frame,
            on_click=self._show_employees_access_groups_help_popup,
            size='tiny',
        )
        self.e_emp_groups_help_btn.pack(side='left', padx=(4, 0))

        groups_picker = ttk.Frame(form_box)
        groups_picker.grid(row=5, column=1, sticky='ew', padx=(0, 10), pady=6)
        groups_picker.grid_columnconfigure(0, weight=1)

        # Each entry: (gid, name, BooleanVar, Checkbutton)
        self._emp_access_group_vars = []
        # Inner frame populated/refreshed by _refresh_emp_access_group_options
        self._emp_access_group_picker = groups_picker
        self._refresh_emp_access_group_options()

        bf = ttk.Frame(form_box)
        bf.grid(row=6, column=0, columnspan=2, sticky='w', padx=10, pady=(8, 10))
        self.emp_btn_add = ttk.Button(
            bf,
            text=f"➕ {t('common.action.add', default='Add')}",
            command=self.add_employee,
            style='Action.TButton',
        )
        self.emp_btn_add.pack(side=tk.LEFT, padx=(0, 8))
        self.emp_btn_update = ttk.Button(
            bf,
            text=f"✏️ {t('common.action.update', default='Update')}",
            command=self.update_employee,
            style='Action.TButton',
        )
        self.emp_btn_update.pack(side=tk.LEFT, padx=(0, 8))
        self.emp_btn_delete = ttk.Button(
            bf,
            text=f"🗑️ {t('common.action.delete', default='Delete')}",
            command=self.delete_employee,
            style='Danger.TButton',
        )
        self.emp_btn_delete.pack(side=tk.LEFT, padx=(0, 8))
        self.emp_btn_refresh = ttk.Button(
            bf,
            text=f"🔄 {t('common.action.refresh', default='Refresh')}",
            command=lambda: self.refresh_employees(caller='employees_refresh_button'),
            style='Action.TButton',
        )
        self.emp_btn_refresh.pack(side=tk.LEFT, padx=(0, 8))

        # Framework alignment footer
        ttk.Label(
            content,
            text=t(
                'administration.v2.framework_note.employees',
                default=(
                    'Framework alignment: ISO 30401 §7.1 (Resources), §7.2 (Competence); '
                    'ISO 27001 §A.9.2 (User access management). '
                    'Role + Access Group together implement the RBAC model defined in Annex A §2.'
                ),
            ),
            font=('Segoe UI', 8),
            foreground='gray',
            wraplength=900,
            justify='left',
        ).grid(row=5, column=0, sticky='ew', pady=(8, 4))

        self.refresh_employees(caller='build_employee_tab')

    def _refresh_emp_access_group_options(self):
        """Build / rebuild the multi-select picker for access groups."""
        picker = getattr(self, '_emp_access_group_picker', None)
        if picker is None:
            return
        try:
            for child in picker.winfo_children():
                child.destroy()
        except tk.TclError:
            return
        self._emp_access_group_vars = []
        try:
            groups = list(get_access_groups())
        except Exception:
            groups = []
        if not groups:
            ttk.Label(
                picker,
                text=self.tr(
                    'administration.v2.access_groups.empty',
                    default='No access groups defined yet.',
                ),
                foreground='gray',
            ).grid(row=0, column=0, sticky='w')
            return
        for idx, (gid, name) in enumerate(groups):
            var = tk.BooleanVar(value=False)
            cb = ttk.Checkbutton(picker, text=name, variable=var)
            cb.grid(row=idx // 2, column=idx % 2, sticky='w', padx=(0, 12), pady=2)
            description = _ACCESS_GROUP_DESCRIPTIONS.get(
                name,
                self.tr(
                    'administration.v2.access_groups.tooltip.default',
                    default='Grants additional read access to items tagged for this group.',
                ),
            )
            try:
                from ui_components.design_system import _attach_tooltip
                _attach_tooltip(cb, f'{name} — {description}')
            except Exception:
                pass
            self._emp_access_group_vars.append((gid, name, var, cb))

    def _set_emp_access_group_selection(self, selected_ids):
        selected = set(selected_ids or [])
        for gid, _name, var, _cb in getattr(self, '_emp_access_group_vars', []):
            try:
                var.set(gid in selected)
            except tk.TclError:
                pass

    def _get_emp_access_group_selection(self):
        return [gid for gid, _name, var, _cb in
                getattr(self, '_emp_access_group_vars', []) if var.get()]

    def _show_employees_access_groups_help_popup(self):
        title = self.tr('administration.v2.access_groups.help.title',
                        default=_ACCESS_GROUPS_HELP_DEFAULT_TITLE)
        body = self.tr('administration.v2.access_groups.help.body',
                       default=_ACCESS_GROUPS_HELP_DEFAULT_BODY)
        if hasattr(self, '_show_admin_popup'):
            self._show_admin_popup(title, body)

    def _show_employees_roles_help_popup(self):
        title = self.tr('administration.v2.roles.help.title',
                        default=_ROLES_HELP_DEFAULT_TITLE)
        body = self.tr('administration.v2.roles.help.body',
                       default=_ROLES_HELP_DEFAULT_BODY)
        if hasattr(self, '_show_admin_popup'):
            self._show_admin_popup(title, body)

    def refresh_employees(self, caller='unknown'):
        if not hasattr(self, 'emp_list'):
            return
        print(f"[perf] employees_refresh caller={caller}")
        with timed('employees_total', caller=caller):
            with timed('employees_query'):
                rows = get_all_employees()
            print(f"[perf] employees actors_fetched={len(rows)}")
            if rows:
                print(f"[perf] employees sample_rows={rows[:2]}")
            with timed('employees_tree_clear'):
                for row in self.emp_list.get_children():
                    self.emp_list.delete(row)
            self.emp_data = {}
            pos_set, dept_set, inst_set = set(), set(), set()
            with timed('employees_tree_insert', rows=len(rows)):
                for idx, (eid, nm, ps, dp, ix, role) in enumerate(rows):
                    self.emp_data[str(eid)] = (nm, ps, dp, ix, role)
                    row_tag = 'even' if idx % 2 == 0 else 'odd'
                    self.emp_list.insert('', 'end', iid=str(eid),
                                         values=(eid, nm, ps, dp, ix, role), tags=(row_tag,))
                    if ps:
                        pos_set.add(ps)
                    if dp:
                        dept_set.add(dp)
                    if ix:
                        inst_set.add(ix)
            print(f"[perf] employees tree_rows_inserted={len(rows)}")
            self._apply_table_stripes(self.emp_list)
            self.e_emp_pos['values'] = sorted(pos_set)
            self.e_emp_dept['values'] = sorted(dept_set)
            self.e_emp_inst['values'] = sorted(inst_set)
            if hasattr(self, '_refresh_emp_access_group_options'):
                self._refresh_emp_access_group_options()
            empty_state = getattr(self, 'emp_empty_state', None)
            table_widgets = getattr(self, '_emp_table_widgets', None)
            if empty_state is not None and table_widgets is not None:
                if rows:
                    try:
                        empty_state.grid_remove()
                    except tk.TclError:
                        pass
                    for w in table_widgets:
                        try:
                            w.grid()
                        except tk.TclError:
                            pass
                else:
                    for w in table_widgets:
                        try:
                            w.grid_remove()
                        except tk.TclError:
                            pass
                    try:
                        empty_state.grid()
                    except tk.TclError:
                        pass
            if hasattr(self, 'cb_owner'):
                self.process_field_options = get_process_field_options(db_api)
                owner_labels = [label for _eid, label in self.process_field_options['owners']]
                validator_labels = [label for _eid, label in self.process_field_options['validators']]
                self._process_owner_id_by_label = {label: eid for eid, label in self.process_field_options['owners']}
                self._process_validator_id_by_label = {label: eid for eid, label in self.process_field_options['validators']}
                self.cb_owner['values'] = owner_labels
                self.cb_validator['values'] = validator_labels
            if hasattr(self, 'cb_process_access_group'):
                self.cb_process_access_group['values'] = self.process_field_options['access_groups']
            if hasattr(self, 'cb_process_institution'):
                self.cb_process_institution['values'] = self.process_field_options['institutions']
                self._refresh_process_department_values()

    def on_emp_select(self, _):
        sel = self.emp_list.selection()
        if not sel: return
        nm, ps, dp, ix, role = self.emp_data.get(sel[0], ("", "", "", "", "Viewer"))
        self.e_emp_name.delete(0, tk.END);    self.e_emp_name.insert(0, nm)
        self.e_emp_pos.set(ps);               self.e_emp_dept.set(dp)
        self.e_emp_inst.set(ix)
        self.e_emp_role.set(role)
        gids = get_actor_access_group_ids(int(sel[0]))
        if hasattr(self, '_set_emp_access_group_selection'):
            self._set_emp_access_group_selection(gids)
        self._update_employees_bootstrap_protection(int(sel[0]), nm)

    def _update_employees_bootstrap_protection(self, eid, name):
        """Disable Update/Delete and show banner when the bootstrap admin is selected."""
        is_bootstrap = (eid == INITIAL_ADMIN_ACTOR_ID) or (
            (name or '').strip() == INITIAL_ADMIN_NAME
        )
        banner_text = self.tr(
            'administration.v2.bootstrap_protection_banner',
            default='This is the system bootstrap account and cannot be modified.',
        )
        if hasattr(self, 'employees_bootstrap_banner_var') and hasattr(self, 'employees_bootstrap_banner'):
            if is_bootstrap:
                self.employees_bootstrap_banner_var.set(banner_text)
                try:
                    self.employees_bootstrap_banner.grid()
                except tk.TclError:
                    pass
            else:
                self.employees_bootstrap_banner_var.set('')
                try:
                    self.employees_bootstrap_banner.grid_remove()
                except tk.TclError:
                    pass
        new_state = 'disabled' if is_bootstrap else 'normal'
        for attr in ('emp_btn_update', 'emp_btn_delete'):
            if hasattr(self, attr):
                btn = getattr(self, attr)
                try:
                    btn.configure(state=new_state)
                except tk.TclError:
                    pass

    def _sync_account_choices(self):
        rows = get_all_employees()
        self.current_user_cb['values'] = [f"{r[0]}: {r[1]}" for r in rows]
        current = next((r for r in rows if r[0] == self.current_user_actor_id), None)
        if current:
            self.current_user_var.set(f"{current[0]}: {current[1]}")

    def add_employee(self):
        actor_id, role = get_current_user(self)
        if not self.require_permission(role == 'Admin', self.tr('employees.permission.add', default='Only Admin can add employees.')):
            return
        nm = self.e_emp_name.get().strip()
        if not nm:
            return messagebox.showwarning(
                self.tr('common.dialog.input_title', default='Input'),
                self.tr('employees.validation.name_required', default='Name required'),
            )
        if any(nm.casefold() == row[1].casefold() for row in get_all_employees()):
            return messagebox.showwarning(self.tr('auth.signin'), self.tr('auth.duplicate'))
        eid = insert_employee(nm,
                        self.e_emp_pos.get(),
                        self.e_emp_dept.get(),
                        self.e_emp_inst.get(),
                        self.e_emp_role.get() or 'Viewer',
                        actor_id=self.current_user_actor_id)
        self._save_employee_groups(eid)
        self._sync_account_choices()
        self._mark_ka_selectors_dirty(employees=True, access_groups=True)
        self.refresh_employees()
        self.refresh_institutions()
        self.refresh_reports()
        if hasattr(self, 'audit_tv'):
            self.refresh_audit_filter_options()
            self.refresh_audit_logs(reset=True)

    def update_employee(self):
        actor_id, role = get_current_user(self)
        if not self.require_permission(role == 'Admin', self.tr('employees.permission.update', default='Only Admin can update employees.')):
            return
        sel = self.emp_list.selection()
        if not sel: return
        eid = int(sel[0])
        if eid == INITIAL_ADMIN_ACTOR_ID:
            messagebox.showinfo(
                self.tr('common.dialog.input_title', default='Input'),
                self.tr(
                    'administration.v2.bootstrap_protection_banner',
                    default='This is the system bootstrap account and cannot be modified.',
                ),
            )
            return
        if eid == actor_id and self.e_emp_role.get() != 'Admin':
            return messagebox.showwarning(self.tr('auth.signin'), self.tr('auth.protect'))
        update_employee(eid,
                        self.e_emp_name.get(),
                        self.e_emp_pos.get(),
                        self.e_emp_dept.get(),
                        self.e_emp_inst.get(),
                        self.e_emp_role.get() or 'Viewer',
                        actor_id=self.current_user_actor_id)
        self._save_employee_groups(eid)
        self._sync_account_choices()
        self.refresh_employees()
        self._mark_ka_selectors_dirty(employees=True, access_groups=True)
        self.refresh_institutions()
        self.refresh_reports()
        if hasattr(self, 'audit_tv'):
            self.refresh_audit_filter_options()
            self.refresh_audit_logs(reset=True)

    def _save_employee_groups(self, actor_id):
        if hasattr(self, '_get_emp_access_group_selection'):
            group_ids = self._get_emp_access_group_selection()
        else:
            group_ids = []
        set_actor_access_groups(
            actor_id, group_ids,
            changed_by_actor_id=self.current_user_actor_id,
        )
        self._mark_ka_selectors_dirty(access_groups=True)

    def delete_employee(self):
        actor_id, role = get_current_user(self)
        if not self.require_permission(role == 'Admin', self.tr('employees.permission.delete', default='Only Admin can delete employees.')):
            return
        sel = self.emp_list.selection()
        if not sel: return
        eid = int(sel[0])
        if eid == INITIAL_ADMIN_ACTOR_ID:
            messagebox.showinfo(
                self.tr('common.dialog.input_title', default='Input'),
                self.tr(
                    'administration.v2.bootstrap_protection_banner',
                    default='This is the system bootstrap account and cannot be modified.',
                ),
            )
            return
        if messagebox.askyesno(
            self.tr('common.dialog.confirm_title', default='Confirm'),
            self.tr('employees.confirm.delete', default='Delete employee?'),
        ):
            if eid == actor_id:
                return messagebox.showwarning(self.tr('auth.signin'), self.tr('auth.protect'))
            delete_employee(eid)
            self._sync_account_choices()
            self._mark_ka_selectors_dirty(employees=True, access_groups=True)
            self.refresh_employees()
            self.refresh_institutions()
            self.refresh_reports()
    # ── PROCESS FORM TAB ─────────────────────────────────────────────────────
