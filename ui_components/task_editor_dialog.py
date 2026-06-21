import tkinter as tk
from tkinter import ttk, messagebox


def open_task_editor(
    parent,
    *,
    mode='add',
    initial_task=None,
    actor_options=None,
    classification_options=None,
    access_group_options=None,
    category_options=None,
    defaults=None,
    on_save=None,
    tr=None,
):
    """Open shared Add/Edit Task dialog and emit normalized task dict via on_save."""
    t = tr or (lambda key, default=None, **_kwargs: default or key)
    initial_task = dict(initial_task or {})
    defaults = dict(defaults or {})
    actor_options = list(actor_options or [])
    classification_options = list(classification_options or ['Internal'])
    access_group_options = list(access_group_options or [''])
    category_options = dict(category_options or {
        'Event': ['Start', 'Intermediate', 'End'],
        'Task': ['User Task', 'Service Task', 'Script Task'],
        'Gateway': ['Exclusive', 'Parallel', 'Inclusive'],
    })

    actor_name_by_id = {aid: label for aid, label in actor_options}
    actor_id_by_name = {label: aid for aid, label in actor_options}

    category_default = defaults.get('category') or next(iter(category_options.keys()), 'Task')
    subtype_default = defaults.get('subtype') or (category_options.get(category_default) or [''])[0]

    draft = {
        'actor_id': initial_task.get('actor_id', defaults.get('actor_id')),
        'actor_name': initial_task.get('actor_name', defaults.get('actor_name', '')),
        'category': initial_task.get('category', category_default),
        'subtype': initial_task.get('subtype', subtype_default),
        'classification': initial_task.get('classification', defaults.get('classification') or 'Internal'),
        'access_group': initial_task.get('access_group', defaults.get('access_group') or ''),
        'label': initial_task.get('label', defaults.get('label') or ''),
    }

    if not draft['actor_name'] and draft['actor_id'] in actor_name_by_id:
        draft['actor_name'] = actor_name_by_id[draft['actor_id']]

    dlg = tk.Toplevel(parent)
    dlg.title(
        t('task_editor.title.edit', default='Edit Task')
        if mode == 'edit'
        else t('task_editor.title.add', default='Add Task')
    )
    dlg.grab_set()

    actor_names = [label for _aid, label in actor_options]
    actor_var = tk.StringVar(value=draft['actor_name'])
    category_var = tk.StringVar(value=draft['category'])
    subtype_var = tk.StringVar(value=draft['subtype'])
    classification_var = tk.StringVar(value=draft['classification'])
    access_group_var = tk.StringVar(value=draft['access_group'])
    label_var = tk.StringVar(value=draft['label'])

    ttk.Label(dlg, text=t('task_editor.field.employee', default='Employee:')).grid(row=0, column=0, sticky='e', padx=12, pady=8)
    cb_actor = ttk.Combobox(dlg, textvariable=actor_var, values=actor_names)
    cb_actor.grid(row=0, column=1, padx=12, pady=8)

    ttk.Label(dlg, text=t('task_editor.field.category', default='Category:')).grid(row=1, column=0, sticky='e', padx=12, pady=8)
    cb_category = ttk.Combobox(dlg, textvariable=category_var, values=list(category_options.keys()), state='readonly')
    cb_category.grid(row=1, column=1, padx=12, pady=8)

    ttk.Label(dlg, text=t('task_editor.field.subtype', default='Subtype:')).grid(row=2, column=0, sticky='e', padx=12, pady=8)
    cb_subtype = ttk.Combobox(dlg, textvariable=subtype_var, state='readonly')
    cb_subtype.grid(row=2, column=1, padx=12, pady=8)

    ttk.Label(dlg, text=t('task_editor.field.classification', default='Classification:')).grid(row=3, column=0, sticky='e', padx=12, pady=8)
    cb_class = ttk.Combobox(dlg, textvariable=classification_var, values=classification_options, state='readonly')
    cb_class.grid(row=3, column=1, padx=12, pady=8)

    ttk.Label(dlg, text=t('task_editor.field.access_group', default='Access Group:')).grid(row=4, column=0, sticky='e', padx=12, pady=8)
    cb_group = ttk.Combobox(dlg, textvariable=access_group_var, values=access_group_options, state='readonly')
    cb_group.grid(row=4, column=1, padx=12, pady=8)

    ttk.Label(dlg, text=t('task_editor.field.label', default='Label:')).grid(row=5, column=0, sticky='e', padx=12, pady=8)
    ttk.Entry(dlg, textvariable=label_var).grid(row=5, column=1, padx=12, pady=8)

    def _sync_subtypes(_evt=None):
        category = category_var.get().strip() or category_default
        subtypes = category_options.get(category) or []
        cb_subtype['values'] = subtypes
        current = subtype_var.get().strip()
        if current not in subtypes:
            subtype_var.set(subtypes[0] if subtypes else '')

    def _save():
        label = label_var.get().strip()
        if not label:
            messagebox.showwarning(
                t('common.dialog.validation_title', default='Validation'),
                t('task_editor.validation.label_required', default='Task label is required.'),
            )
            return
        classification = classification_var.get().strip() or defaults.get('classification') or 'Internal'
        access_group = access_group_var.get().strip()
        if classification in ('Confidential', 'Restricted') and access_group in ('', 'None'):
            messagebox.showwarning(
                t('common.dialog.validation_title', default='Validation'),
                t('task_editor.validation.access_group_required', default='Access group is required for Confidential/Restricted.'),
            )
            return
        actor_name = actor_var.get().strip()
        task = {
            'actor_id': actor_id_by_name.get(actor_name),
            'actor_name': actor_name,
            'category': category_var.get().strip() or category_default,
            'subtype': subtype_var.get().strip() or subtype_default,
            'classification': classification,
            'access_group': access_group,
            'label': label,
        }
        if on_save is not None:
            on_save(task)
        dlg.destroy()

    cb_category.bind('<<ComboboxSelected>>', _sync_subtypes)
    _sync_subtypes()

    buttons = ttk.Frame(dlg)
    buttons.grid(row=6, column=0, columnspan=2, pady=8)
    ttk.Button(buttons, text=t('common.action.save', default='Save'), command=_save).pack(side=tk.LEFT, padx=6)
    ttk.Button(buttons, text=t('common.action.cancel', default='Cancel'), command=dlg.destroy).pack(side=tk.LEFT, padx=6)
