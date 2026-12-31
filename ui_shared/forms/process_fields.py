import tkinter as tk
from tkinter import ttk

from database import get_all_departments, get_all_institutions, get_departments_by_institution
from data.repositories.task_repo import get_access_groups, get_all_employees
from policy.rbac import CLASSIFICATIONS
from ui_shared.forms.choices import choice_combo, governance_labels


DEFAULT_REVIEW_FREQ_OPTIONS = ['1', '3', '6', '12']


def widget_exists(widget):
    return bool(widget) and hasattr(widget, 'winfo_exists') and int(widget.winfo_exists()) == 1


def get_process_field_options(db):
    get_institutions = getattr(db, 'get_all_institutions', get_all_institutions)
    get_departments = getattr(db, 'get_all_departments', get_all_departments)
    get_departments_for_inst = getattr(db, 'get_departments_by_institution', get_departments_by_institution)
    get_groups = getattr(db, 'get_access_groups', get_access_groups)
    get_employees = getattr(db, 'get_all_employees', get_all_employees)

    institutions = list(get_institutions())
    departments_all = list(get_departments())
    departments_by_institution = {inst: list(get_departments_for_inst(inst)) for inst in institutions}

    access_groups = list(get_groups())
    owners = [(eid, name) for eid, name, *_ in get_employees()]
    validators = list(owners)

    return {
        'institutions': institutions,
        'departments_by_institution': departments_by_institution,
        'departments_all': departments_all,
        'classifications': list(CLASSIFICATIONS),
        'access_groups': [name for _gid, name in access_groups],
        'owners': owners,
        'validators': validators,
        'review_freq_options': list(DEFAULT_REVIEW_FREQ_OPTIONS),
    }


def bind_institution_department(inst_combo, dept_combo, options):
    def _apply_department_values():
        if not widget_exists(inst_combo) or not widget_exists(dept_combo):
            return
        try:
            inst = (inst_combo.get() or '').strip()
        except tk.TclError:
            return
        values = options['departments_by_institution'].get(inst, options['departments_all']) if inst else options['departments_all']
        dept_combo['values'] = values
        try:
            current = (dept_combo.get() or '').strip()
        except tk.TclError:
            return
        if current and current not in values:
            dept_combo.set('')

    inst_combo.bind('<<ComboboxSelected>>', lambda _event: _apply_department_values(), add='+')
    _apply_department_values()
    return _apply_department_values


def _make_field_label(parent, t, label_key, default_label, help_handler, help_field_key):
    """Create a label cell that bundles the field label and an optional [?] help icon.

    Returns the wrapper frame so the caller can grid it.
    """
    cell = ttk.Frame(parent)
    cell.grid_columnconfigure(0, weight=0)
    cell.grid_columnconfigure(1, weight=0)
    ttk.Label(cell, text=t(label_key, default=default_label)).grid(row=0, column=0, sticky='e')
    if help_handler is not None and help_field_key:
        try:
            btn = ttk.Button(
                cell,
                text=t('process.help.icon', default='?'),
                width=2,
                style='Secondary.TButton',
                command=lambda k=help_field_key: help_handler(k),
            )
            btn.grid(row=0, column=1, sticky='w', padx=(4, 0))
        except tk.TclError:
            pass
    return cell


def _maybe_subheader(parent, t, row, label_key, default_label, use_subgroups):
    """Render a small section sub-header spanning the field area."""
    if not use_subgroups:
        return row
    header = ttk.Label(
        parent,
        text=t(label_key, default=default_label),
        style='Subhead.TLabel',
        anchor='w',
    )
    try:
        header.configure(font=('Segoe UI', 9, 'bold'))
    except tk.TclError:
        pass
    header.grid(row=row, column=0, columnspan=3, sticky='ew', padx=(10, 10), pady=(10, 2))
    sep = ttk.Separator(parent, orient='horizontal')
    sep.grid(row=row + 1, column=0, columnspan=3, sticky='ew', padx=(10, 10), pady=(0, 4))
    return row + 2


