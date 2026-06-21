#!/usr/bin/env python3
"""Capture My Tasks page screenshots in all 4 roles."""
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

OUT_DIR = os.path.join(SCRIPT_DIR, 'docs', 'my_tasks_screenshots')
os.makedirs(OUT_DIR, exist_ok=True)


def _grab(window, path):
    window.update_idletasks()
    window.update()
    x = window.winfo_rootx()
    y = window.winfo_rooty()
    w = window.winfo_width()
    h = window.winfo_height()
    try:
        import pyscreenshot as ImageGrab
    except Exception:
        from PIL import ImageGrab
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    img.save(path)
    print(f'wrote {path} ({w}x{h})')


def _settle(app, repeats=8):
    for _ in range(repeats):
        app.update_idletasks()
        app.update()
        time.sleep(0.05)


def main():
    from ui import ProcessKMSApp
    from database import normalize_role, get_all_employees, ROLES

    app = ProcessKMSApp()
    app.geometry('1800x900')
    _settle(app)

    rows = get_all_employees()
    actor_by_role = {}
    for r in rows:
        role = normalize_role(r[5])
        actor_by_role.setdefault(role, r)

    for role_key in ('ADMIN', 'EDITOR', 'REVIEWER', 'VIEWER'):
        role = ROLES[role_key]
        actor = actor_by_role.get(role)
        if actor is None:
            print(f'No actor for {role}, skipping')
            continue
        app.current_user_var.set(f"{actor[0]}: {actor[1]}")
        app._on_current_user_changed()
        _settle(app)
        try:
            app.show_page('My Tasks')
        except Exception as exc:
            print(f'show_page("My Tasks") failed for {role}: {exc}')
            continue
        _settle(app, repeats=10)
        slug = role.lower()
        _grab(app, os.path.join(OUT_DIR, f'my_tasks_{slug}.png'))
        # For Admin, also screenshot the Snapshot tab (typically has data)
        if role == ROLES['ADMIN']:
            tab_id = app._my_work_tab_ids.get('global_snapshot')
            if tab_id is not None:
                app.my_work_notebook.select(tab_id)
                _settle(app, repeats=8)
                _grab(app, os.path.join(OUT_DIR, f'my_tasks_{slug}_snapshot.png'))

    app.destroy()


if __name__ == '__main__':
    main()
