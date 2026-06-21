"""End-to-end cross-role workflow check.

Editor creates a process draft and submits it -> Reviewer sees it in the
Validation Queue -> Reviewer approves it -> the process becomes Published
-> Admin retires it.
"""
from __future__ import annotations
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import tkinter as tk
from PIL import ImageGrab  # type: ignore

OUT = Path('/tmp/cross_role_screens')
OUT.mkdir(parents=True, exist_ok=True)


def pump(app, secs=0.4):
    end = time.time() + secs
    while time.time() < end:
        try:
            app.update_idletasks()
            app.update()
        except tk.TclError:
            return
        time.sleep(0.02)


def grab(app, name):
    pump(app, 0.2)
    try:
        x, y = app.winfo_rootx(), app.winfo_rooty()
        w, h = app.winfo_width(), app.winfo_height()
        ImageGrab.grab(bbox=(x, y, x + w, y + h)).save(OUT / f'{name}.png')
    except Exception as exc:
        print(f'[grab-err] {name}: {exc!r}')


def switch_actor(app, name):
    cb = app.current_user_cb
    target = next((v for v in cb['values'] if v.endswith(f': {name}')), None)
    assert target, f'{name} not in {list(cb["values"])}'
    app.current_user_var.set(target)
    app._on_current_user_changed()
    pump(app, 0.4)


def install_dialogs(_app):
    import tkinter.messagebox as mb
    import tkinter.filedialog as fd
    import tkinter.simpledialog as sd
    def stub(label, retval):
        def fn(*args, **kwargs):
            print(f'[dialog] {label}: {args[:2]}')
            return retval
        return fn
    mb.showinfo = stub('showinfo', None)
    mb.showwarning = stub('showwarning', None)
    mb.showerror = stub('showerror', None)
    mb.askyesno = stub('askyesno', True)  # confirm yes
    mb.askokcancel = stub('askokcancel', True)
    mb.askquestion = stub('askquestion', 'yes')
    mb.askyesnocancel = stub('askyesnocancel', True)
    fd.askopenfilename = stub('askopen', '')
    fd.asksaveasfilename = stub('asksave', '')
    fd.askdirectory = stub('askdir', '')
    sd.askstring = stub('askstring', None)


def main():
    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')
    from database import insert_employee, ROLES, get_all_employees, get_connection
    existing = {r[1] for r in get_all_employees()}
    for role_key, name in [('ADMIN', 'Test Admin'), ('EDITOR', 'Test Editor'),
                           ('REVIEWER', 'Test Reviewer'), ('VIEWER', 'Test Viewer')]:
        if name not in existing:
            insert_employee(name=name, position='QA', department='QA',
                            institution='Test', role=ROLES[role_key])

    from ui import ProcessKMSApp
    app = ProcessKMSApp()
    app.geometry('1600x1000+0+0')
    pump(app, 1.0)
    install_dialogs(app)

    # Step 1 — Editor creates a new draft process
    switch_actor(app, 'Test Editor')
    app.show_page('Processes')
    pump(app, 0.4)
    # Use the .new() method directly (skips popup menu)
    app.new()
    pump(app, 0.3)
    # Set a name on the new draft
    if hasattr(app, 'name_entry'):
        app.name_entry.delete(0, 'end')
        app.name_entry.insert(0, 'Cross-Role Test Process')
    grab(app, '01_editor_draft_created')

    # Save then attempt to submit for review
    if hasattr(app, 'save_process'):
        try:
            app.save_process()
            print('[ok] save_process')
        except Exception as exc:
            print(f'[err] save_process: {exc!r}')
    pump(app, 0.4)
    grab(app, '02_editor_after_save')

    # Find the process id we just created
    c = get_connection().cursor()
    rows = c.execute(
        "SELECT id, name, status FROM processes WHERE name LIKE 'Cross-Role%' ORDER BY id DESC LIMIT 1"
    ).fetchone()
    print('[db] our process =', rows)
    proc_id = rows[0] if rows else None

    # To submit for review, the process needs a validator and effective date.
    # Pick the first reviewer as validator.
    reviewer_row = c.execute("SELECT id, name FROM actors WHERE role='Reviewer' LIMIT 1").fetchone()
    if proc_id and reviewer_row:
        c.execute(
            """UPDATE processes
                  SET validator_actor_id=?,
                      effective_date='2026-05-01',
                      review_frequency_months=12
                WHERE id=?""",
            (reviewer_row[0], proc_id),
        )
        get_connection().commit()
        print(f'[db] backfilled validator/effective on process {proc_id}')

    # Reload the process so the form picks up the validator
    if proc_id:
        try:
            app.load_process(proc_id)
            pump(app, 0.3)
        except Exception as exc:
            print(f'[err] load_process: {exc!r}')
    grab(app, '03_editor_ready_to_submit')

    if hasattr(app, 'submit_for_review'):
        try:
            app.submit_for_review()
            print('[ok] submit_for_review')
        except Exception as exc:
            print(f'[err] submit_for_review: {exc!r}')
    pump(app, 0.5)
    grab(app, '04_editor_after_submit')

    # Step 2 — Reviewer opens the validation queue
    switch_actor(app, 'Test Reviewer')
    app.show_page('Review & Approve')
    pump(app, 0.5)
    grab(app, '05_reviewer_queue')

    # Try to find process status now
    print('[db] our process status now =',
          c.execute("SELECT id, name, status FROM processes WHERE id=?", (proc_id,)).fetchone())

    # Try to approve & publish via direct DB operation simulating reviewer click
    # We'd ideally select the row in the treeview and click 'Approve Publish'.
    if proc_id and hasattr(app, '_governance_approve_publish_for'):
        try:
            app._governance_approve_publish_for('process', proc_id)
            print('[ok] approve_publish')
        except Exception as exc:
            print(f'[err] approve_publish: {exc!r}')
    elif proc_id:
        # Fallback to direct service call.
        try:
            from services.governance_service import approve_publish_process
            approve_publish_process(proc_id, app.current_user_actor_id)
            print('[ok] approve_publish_process direct')
        except Exception as exc:
            print(f'[err] approve_publish_process direct: {exc!r}')
    pump(app, 0.4)
    grab(app, '06_reviewer_after_approve')

    print('[db] final process status =',
          c.execute("SELECT id, name, status FROM processes WHERE id=?", (proc_id,)).fetchone())

    # Step 3 — Admin retires it
    switch_actor(app, 'Test Admin')
    app.show_page('Processes')
    pump(app, 0.5)
    if proc_id:
        try:
            app.load_process(proc_id)
            pump(app, 0.3)
        except Exception:
            pass
    grab(app, '07_admin_loaded_published')
    if hasattr(app, 'retire_process'):
        try:
            app.retire_process()
            print('[ok] retire_process')
        except Exception as exc:
            print(f'[err] retire_process: {exc!r}')
    pump(app, 0.5)
    grab(app, '08_admin_after_retire')

    print('[db] final final status =',
          c.execute("SELECT id, name, status FROM processes WHERE id=?", (proc_id,)).fetchone())

    app.destroy()
    print('[done] screens ->', OUT)


if __name__ == '__main__':
    raise SystemExit(main())
