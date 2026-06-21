import tkinter as tk
from datetime import datetime

import services.database_compat as db_api
from tkinter import ttk, messagebox

from services.database_compat import (
    ROLES,
    clone_process_with_tasks,
    compute_next_review_date,
    get_access_groups,
    get_all_employees,
    get_connection,
    get_process_by_id,
    insert_process,
    insert_task,
    normalize_role,
    rewrite_process_tasks,
    update_process,
    update_process_status,
)
from data.repositories.activity_repo import log_audit
from governance import can_submit_for_review, get_current_user
from ui_shared.forms.process_fields import bind_institution_department, build_process_governance_fields, get_process_field_options
from policy.rbac import CLASSIFICATIONS
from ui_shared.shared_ui import render_prereq_summary, set_indicator as set_prereq_indicator, set_tooltip
from ui_components.task_editor_dialog import open_task_editor
from services.workflows.process_wizard import process_wizard_auto_number, process_wizard_quality_report

PADX, PADY = 12, 8

DEFAULT_PROCESS_CATEGORIES = [
    'HR', 'Finance', 'IT', 'Operations', 'Compliance',
    'Quality', 'Procurement', 'Customer Service', 'Legal', 'Communications',
]


class ProcessWizardSectionMixin:
    def _process_wizard_blank_draft(self):
        return {
            'name': '',
            'description': '',
            'institution': '',
            'department': '',
            'category': '',
            'classification': 'Internal',
            'access_group': 'None',
            'owner': '',
            'owner_actor_id': None,
            'validator': '',
            'validator_actor_id': None,
            'effective_date': '',
            'review_frequency_months': '',
            'next_review_date': '',
            'tasks': [],
        }

    def _build_process_wizard_tab(self, frm):
        self.process_wizard_draft = self._process_wizard_blank_draft()
        self._process_wizard_current_step = 1
        self._process_wizard_dirty = False
        self.process_wizard_steps = [
            self.tr('wizard.step.1', default='1) Basics'),
            self.tr('wizard.step.2', default='2) Governance'),
            self.tr('wizard.step.3', default='3) Tasks'),
            self.tr('wizard.step.4', default='4) Quality checks'),
            self.tr('wizard.step.5', default='5) Review & confirm'),
        ]
        intro_lines = [
            self.tr('wizard.v2.process.intro.line1',
                    default='This wizard helps you define a business process in 5 steps.'),
            self.tr('wizard.v2.process.intro.line2',
                    default='⏱ Estimated time: 10-15 minutes'),
            self.tr('wizard.v2.process.intro.line3',
                    default='💾 You can save a draft and finish later anytime.'),
        ]
        shell = self._build_wizard_shell(
            frm,
            self.tr('wizard.process.title', default='Process Wizard'),
            self.process_wizard_steps,
            self._process_wizard_back,
            self._process_wizard_next,
            self._process_wizard_save_draft,
            lambda: self._process_wizard_save_draft(submit=True),
            self._process_wizard_cancel,
            intro_lines=intro_lines,
            total_steps=5,
        )
        self.process_wizard_step_rows = shell['step_rows']
        self.process_wizard_progress_bar = shell['progress_bar']
        self.process_wizard_progress_caption_var = shell['progress_caption_var']
        self.process_wizard_total_steps = shell['total_steps']
        self.process_wizard_heading_var = shell['heading_var']
        self.process_wizard_content = shell['content_scroll']
        self.process_wizard_content_host = self.process_wizard_content.content
        self.process_wizard_error_var = shell['error_var']
        self.process_wizard_btn_back = shell['btn_back']
        self.process_wizard_btn_next = shell['btn_next']
        self.process_wizard_btn_save = shell['btn_save']
        self.process_wizard_btn_submit = shell['btn_submit']
        self.process_wizard_btn_cancel = shell['btn_cancel']
        # Keyboard shortcut bindings (PART 7) — handlers live on the capture mixin.
        try:
            top = frm.winfo_toplevel()
            top.bind('<Control-s>', self._wizard_keyboard_save, add='+')
            top.bind('<Control-S>', self._wizard_keyboard_save, add='+')
            top.bind('<Return>', self._wizard_keyboard_next, add='+')
        except Exception:
            pass
        self._refresh_process_wizard_ui()

    def _refresh_process_wizard_ui(self):
        if not hasattr(self, 'process_wizard_content'):
            return
        self.process_wizard_heading_var.set(self._process_wizard_step_heading(self._process_wizard_current_step))
        self._wizard_update_step_progress(
            self.process_wizard_step_rows,
            self.process_wizard_total_steps,
            self.process_wizard_progress_bar,
            self.process_wizard_progress_caption_var,
            self._process_wizard_current_step,
        )
        self._process_wizard_render_step()
        self.process_wizard_btn_back.configure(state='normal' if self._process_wizard_current_step > 1 else 'disabled')
        # PART 7: Disable Next when current step is incomplete; tooltip explains.
        next_ok, next_reason = self._process_wizard_step_complete()
        if self._process_wizard_current_step >= 5:
            self.process_wizard_btn_next.configure(state='disabled')
            set_tooltip(self.process_wizard_btn_next,
                        self.tr('wizard.v2.tooltip.next_last_step',
                                default='You are on the last step. Use Save & Submit.'))
        elif not next_ok:
            self.process_wizard_btn_next.configure(state='disabled')
            set_tooltip(self.process_wizard_btn_next,
                        next_reason or self.tr('wizard.v2.tooltip.next_disabled',
                                               default='Fill required fields to continue.'))
        else:
            self.process_wizard_btn_next.configure(state='normal')
            set_tooltip(self.process_wizard_btn_next,
                        self.tr('wizard.v2.tooltip.next', default='Go to the next step.'))
        role = self._current_user_role()
        can_edit = role in (ROLES['ADMIN'], ROLES['EDITOR'])
        msg = '' if can_edit else self.tr('wizard.error.view_only', default='View-only. Ask Admin for edit access.')
        self.process_wizard_btn_save.configure(state='normal' if can_edit else 'disabled')
        can_submit = self._process_wizard_can_submit()[0]
        self.process_wizard_btn_submit.configure(state='normal' if (can_edit and can_submit) else 'disabled')
        if not can_edit:
            self.process_wizard_error_var.set(msg)

    def _mark_process_wizard_dirty(self):
        self._process_wizard_dirty = True

    def _process_wizard_step_complete(self):
        d = getattr(self, 'process_wizard_draft', None) or {}
        step = self._process_wizard_current_step
        if step == 1:
            name = (getattr(self, 'pw_name', None).get().strip()
                    if hasattr(self, 'pw_name') else d.get('name', ''))
            desc = (getattr(self, 'pw_desc', None).get().strip()
                    if hasattr(self, 'pw_desc') else d.get('description', ''))
            if not name or not desc:
                return False, self.tr('wizard.v2.tooltip.next_disabled',
                                       default='Fill required fields to continue.')
        return True, ''

    def _process_wizard_remembered_categories(self):
        """Pre-defined + persisted categories for the smart category combobox (PART 5)."""
        try:
            persisted = list(self.settings.get('process_wizard_categories', []) or [])
        except Exception:
            persisted = []
        seen, merged = set(), []
        for value in DEFAULT_PROCESS_CATEGORIES + persisted:
            v = (value or '').strip()
            if v and v not in seen:
                merged.append(v)
                seen.add(v)
        return merged

    def _process_wizard_remember_category(self, value):
        v = (value or '').strip()
        if not v:
            return
        try:
            stored = list(self.settings.get('process_wizard_categories', []) or [])
        except Exception:
            stored = []
        if v in DEFAULT_PROCESS_CATEGORIES or v in stored:
            return
        stored.append(v)
        try:
            self._set_setting('process_wizard_categories', stored)
        except Exception:
            pass

    def _process_wizard_actor_values(self):
        rows = get_all_employees()
        actor_ids = [eid for eid, _name, *_ in rows]
        actor_labels = [f'{eid}: {name}' for eid, name, *_ in rows]
        institutions = get_process_field_options(db_api)['institutions']
        return actor_ids, actor_labels, institutions

    def _process_wizard_sync_actor_selection(self, field):
        draft = self.process_wizard_draft
        if field == 'owner':
            if not hasattr(self, 'pw_owner'):
                return
            label = self.pw_owner.get().strip()
            draft['owner'] = label
            draft['owner_actor_id'] = getattr(self, 'pw_owner_id_map', {}).get(label)
        elif field == 'validator':
            if not hasattr(self, 'pw_validator'):
                return
            label = self.pw_validator.get().strip()
            draft['validator'] = label
            draft['validator_actor_id'] = getattr(self, 'pw_validator_id_map', {}).get(label)

    def _process_wizard_on_institution_change(self, _event=None):
        if not hasattr(self, 'pw_inst'):
            return
        self.process_wizard_draft['institution'] = self.pw_inst.get().strip()
        self._process_wizard_refresh_department_options()

    def _process_wizard_refresh_department_options(self):
        if hasattr(self, '_process_wizard_apply_department_values'):
            self._process_wizard_apply_department_values()


    def _process_wizard_render_step(self):
        host = self.process_wizard_content_host
        for child in host.winfo_children():
            self._safe_destroy_widget(child)
        host.grid_columnconfigure(0, weight=1)
        d = self.process_wizard_draft
        step = self._process_wizard_current_step

        if step == 1:
            host.grid_columnconfigure(1, weight=1)
            # Required-field note (PART 6)
            self._wizard_required_field_note(host).grid(row=0, column=0, columnspan=3, sticky='w', pady=(0, 8))
            self.pw_name = tk.StringVar(value=d.get('name', ''))
            self.pw_desc = tk.StringVar(value=d.get('description', ''))
            self.pw_category = tk.StringVar(value=d.get('category', ''))
            self.pw_name.trace_add('write', lambda *_: self._mark_process_wizard_dirty())
            self.pw_desc.trace_add('write', lambda *_: self._mark_process_wizard_dirty())
            self.pw_category.trace_add('write', lambda *_: self._mark_process_wizard_dirty())

            self._wizard_field_label(
                host,
                self.tr('wizard.v2.process.field.name', default='Process Name'),
                help_key='wizard.v2.help.process.name',
                help_default="A clear, action-oriented name (e.g., 'Employee Onboarding', not 'New Process 1')",
                required=True,
            ).grid(row=1, column=0, sticky='e', padx=(0, 8), pady=4)
            self.pw_name_entry = ttk.Entry(host, textvariable=self.pw_name, width=50)
            self.pw_name_entry.grid(row=1, column=1, sticky='w', pady=4)

            self._wizard_field_label(
                host,
                self.tr('wizard.v2.process.field.description', default='Description/purpose'),
                help_key='wizard.v2.help.process.description',
                help_default='What this process accomplishes and why it exists. 2-3 sentences usually enough.',
                required=True,
            ).grid(row=2, column=0, sticky='ne', padx=(0, 8), pady=4)
            ttk.Entry(host, textvariable=self.pw_desc, width=60).grid(row=2, column=1, sticky='w', pady=4)

            self._wizard_field_label(
                host,
                self.tr('wizard.field.category', default='Process Category'),
                help_key='wizard.v2.help.process.category',
                help_default='Functional area or domain. Examples: HR, Finance, IT, Operations, Compliance.',
            ).grid(row=3, column=0, sticky='e', padx=(0, 8), pady=4)
            # PART 5: Smart input — predefined + remembered values, free typing.
            category_combo = ttk.Combobox(
                host,
                textvariable=self.pw_category,
                width=30,
                values=self._process_wizard_remembered_categories(),
            )
            category_combo.grid(row=3, column=1, sticky='w', pady=4)
            self.pw_category_combo = category_combo

        elif step == 2:
            options = get_process_field_options(db_api)
            self.pw_owner_id_map = {label: eid for eid, label in options['owners']}
            self.pw_validator_id_map = {label: eid for eid, label in options['validators']}
            governance_handles = build_process_governance_fields(
                host,
                options,
                {
                    'owner': d.get('owner', ''),
                    'owner_actor_id': d.get('owner_actor_id'),
                    'validator': d.get('validator', ''),
                    'validator_actor_id': d.get('validator_actor_id'),
                    'effective_date': d.get('effective_date', ''),
                    'review_frequency_months': d.get('review_frequency_months', ''),
                    'next_review_date': d.get('next_review_date', ''),
                    'institution': d.get('institution', ''),
                    'department': d.get('department', ''),
                    'classification': d.get('classification', 'Internal'),
                    'access_group': '' if d.get('access_group') == 'None' else d.get('access_group', ''),
                    'publish_ready_var': tk.StringVar(value=''),
                },
                {
                    'include_status': False,
                    'include_version': False,
                    'create_date_input': self._create_date_input,
                    'open_effective_picker': self.open_process_wizard_effective_date_picker,
                    'on_review_freq_change': lambda _e: self._process_wizard_calc_next_review(),
                    'on_owner_change': lambda _e: self._process_wizard_on_prereq_field_change('owner'),
                    'on_validator_change': lambda _e: self._process_wizard_on_prereq_field_change('validator'),
                    'on_institution_change': lambda _e: self._process_wizard_on_institution_change(),
                    'tr': self.tr,
                },
            )
            self.pw_classification = governance_handles['classification_var']
            self.pw_access_group = governance_handles['access_group_var']
            if not self.pw_access_group.get().strip():
                self.pw_access_group.set('None')
            self.pw_owner = governance_handles['owner_var']
            self.pw_validator = governance_handles['validator_var']
            self.pw_effective = governance_handles['effective_date_var']
            self.pw_freq = governance_handles['review_freq_var']
            self.pw_next = governance_handles['next_review_var']
            self.pw_inst = governance_handles['institution_var']
            self.pw_dept = governance_handles['department_var']
            self.pw_inst_cb = governance_handles['institution_combo']
            self.pw_dept_cb = governance_handles['department_combo']
            self._process_wizard_apply_department_values = governance_handles['apply_department_values']
            self.pw_owner_cb = governance_handles['owner_combo']
            self.pw_validator_cb = governance_handles['validator_combo']
            self.pw_effective_entry = governance_handles['effective_date']
            self.pw_effective_btn = governance_handles['effective_button']
            self.pw_owner_indicator = governance_handles['owner_indicator']
            self.pw_validator_indicator = governance_handles['validator_indicator']
            self.pw_effective_indicator = governance_handles['effective_indicator']
            self.pw_prereq_summary = tk.Label(host, text='', anchor='w')
            self.pw_prereq_summary.grid(row=11, column=1, sticky='w', pady=(8, 0))
            self.pw_effective.trace_add('write', lambda *_: self._process_wizard_on_prereq_field_change('effective'))
            for var in (self.pw_classification, self.pw_access_group, self.pw_owner, self.pw_validator,
                        self.pw_effective, self.pw_freq, self.pw_next, self.pw_inst, self.pw_dept):
                try:
                    var.trace_add('write', lambda *_: self._mark_process_wizard_dirty())
                except Exception:
                    pass
            self._process_wizard_sync_actor_selection('owner')
            self._process_wizard_sync_actor_selection('validator')
            self._process_wizard_calc_next_review()

        elif step == 3:
            cols = ('employee', 'category', 'subtype', 'classification', 'group', 'label')
            self.pw_tasks_tv = ttk.Treeview(host, columns=cols, show='headings', height=12)
            col_meta = [
                ('employee', self.tr('wizard.task.col.employee', default='Employee'), 160),
                ('category', self.tr('wizard.task.col.category', default='Category'), 120),
                ('subtype', self.tr('wizard.task.col.subtype', default='Subtype'), 120),
                ('classification', self.tr('wizard.task.col.classification', default='Classification'), 130),
                ('group', self.tr('wizard.task.col.group', default='Group'), 120),
                ('label', self.tr('wizard.task.col.label', default='Label'), 240),
            ]
            for key, heading, width in col_meta:
                self.pw_tasks_tv.heading(key, text=heading)
                self.pw_tasks_tv.column(key, width=width, anchor='w', stretch=(key == 'label'))
            self.pw_tasks_tv.grid(row=0, column=0, columnspan=3, sticky='nsew')
            host.grid_rowconfigure(0, weight=1)
            host.grid_columnconfigure(0, weight=1)
            for idx, task in enumerate(d.get('tasks', []), start=1):
                self.pw_tasks_tv.insert('', 'end', iid=str(idx-1), values=(task.get('actor_name',''), task.get('category','Task'), task.get('subtype','User Task'), task.get('classification',''), task.get('access_group',''), task.get('label','')))
            actions = ttk.Frame(host)
            actions.grid(row=1, column=0, columnspan=3, sticky='w', pady=(8, 0))
            for idx, (text, cmd) in enumerate((
                (self.tr('wizard.btn.add_task', default='Add Task'), lambda: self._process_wizard_edit_task()),
                (self.tr('wizard.btn.edit_task', default='Edit Task'), lambda: self._process_wizard_edit_task(edit=True)),
                (self.tr('wizard.btn.remove', default='Remove'), self._process_wizard_remove_task),
                (self.tr('wizard.btn.move_up', default='Move Up'), lambda: self._process_wizard_move_task(-1)),
                (self.tr('wizard.btn.move_down', default='Move Down'), lambda: self._process_wizard_move_task(1)),
                (self.tr('wizard.btn.add_skeleton', default='Add Start/End skeleton'), self._process_wizard_add_skeleton),
                (self.tr('wizard.btn.auto_number', default='Auto-number steps'), self._process_wizard_auto_number_tasks),
            )):
                ttk.Button(actions, text=text, command=cmd).grid(row=0, column=idx, padx=(0, 6))

        elif step == 4:
            report = process_wizard_quality_report(d)
            txt = tk.Text(host, height=14, width=90)
            txt.grid(row=0, column=0, sticky='nsew')
            host.grid_rowconfigure(0, weight=1)
            lines = []
            lines.append(self.tr('wizard.quality.tasks_count_fmt', default='Tasks count: {count}', count=report['task_count']))
            lines.append(
                self.tr('wizard.quality.start_present.yes', default='Start event present: Yes')
                if report['start_present']
                else self.tr('wizard.quality.start_present.no', default='Start event present: No (warning)')
            )
            lines.append(
                self.tr('wizard.quality.end_present.yes', default='End event present: Yes')
                if report['end_present']
                else self.tr('wizard.quality.end_present.no', default='End event present: No (warning)')
            )
            lines.append(self.tr('wizard.quality.handoffs_fmt', default='Predicted handoffs: {count}', count=report['handoffs_count']))
            for warning in report['warnings']:
                lines.append(f"• {warning}")
            txt.insert('1.0', '\n'.join(lines))
            txt.configure(state='disabled')

        else:
            self._process_wizard_render_review_step(host)

    def _process_wizard_render_review_step(self, parent):
        """PART 8 — comprehensive read-only preview for Process Wizard."""
        self._process_wizard_sync_current_step()
        d = self.process_wizard_draft
        report = process_wizard_quality_report(d)
        dash = '—'

        ttk.Label(
            parent,
            text=self.tr('wizard.v2.review.intro',
                         default='Review your entries below. Click Back to change a step.'),
            justify='left',
        ).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 8))

        sections = [
            (self.tr('wizard.v2.process.review.section.basics', default='Basics'), [
                (self.tr('wizard.v2.process.review.field.name', default='Name'), d.get('name') or dash),
                (self.tr('wizard.v2.process.review.field.description', default='Description'), d.get('description') or dash),
                (self.tr('wizard.v2.process.review.field.category', default='Category'), d.get('category') or dash),
            ]),
            (self.tr('wizard.v2.process.review.section.classification', default='Classification & access'), [
                (self.tr('wizard.v2.process.review.field.classification', default='Classification'), d.get('classification') or dash),
                (self.tr('wizard.v2.process.review.field.access_group', default='Access group'), d.get('access_group') or dash),
            ]),
            (self.tr('wizard.v2.process.review.section.governance', default='Governance'), [
                (self.tr('wizard.v2.process.review.field.owner', default='Owner'), d.get('owner') or dash),
                (self.tr('wizard.v2.process.review.field.validator', default='Validator'), d.get('validator') or dash),
                (self.tr('wizard.v2.process.review.field.institution', default='Institution'), d.get('institution') or dash),
                (self.tr('wizard.v2.process.review.field.department', default='Department'), d.get('department') or dash),
                (self.tr('wizard.v2.process.review.field.effective_date', default='Effective date'), d.get('effective_date') or dash),
                (self.tr('wizard.v2.process.review.field.review_freq', default='Review frequency (months)'), d.get('review_frequency_months') or dash),
                (self.tr('wizard.v2.process.review.field.next_review', default='Next review date'), d.get('next_review_date') or dash),
            ]),
            (self.tr('wizard.v2.process.review.section.tasks', default='Tasks & quality'), [
                (self.tr('wizard.v2.process.review.field.task_count', default='Tasks count'), str(report['task_count'])),
                (self.tr('wizard.v2.process.review.field.start_event', default='Start event present'),
                 self.tr('wizard.v2.review.yes', default='Yes') if report['start_present'] else self.tr('wizard.v2.review.no', default='No')),
                (self.tr('wizard.v2.process.review.field.end_event', default='End event present'),
                 self.tr('wizard.v2.review.yes', default='Yes') if report['end_present'] else self.tr('wizard.v2.review.no', default='No')),
                (self.tr('wizard.v2.process.review.field.handoffs', default='Predicted handoffs'), str(report['handoffs_count'])),
            ]),
        ]

        row_idx = 1
        for title, rows in sections:
            section = ttk.Frame(parent, style='Card.TFrame', padding=10)
            section.grid(row=row_idx, column=0, columnspan=2, sticky='ew', pady=(0, 8))
            section.grid_columnconfigure(1, weight=1)
            ttk.Label(section, text=title, font=('TkDefaultFont', 10, 'bold')).grid(row=0, column=0, columnspan=2, sticky='w', pady=(0, 4))
            for r, (label, value) in enumerate(rows, start=1):
                missing = value in (dash, '', 'None')
                marker = '⚠ ' if missing else ''
                fg = '#b54708' if missing else '#0f172a'
                ttk.Label(section, text=f'{label}:').grid(row=r, column=0, sticky='ne', padx=(0, 8), pady=2)
                tk.Label(section, text=f'{marker}{value}',
                         background='#fff7ed' if missing else '#ffffff',
                         foreground=fg, anchor='w', justify='left',
                         wraplength=560).grid(row=r, column=1, sticky='ew', pady=2)
            row_idx += 1

        if report.get('warnings'):
            warn = ttk.Frame(parent, style='Card.TFrame', padding=10)
            warn.grid(row=row_idx, column=0, columnspan=2, sticky='ew', pady=(0, 8))
            tk.Label(warn,
                     text=self.tr('wizard.v2.process.review.warnings_title',
                                   default='Quality warnings:'),
                     foreground='#b54708', anchor='w').pack(anchor='w')
            for warning in report['warnings']:
                tk.Label(warn, text=f'• {warning}', anchor='w', justify='left',
                         wraplength=560, foreground='#b54708').pack(anchor='w')
            row_idx += 1

        actions = ttk.Frame(parent)
        actions.grid(row=row_idx, column=0, columnspan=2, sticky='w', pady=(4, 0))
        btn_save = ttk.Button(actions,
                              text=self.tr('wizard.v2.review.btn.save_draft', default='Save as Draft'),
                              command=self._process_wizard_save_draft)
        btn_save.grid(row=0, column=0, padx=(0, 8))
        set_tooltip(btn_save, self.tr('wizard.v2.tooltip.save_draft',
                                       default='Save your progress and close. You can resume from My Tasks.'))
        btn_submit = ttk.Button(actions,
                                text=self.tr('wizard.v2.review.btn.submit', default='Submit for Review'),
                                command=lambda: self._process_wizard_save_draft(submit=True))
        btn_submit.grid(row=0, column=1)
        set_tooltip(btn_submit, self.tr('wizard.v2.tooltip.save_submit',
                                         default='Save and submit for review. Editors will not be able to edit during review.'))
        can_submit = self._process_wizard_can_submit()[0]
        if not can_submit:
            btn_submit.configure(state='disabled')

    def _process_wizard_sync_current_step(self):
        if not hasattr(self, 'process_wizard_draft'):
            return
        d = self.process_wizard_draft
        step = self._process_wizard_current_step
        if step == 1:
            d['name'] = self.pw_name.get().strip()
            d['description'] = self.pw_desc.get().strip()
            d['category'] = self.pw_category.get().strip()
        elif step == 2:
            d['classification'] = self.pw_classification.get().strip() or 'Internal'
            d['access_group'] = self.pw_access_group.get().strip() or 'None'
            d['owner'] = self.pw_owner.get().strip()
            d['validator'] = self.pw_validator.get().strip()
            self._process_wizard_sync_actor_selection('owner')
            self._process_wizard_sync_actor_selection('validator')
            d['effective_date'] = self.pw_effective.get().strip()
            d['review_frequency_months'] = self.pw_freq.get().strip()
            d['next_review_date'] = self.pw_next.get().strip()
            d['institution'] = self.pw_inst.get().strip()
            d['department'] = self.pw_dept.get().strip()

    def _process_wizard_validate_current_step(self):
        self._process_wizard_sync_current_step()
        d = self.process_wizard_draft
        self.process_wizard_error_var.set('')
        if self._process_wizard_current_step == 1:
            if not d.get('name'):
                self.process_wizard_error_var.set(self.tr('wizard.error.name_required', default='Process Name is required.'))
                return False
            if not d.get('description'):
                self.process_wizard_error_var.set(self.tr('wizard.error.description_required', default='Description/purpose is required.'))
                return False
        return True

    def _process_wizard_next(self):
        if not self._process_wizard_validate_current_step():
            return
        self._process_wizard_current_step = min(5, self._process_wizard_current_step + 1)
        self._refresh_process_wizard_ui()

    def _process_wizard_back(self):
        self._process_wizard_sync_current_step()
        self._process_wizard_current_step = max(1, self._process_wizard_current_step - 1)
        self._refresh_process_wizard_ui()

    def _process_wizard_cancel(self):
        self.process_wizard_draft = self._process_wizard_blank_draft()
        self._process_wizard_current_step = 1
        self._process_wizard_dirty = False
        self.process_wizard_error_var.set(self.tr('wizard.error.canceled', default='Wizard canceled. No data saved.'))
        self._refresh_process_wizard_ui()

    def _process_wizard_missing_publish_fields(self):
        d = self.process_wizard_draft
        eff = (d.get('effective_date') or '').strip()
        owner_id = d.get('owner_actor_id')
        validator_id = d.get('validator_actor_id')
        missing = []
        if owner_id is None:
            missing.append(self.tr('shared_ui.prereq.owner', default='Owner'))
        if validator_id is None:
            missing.append(self.tr('shared_ui.prereq.validator', default='Validator'))
        try:
            datetime.strptime(eff, '%Y-%m-%d')
        except Exception:
            missing.append(self.tr('shared_ui.prereq.effective_date', default='Effective Date'))
        return missing

    def _process_wizard_update_prereq_indicators(self):
        if not all(hasattr(self, n) for n in ('pw_owner_indicator', 'pw_validator_indicator', 'pw_effective_indicator', 'pw_prereq_summary')):
            return
        palette = self._form_palette()
        missing = self._process_wizard_missing_publish_fields()
        owner_label = self.tr('shared_ui.prereq.owner', default='Owner')
        validator_label = self.tr('shared_ui.prereq.validator', default='Validator')
        effective_label = self.tr('shared_ui.prereq.effective_date', default='Effective Date')
        set_prereq_indicator(self.pw_owner_indicator, ok=owner_label not in missing, theme=palette)
        set_prereq_indicator(self.pw_validator_indicator, ok=validator_label not in missing, theme=palette)
        set_prereq_indicator(self.pw_effective_indicator, ok=effective_label not in missing, theme=palette)
        render_prereq_summary(self.pw_prereq_summary, sorted(missing), theme=palette)
        can_submit = self._process_wizard_can_submit()[0]
        can_edit = self._current_user_role() in (ROLES['ADMIN'], ROLES['EDITOR'])
        if hasattr(self, 'process_wizard_btn_submit'):
            self.process_wizard_btn_submit.configure(state='normal' if (can_edit and can_submit) else 'disabled')

    def _process_wizard_on_prereq_field_change(self, field):
        if field in ('owner', 'validator'):
            self._process_wizard_sync_actor_selection(field)
        if hasattr(self, 'pw_effective'):
            self.process_wizard_draft['effective_date'] = self.pw_effective.get().strip()
        self._process_wizard_calc_next_review()

    def _process_wizard_calc_next_review(self):
        if hasattr(self, 'pw_effective'):
            self.process_wizard_draft['effective_date'] = self.pw_effective.get().strip()
        if hasattr(self, 'pw_freq'):
            self.process_wizard_draft['review_frequency_months'] = self.pw_freq.get().strip()
        eff = (self.process_wizard_draft.get('effective_date') or '').strip() or None
        raw_freq = (self.process_wizard_draft.get('review_frequency_months') or '').strip()
        freq = int(raw_freq) if raw_freq.isdigit() else None
        next_dt = compute_next_review_date(eff, freq)
        if hasattr(self, 'pw_next'):
            self.pw_next.set(next_dt or '')
        self.process_wizard_draft['next_review_date'] = next_dt or ''
        self._process_wizard_update_prereq_indicators()

    def _process_wizard_task_defaults(self):
        d = self.process_wizard_draft
        return {
            'actor_id': None,
            'actor_name': '',
            'label': '',
            'category': 'Task',
            'subtype': 'User Task',
            'classification': d.get('classification') or 'Internal',
            'access_group': d.get('access_group') or '',
        }

    def _process_wizard_edit_task(self, edit=False):
        d = self.process_wizard_draft
        idx = None
        if edit and hasattr(self, 'pw_tasks_tv'):
            sel = self.pw_tasks_tv.selection()
            if not sel:
                return
            idx = int(sel[0])
        task = (d['tasks'][idx].copy() if idx is not None else self._process_wizard_task_defaults())

        def _on_save(saved_task):
            normalized = self._process_wizard_task_defaults()
            normalized.update(saved_task)
            if idx is None:
                d['tasks'].append(normalized)
            else:
                d['tasks'][idx] = normalized
            self._refresh_process_wizard_ui()

        open_task_editor(
            self,
            mode='edit' if edit else 'add',
            initial_task=task,
            actor_options=self._task_editor_actor_options(),
            classification_options=CLASSIFICATIONS,
            access_group_options=[''] + [name for _gid, name in get_access_groups()],
            category_options=self.subtypes,
            defaults=self._task_editor_defaults(
                d.get('classification') or 'Internal',
                d.get('access_group') if d.get('access_group') != 'None' else '',
            ),
            on_save=_on_save,
            tr=self.tr,
        )

    def _process_wizard_remove_task(self):
        if not hasattr(self, 'pw_tasks_tv'):
            return
        sel = self.pw_tasks_tv.selection()
        if not sel:
            return
        del self.process_wizard_draft['tasks'][int(sel[0])]
        self._refresh_process_wizard_ui()

    def _process_wizard_move_task(self, direction):
        if not hasattr(self, 'pw_tasks_tv'):
            return
        sel = self.pw_tasks_tv.selection()
        if not sel:
            return
        idx = int(sel[0])
        nxt = idx + direction
        tasks = self.process_wizard_draft['tasks']
        if nxt < 0 or nxt >= len(tasks):
            return
        tasks[idx], tasks[nxt] = tasks[nxt], tasks[idx]
        self._refresh_process_wizard_ui()

    def _process_wizard_add_skeleton(self):
        tasks = self.process_wizard_draft['tasks']
        defaults = self._process_wizard_task_defaults()
        tasks.insert(0, dict(defaults, label='Start', category='Event', subtype='Start'))
        tasks.append(dict(defaults, label='End', category='Event', subtype='End'))
        self._refresh_process_wizard_ui()

    def _process_wizard_auto_number_tasks(self):
        self.process_wizard_draft['tasks'] = process_wizard_auto_number(self.process_wizard_draft.get('tasks', []))
        self._refresh_process_wizard_ui()

    def _process_wizard_can_submit(self):
        d = getattr(self, 'process_wizard_draft', self._process_wizard_blank_draft())
        probe = {'status': 'Draft', 'classification': d.get('classification') or 'Internal', 'access_group_id': None}
        if d.get('classification') in ('Confidential', 'Restricted') and d.get('access_group') in ('', 'None'):
            return False, self.tr('wizard.submit.access_group_required', default='Access group is required for Confidential/Restricted.')
        report = process_wizard_quality_report(d)
        prereq_missing = self._process_wizard_missing_publish_fields()
        if prereq_missing:
            return False, self.tr('wizard.submit.prereq_missing_fmt', default='Publish prerequisites: missing {fields}', fields=', '.join(prereq_missing))
        if report['critical']:
            return False, '; '.join(report['critical'])
        allowed = can_submit_for_review(probe, self.current_user_actor_id, self._current_user_role())
        if allowed:
            return True, self.tr('wizard.submit.allowed', default='Allowed: wizard submit checks passed.')
        return False, self.tr('wizard.submit.requires_role', default='Requires Editor/Admin role and Draft status.')

    def _process_wizard_open_process_form(self, pid):
        self.show_model('Process Form')
        self.refresh_list(caller='process_wizard_save')
        if hasattr(self, 'lst') and self.lst.exists(str(pid)):
            self.lst.selection_set(str(pid))
            self.lst.see(str(pid))
            self.load_process_details(pid)

    def _process_wizard_save_draft(self, submit=False):
        role = self._current_user_role()
        if role == ROLES['VIEWER']:
            self.process_wizard_error_var.set(self.tr('wizard.error.view_only_short', default='View-only. Ask Admin for edit.'))
            return
        if not self._process_wizard_validate_current_step():
            return
        self._process_wizard_sync_current_step()
        d = self.process_wizard_draft
        report = process_wizard_quality_report(d)
        if d.get('classification') in ('Confidential', 'Restricted') and d.get('access_group') in ('', 'None'):
            self.process_wizard_error_var.set(self.tr('wizard.error.access_group_required', default='Access group is required for Confidential/Restricted.'))
            return
        if report['critical']:
            self.process_wizard_error_var.set('; '.join(report['critical']))
            return
        owner_actor_id = d.get('owner_actor_id')
        validator_actor_id = d.get('validator_actor_id')
        group_id_by_name = {name: gid for gid, name in get_access_groups()}
        access_group_id = group_id_by_name.get(d.get('access_group')) if d.get('access_group') not in ('', 'None') else None
        freq = int(d.get('review_frequency_months')) if str(d.get('review_frequency_months', '')).isdigit() else None

        pid = insert_process(
            d.get('name') or 'Untitled process',
            d.get('description') or '',
            actor_id=self.current_user_actor_id,
            context='Process Wizard',
            status='Draft',
            version='v1.0',
            classification=d.get('classification') or 'Internal',
            owner_actor_id=owner_actor_id,
            validator_actor_id=validator_actor_id,
            effective_date=d.get('effective_date') or None,
            review_frequency_months=freq,
            next_review_date=d.get('next_review_date') or None,
            institution=d.get('institution') or None,
            department=d.get('department') or None,
            access_group_id=access_group_id,
        )
        for task in d.get('tasks', []):
            aid = task.get('actor_id')
            if aid is None and task.get('actor_name'):
                try:
                    aid = int(str(task['actor_name']).split(':', 1)[0])
                except Exception:
                    aid = None
            if aid is None:
                continue
            task_access_group_id = access_group_id if task.get('access_group') in ('', 'None') else group_id_by_name.get(task.get('access_group'))
            insert_task(
                pid,
                aid,
                task.get('category') or 'Task',
                task.get('subtype') or 'User Task',
                task.get('label') or '',
                classification=task.get('classification') or (d.get('classification') or 'Internal'),
                access_group_id=task_access_group_id,
                actor_id=self.current_user_actor_id,
                context='Process Wizard',
            )
        log_audit(self.current_user_actor_id, 'CREATE', 'process', pid, None, get_process_by_id(pid), context='Process Wizard', notes=f'wizard_saved_tasks={len(d.get("tasks", []))};handoffs={report["handoffs_count"]}')

        # PART 5: persist new categories so they appear in future combobox lists.
        if d.get('category'):
            self._process_wizard_remember_category(d.get('category'))

        if submit:
            allowed, reason = self._process_wizard_can_submit()
            if allowed:
                update_process_status(pid, 'Under Review', actor_id=self.current_user_actor_id, context='Process Wizard')
                log_audit(self.current_user_actor_id, 'STATUS_CHANGE', 'process', pid, None, {'status': 'Under Review'}, context='Process Wizard', notes='SUBMIT_REVIEW')
            else:
                self.process_wizard_error_var.set(reason)

        self.process_wizard_draft = self._process_wizard_blank_draft()
        self._process_wizard_current_step = 1
        self._process_wizard_dirty = False
        self._process_wizard_open_process_form(pid)
        if submit:
            self.action_help_var.set(self.tr('wizard.status.under_review_locked', default='Under Review — locked'))
        self._refresh_process_wizard_ui()

    # ── GOVERNANCE PAGE ─────────────────────────────────────────────────────









    # ── INTERACTIONS TAB ──────────────────────────────────────────────────────



    # ── INSTITUTION TAB ───────────────────────────────────────────────────────



    # —— DEPARTMENT MAP TAB ——


    # ── SYSTEM MAP TAB ─────────────────────────────────────────────────────────


    # ── INSIGHTS TAB ─────────────────────────────────────────────────────────








    # ── DASHBOARD TAB ─────────────────────────────────────────────────────────

















    # ── ANALYSIS TAB ──────────────────────────────────────────────────────────


















    # ── SEARCH TAB ────────────────────────────────────────────────────────────







