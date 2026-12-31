"""Assigned cross-procedure impact reviews. A decision never edits a linked asset."""
import tkinter as tk
from tkinter import messagebox, ttk

from data.process_impact import assess_impact, list_impact_reviews
from governance import get_current_user


def open_impact_reviews(app):
    actor_id, role = get_current_user(app)
    if role not in ('Reviewer', 'Admin'):
        return
    tr = app.tr
    dialog = tk.Toplevel(app)
    dialog.transient(app)
    dialog.title(tr('impact.title'))
    dialog.geometry(f"{min(960, app.winfo_screenwidth()-50)}x{min(620, app.winfo_screenheight()-90)}")
    dialog.columnconfigure(0, weight=1)
    dialog.rowconfigure(2, weight=1)
    heading = ttk.Label(dialog, text=tr('impact.title'), style='Title.TLabel')
    heading.grid(row=0, column=0, sticky='w', padx=16, pady=(16, 4))
    ttk.Label(dialog, text=tr('impact.hint'), wraplength=735).grid(
        row=1, column=0, sticky='ew', padx=16, pady=(0, 8))
    panel = ttk.Frame(dialog)
    panel.grid(row=2, column=0, sticky='nsew', padx=16)
    panel.columnconfigure(0, weight=1)
    panel.rowconfigure(0, weight=1)
    fields = (('asset', 215), ('source', 170), ('target', 170), ('created', 110), ('state', 150))
    tree = ttk.Treeview(panel, columns=tuple(k for k, _ in fields),
                        show='headings', selectmode='browse', height=6)
    for key, width in fields:
        tree.heading(key, text=tr('impact.' + key))
        tree.column(key, width=width, minwidth=60)
    scroll = ttk.Scrollbar(panel, orient='vertical', command=tree.yview)
    tree.config(yscrollcommand=scroll.set)
    tree.grid(row=0, column=0, sticky='nsew')
    scroll.grid(row=0, column=1, sticky='ns')
    details = ttk.Label(dialog, wraplength=785, justify='left')
    details.grid(row=3, column=0, sticky='ew', padx=16, pady=(4, 8))
    controls = ttk.Frame(dialog)
    controls.grid(row=4, column=0, sticky='ew', padx=16)
    completed = tk.BooleanVar(master=dialog)
    ttk.Checkbutton(controls, text=tr('impact.history'), variable=completed,
                    command=lambda: refresh()).pack(side='left')
    open_button = ttk.Button(controls, text=tr('impact.open'), command=lambda: open_asset())
    open_button.pack(side='right')
    ttk.Label(dialog, text=tr('impact.reason')).grid(row=5, column=0, sticky='w', padx=16, pady=(10, 4))
    notes = tk.Text(dialog, height=3, wrap='word')
    notes.grid(row=6, column=0, sticky='ew', padx=16)
    bar = ttk.Frame(dialog)
    bar.grid(row=7, column=0, sticky='ew', padx=16, pady=16)
    items = {}
    labels = {
        'Pending': tr('impact.pending'), 'Revision required': tr('impact.revise'),
        'Reviewed': tr('impact.reviewed'), 'Keep historical link': tr('impact.keep'),
        'Revision verified': tr('impact.done'),
    }

    def selected():
        selection = tree.selection()
        return items.get(selection[0]) if selection else None

    def select(_event=None):
        item = selected()
        pending = item and item['status'] != 'Reviewed'
        needs_revision = pending and item['status'] == 'Revision required'
        open_button.configure(state='normal' if item else 'disabled')
        for decision, button in buttons.items():
            enabled = pending and (
                decision == 'Keep historical link'
                or (decision == 'Revision verified' and needs_revision)
                or (decision == 'Revision required' and not needs_revision)
            )
            button.configure(state='normal' if enabled else 'disabled')
        notes.configure(state='normal')
        notes.delete('1.0', 'end')
        if not pending:
            notes.configure(state='disabled')
        if item:
            previous = labels.get(item['resolution'], '')
            reason = item['reason'] or ''
            details.configure(text='  ·  '.join(filter(None, (
                f"#{item['asset_id']}  {item['asset']['title']}",
                previous, reason, item['reviewed_at'],
            ))))
        else:
            details.configure(text=tr('impact.empty'))

    def refresh():
        rows = list_impact_reviews(actor_id, include_reviewed=completed.get())
        items.clear()
        tree.delete(*tree.get_children())
        for row in rows:
            key = str(row['id'])
            items[key] = row
            asset, old, new = row['asset'], row['source'], row['target']
            tree.insert('', 'end', iid=key, values=(
                f"#{asset['id']} · {asset['asset_type']} · {asset['title']} {asset['version']}",
                f"#{old['id']} · {old['name']} {old['version']}",
                f"#{new['id']} · {new['name']} {new['version']}" if new else tr('status.retired'),
                row['created_at'][:10], labels[row['status']],
            ))
        if items:
            tree.selection_set(next(iter(items)))
        select()
        app._refresh_impact_button()

    def open_asset():
        item = selected()
        if item and actor_id == app.current_user_actor_id:
            dialog.destroy()
            app.show_page('Knowledge Assets')
            app.open_knowledge_asset(item['asset_id'])

    def submit(decision):
        item = selected()
        if not item or actor_id != app.current_user_actor_id:
            dialog.destroy()
            return
        reason = notes.get('1.0', 'end').strip()
        if not reason:
            messagebox.showwarning(tr('impact.title'), tr('impact.required'), parent=dialog)
            return
        try:
            assess_impact(item['id'], actor_id, decision, reason)
        except (PermissionError, ValueError):
            messagebox.showwarning(tr('impact.title'), tr('impact.unavailable'), parent=dialog)
        refresh()

    buttons = {}
    for decision in ('Keep historical link', 'Revision required', 'Revision verified'):
        btn = ttk.Button(bar, text=labels[decision], command=lambda d=decision: submit(d))
        btn.pack(side='left', padx=(0, 6))
        buttons[decision] = btn
    ttk.Button(bar, text=tr('impact.close'), command=dialog.destroy).pack(side='right')
    tree.bind('<<TreeviewSelect>>', select)
    dialog.bind('<Escape>', lambda _: dialog.destroy())
    refresh()
    dialog.grab_set()
    return dialog