def build_process_governance_fields(parent, options, initial_values, callbacks):
    t = callbacks.get('tr') or (lambda key, default=None, **_kwargs: default or key)
    include_status = callbacks.get('include_status', True)
    include_version = callbacks.get('include_version', True)
    help_handler = callbacks.get('help_handler')
    use_subgroups = bool(callbacks.get('use_subgroups'))

    def _label_cell(row_index, label_key, default_label, help_field_key=None, sticky='e', pady=6, top_pad=False):
        cell = _make_field_label(parent, t, label_key, default_label, help_handler, help_field_key)
        cell.grid(row=row_index, column=0, sticky=sticky, padx=(10, 8), pady=((10, 6) if top_pad else pady))

    handles = {}
    row = 0

    if include_status:
        _label_cell(row, 'process.field.status', 'Status:', top_pad=True)
        status_var = tk.StringVar(value=initial_values.get('status', 'Draft'))
        status_combo = choice_combo(parent, status_var, governance_labels(initial_values.get('status_values', []), t))
        status_combo.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=(10, 6))
        if callbacks.get('on_status_change'):
            status_combo.bind('<<ComboboxSelected>>', callbacks['on_status_change'])
        handles['status_var'] = status_var
        handles['status_combo'] = status_combo
        row += 1

    if include_version:
        _label_cell(row, 'process.field.version', 'Version:')
        version_var = tk.StringVar(value=initial_values.get('version', 'v1.0'))
        version_entry = ttk.Entry(parent, textvariable=version_var, state=initial_values.get('version_state', 'readonly'))
        version_entry.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
        handles['version_var'] = version_var
        handles['version_entry'] = version_entry
        row += 1

    # Group A — Ownership
    row = _maybe_subheader(parent, t, row, 'process.v2.section.ownership', 'Ownership', use_subgroups)

    owner_var = tk.StringVar(value=initial_values.get('owner', ''))
    owner_id_var = tk.IntVar(value=initial_values.get('owner_actor_id') or 0)
    validator_var = tk.StringVar(value=initial_values.get('validator', ''))
    validator_id_var = tk.IntVar(value=initial_values.get('validator_actor_id') or 0)

    _label_cell(row, 'process.field.owner', 'Owner:', help_field_key='owner')
    owner_combo = ttk.Combobox(parent, textvariable=owner_var, values=[label for _oid, label in options['owners']], state='readonly')
    owner_combo.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    owner_indicator = tk.Label(parent, text='', anchor='w')
    owner_indicator.grid(row=row, column=2, sticky='w', padx=(0, 10), pady=6)
    row += 1

    _label_cell(row, 'process.field.validator', 'Validator:', help_field_key='validator')
    validator_combo = ttk.Combobox(parent, textvariable=validator_var, values=[label for _vid, label in options['validators']], state='readonly')
    validator_combo.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    validator_indicator = tk.Label(parent, text='', anchor='w')
    validator_indicator.grid(row=row, column=2, sticky='w', padx=(0, 10), pady=6)
    row += 1

    # Group B — Schedule
    row = _maybe_subheader(parent, t, row, 'process.v2.section.schedule', 'Schedule', use_subgroups)

    _label_cell(row, 'process.field.effective_date', 'Effective Date (YYYY-MM-DD):', help_field_key='effective_date')
    effective_date_var = tk.StringVar(value=initial_values.get('effective_date', ''))
    effective_wrap = ttk.Frame(parent)
    effective_wrap.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    effective_wrap.grid_columnconfigure(0, weight=1)
    effective_entry = callbacks['create_date_input'](effective_wrap, effective_date_var, width=18)
    effective_entry.grid(row=0, column=0, sticky='ew')
    effective_btn = ttk.Button(effective_wrap, text='📅', width=3, style='Secondary.TButton', command=callbacks['open_effective_picker'])
    effective_btn.grid(row=0, column=1, padx=(6, 0))
    effective_indicator = tk.Label(parent, text='', anchor='w')
    effective_indicator.grid(row=row, column=2, sticky='w', padx=(0, 10), pady=6)
    row += 1

    _label_cell(row, 'process.field.review_frequency', 'Review Frequency (months):', help_field_key='review_frequency')
    review_freq_var = tk.StringVar(value=str(initial_values.get('review_frequency_months', '')))
    review_freq = ttk.Combobox(parent, textvariable=review_freq_var, values=options['review_freq_options'])
    review_freq.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    if callbacks.get('on_review_freq_change'):
        review_freq.bind('<KeyRelease>', callbacks['on_review_freq_change'])
        review_freq.bind('<FocusOut>', callbacks['on_review_freq_change'])
    row += 1

    _label_cell(row, 'process.field.next_review_date', 'Next Review Date:')
    next_review_var = tk.StringVar(value=initial_values.get('next_review_date', ''))
    next_review_date = ttk.Entry(parent, textvariable=next_review_var, state='readonly')
    next_review_date.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    row += 1

    # Group C — Visibility
    row = _maybe_subheader(parent, t, row, 'process.v2.section.visibility', 'Visibility', use_subgroups)

    _label_cell(row, 'process.field.classification', 'Classification:', help_field_key='classification')
    classification_var = tk.StringVar(value=initial_values.get('classification', 'Internal'))
    classification_combo = choice_combo(parent, classification_var, governance_labels(options['classifications'], t))
    classification_combo.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    row += 1

    _label_cell(row, 'process.field.access_group', 'Access Group:', help_field_key='access_group')
    access_group_var = tk.StringVar(value=initial_values.get('access_group', ''))
    access_group_combo = ttk.Combobox(parent, textvariable=access_group_var, values=options['access_groups'])
    access_group_combo.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    row += 1

    _label_cell(row, 'process.field.institution', 'Institution:')
    institution_var = tk.StringVar(value=initial_values.get('institution', ''))
    institution_combo = ttk.Combobox(parent, textvariable=institution_var, values=options['institutions'], state='readonly')
    institution_combo.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=6)
    row += 1

    _label_cell(row, 'process.field.department', 'Department:')
    department_var = tk.StringVar(value=initial_values.get('department', ''))
    department_combo = ttk.Combobox(parent, textvariable=department_var, state='readonly')
    department_combo.grid(row=row, column=1, sticky='ew', padx=(0, 10), pady=(6, 10))
    row += 1

    publish_ready_lbl = tk.Label(parent, textvariable=initial_values.get('publish_ready_var'), anchor='w', font=('Segoe UI', 9, 'bold'))
    publish_ready_lbl.grid(row=row, column=1, sticky='w', padx=(0, 10), pady=(0, 10))

    apply_departments = bind_institution_department(institution_combo, department_combo, options)
    if callbacks.get('on_institution_change'):
        institution_combo.bind('<<ComboboxSelected>>', callbacks['on_institution_change'], add='+')

    if callbacks.get('on_owner_change'):
        owner_combo.bind('<<ComboboxSelected>>', callbacks['on_owner_change'])
    if callbacks.get('on_validator_change'):
        validator_combo.bind('<<ComboboxSelected>>', callbacks['on_validator_change'])

    handles.update({
        'owner_combo': owner_combo,
        'owner_var': owner_var,
        'owner_id_var': owner_id_var,
        'owner_indicator': owner_indicator,
        'validator_combo': validator_combo,
        'validator_var': validator_var,
        'validator_id_var': validator_id_var,
        'validator_indicator': validator_indicator,
        'effective_date': effective_entry,
        'effective_date_var': effective_date_var,
        'effective_indicator': effective_indicator,
        'effective_button': effective_btn,
        'review_freq': review_freq,
        'review_freq_var': review_freq_var,
        'next_review_date': next_review_date,
        'next_review_var': next_review_var,
        'classification_combo': classification_combo,
        'classification_var': classification_var,
        'access_group_combo': access_group_combo,
        'access_group_var': access_group_var,
        'institution_combo': institution_combo,
        'institution_var': institution_var,
        'department_combo': department_combo,
        'department_var': department_var,
        'publish_ready_label': publish_ready_lbl,
        'apply_department_values': apply_departments,
    })
    return handles
