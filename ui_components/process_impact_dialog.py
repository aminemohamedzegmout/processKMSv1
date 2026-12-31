"""Assigned impact reviews and an owner's read-only correction inbox."""
import tkinter as tk
from tkinter import messagebox, ttk

from data.process_impact import assess_impact, list_impact_reviews
from governance import get_current_user


def open_impact_reviews(app):
    actor_id, role = get_current_user(app)
    if role not in ('Reviewer', 'Admin', 'Editor'):
        return
    owner = role == 'Editor'
    tr = app.tr
    dialog = tk.Toplevel(app)
    dialog.transient(app)
    title = tr('impact.owner' if owner else 'impact.title')
    dialog.title(title)
    width = min(960, app.winfo_screenwidth()-50)
    dialog.geometry(f"{width}x{min(660, app.winfo_screenheight()-90)}")
    dialog.columnconfigure(0, weight=1)
    dialog.rowconfigure(2, weight=1)
    heading = ttk.Label(dialog, text=title, style='Title.TLabel')
    heading.grid(row=0, column=0, sticky='w', padx=16, pady=(16, 4))
    ttk.Label(dialog, text=tr('impact.owner_hint' if owner else 'impact.hint'),
              wraplength=width-54).grid(row=1, column=0, sticky='ew', padx=16, pady=(0, 8))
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
    controls = ttk.Frame(dialog)
    controls.grid(row=4, column=0, sticky='ew', padx=16)
    completed = tk.BooleanVar(master=dialog)
    if not owner:
        ttk.Checkbutton(controls, text=tr('impact.history'), variable=completed,
                        command=lambda: refresh()).pack(side='left')
    open_button = ttk.Button(controls, text=tr('impact.open'), command=lambda: open_asset())
    open_button.pack(side='right')
    correction_button = ttk.Button(controls, text=tr('impact.open_correction'),
                                   command=lambda: open_asset(correction=True))
    correction_button.pack(side='right', padx=8)
    if not owner:
        ttk.Label(dialog, text=tr('impact.reason')).grid(row=5, column=0, sticky='w', padx=16, pady=(10, 4))
        notes = tk.Text(dialog, height=3, wrap='word')
        notes.grid(row=6, column=0, sticky='ew', padx=16)
    detail_panel = ttk.Frame(dialog)
    detail_panel.grid(row=3, column=0, sticky='ew', padx=16, pady=(4, 8))
    details = tk.Text(detail_panel, height=6, wrap='word', state='disabled', padx=6, pady=4)
    scrollbar = ttk.Scrollbar(detail_panel, orient='vertical', command=details.yview)
    details.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side='right', fill='y')
    details.pack(fill='x', expand=True)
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

    def asset_label(item):
        asset = item['asset']
        if asset.get('deleted'):
            return tr('impact.deleted', id=asset['id'])
        return f"#{asset['id']} · {asset['asset_type']} · {asset['title']} {asset['version']}"

    def select(_event=None):
        item = selected()
        pending = item and item['status'] != 'Reviewed'
        needs_revision = pending and item['status'] == 'Revision required'
        evidence = item and item['correction']
        available = item and not item['asset'].get('deleted')
        open_button.configure(state='normal' if available else 'disabled')
        correction_button.configure(state='normal' if evidence else 'disabled')
        for decision, button in buttons.items():
            enabled = pending and (
                decision == 'Keep historical link'
                or (decision == 'Revision verified' and needs_revision and evidence)
                or (decision == 'Revision required' and not needs_revision)
            )
            button.configure(state='normal' if enabled else 'disabled')
        if not owner:
            notes.configure(state='normal')
            notes.delete('1.0', 'end')
            if not pending:
                notes.configure(state='disabled')
        lines = []
        if item:
            lines.append(asset_label(item))
            if item['request_reason']:
                lines.append(tr('impact.request') + ' · ' + item['request_reason'])
            if item['resolution'] and not needs_revision:
                lines.append(labels[item['resolution']] + ' · ' + (item['reason'] or ''))
            if evidence:
                lines.append(tr('impact.correction', id=evidence['id'], version=evidence['version']))
            elif needs_revision:
                lines.append(tr('impact.waiting' if item['target'] else 'impact.withdrawn'))
            elif item['resolution'] == 'Revision verified':
                lines.append(tr('impact.legacy'))
            if item['reviewed_at']:
                lines.append(item['reviewed_at'])
        details.configure(state='normal')
        details.delete('1.0', 'end')
        details.insert('1.0', '\n'.join(lines) if item else tr('impact.empty'))
        details.configure(state='disabled')

    def refresh():
        rows = list_impact_reviews(actor_id, include_reviewed=completed.get())
        items.clear()
        tree.delete(*tree.get_children())
        for row in rows:
            key = str(row['id'])
            items[key] = row
            old, new = row['source'], row['target']
            tree.insert('', 'end', iid=key, values=(
                asset_label(row),
                f"#{old['id']} · {old['name']} {old['version']}",
                f"#{new['id']} · {new['name']} {new['version']}" if new else tr('status.retired'),
                row['created_at'][:10], labels[row['status']],
            ))
        if items:
            tree.selection_set(next(iter(items)))
        select()
        app._refresh_impact_button()

    def open_asset(correction=False):
        item = selected()
        if not item or actor_id != app.current_user_actor_id:
            dialog.destroy()
            return
        current = next((r for r in list_impact_reviews(actor_id, include_reviewed=completed.get())
                        if r['id'] == item['id']), None)
        if not current or current['asset'].get('deleted') or current['correction'] != item['correction']:
            messagebox.showwarning(title, tr('impact.unavailable'), parent=dialog)
            refresh()
            return
        asset_id = current['correction']['id'] if correction else current['asset_id']
        dialog.destroy()
        app.show_page('Knowledge Assets')
        app.open_knowledge_asset(asset_id)

    def submit(decision):
        item = selected()
        if not item or actor_id != app.current_user_actor_id:
            dialog.destroy()
            return
        reason = notes.get('1.0', 'end').strip()
        if not reason:
            messagebox.showwarning(title, tr('impact.required'), parent=dialog)
            return
        correction = item['correction'] if decision == 'Revision verified' else None
        try:
            assess_impact(item['id'], actor_id, decision, reason,
                          corrected_asset_id=correction['id'] if correction else None)
        except (PermissionError, ValueError):
            messagebox.showwarning(title, tr('impact.unavailable'), parent=dialog)
        refresh()

    buttons = {}
    if not owner:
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
