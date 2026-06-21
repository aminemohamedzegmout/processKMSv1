"""Drive the app under Xvfb to screenshot Administration help popups + features.

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/admin_help_screenshots.py [--out DIR --tag TAG --lang en|fr]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _settle(app, ticks=8, dt=0.1):
    for _ in range(ticks):
        app.update_idletasks()
        app.update()
        time.sleep(dt)


def _grab(app, path: Path):
    app.update_idletasks()
    app.update()
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    w = app.winfo_width()
    h = app.winfo_height()
    bbox = (x, y, x + w, y + h)
    try:
        import pyscreenshot as ImageGrab
    except Exception:
        from PIL import ImageGrab  # type: ignore
    img = ImageGrab.grab(bbox=bbox)
    img.save(path)
    print(f'[shot] {path}')


def _close_popups(app):
    import tkinter as tk
    try:
        for child in list(app.winfo_children()):
            if isinstance(child, tk.Toplevel):
                try:
                    child.destroy()
                except Exception:
                    pass
    except Exception:
        pass


def _seed_audit_log_demo_rows():
    """Insert representative audit-log rows so screenshots show the new behavior."""
    try:
        from database import get_connection
    except Exception as exc:
        print(f'[seed] db import failed: {exc!r}')
        return
    conn = get_connection()
    c = conn.cursor()
    rows = [
        ('2026-05-02T09:30:08', 'Initial Admin', 'CREATE', 'knowledge_asset', 101,
         json.dumps({'event_type': 'CREATE', 'from_status': '', 'to_status': 'Draft'})),
        ('2026-05-02T10:15:42', 'Initial Admin', 'STATUS', 'knowledge_asset', 101,
         json.dumps({'event_type': 'Status Change', 'from_status': 'Draft', 'to_status': 'Submitted'})),
        ('2026-05-03T08:05:11', 'Initial Admin', 'ITEM_EVENT', 'km_feedback_promotion', 42,
         json.dumps({'event_type': 'Promotion Decision', 'from_status': 'Pending', 'to_status': 'Incorporated'})),
        ('2026-05-03T13:45:00', 'Initial Admin', 'CREATE', 'km_feedback_entry', 88,
         'New feedback submitted by Alice'),
        ('2026-05-04T09:01:22', 'Initial Admin', 'CREATE', 'km_recognition_entry', 12,
         'Issued kudos to Bob for documentation excellence'),
        ('2026-05-04T11:33:55', 'Initial Admin', 'DISPOSE', 'knowledge_asset', 55,
         'Disposed: Replaced by new SOP'),
    ]
    for ts, actor, action, et, eid, notes in rows:
        try:
            c.execute(
                'INSERT INTO audit_log(ts, actor_id, actor_name, action, entity_type, entity_id, notes) '
                'VALUES (?,?,?,?,?,?,?)',
                (ts, 1, actor, action, et, eid, notes),
            )
        except Exception as exc:
            print(f'[seed] insert failed for {et}: {exc!r}')
    conn.commit()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/tmp/admin_help')
    parser.add_argument('--tag', default='after')
    parser.add_argument('--lang', default='en')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    _seed_audit_log_demo_rows()

    from ui import ProcessKMSApp
    app = ProcessKMSApp()
    app.geometry('1400x900+0+0')
    if args.lang and hasattr(app, 'set_language'):
        try:
            app.set_language(args.lang)
        except Exception:
            try:
                app.localizer.set_language(args.lang)
            except Exception:
                pass
    _settle(app, ticks=6, dt=0.15)

    app.show_admin('Audit Log')
    _settle(app, ticks=10, dt=0.15)

    suffix = args.lang

    # 1. Page-level "?" popup
    try:
        app._show_admin_help_popup()
        _settle(app, ticks=6, dt=0.15)
        _grab(app, out / f'{args.tag}_{suffix}_01_page_help.png')
    except Exception as exc:
        print(f'[shot] page popup failed: {exc!r}')
    _close_popups(app)
    _settle(app, ticks=4, dt=0.1)

    # 2. Tab-level help popups
    tab_specs = [
        ('audit_log', '02_tab_audit_log'),
        ('settings', '03_tab_settings'),
        ('disposal', '04_tab_disposal'),
        ('security', '05_tab_security'),
        ('employees', '06_tab_employees'),
    ]
    for slug, name in tab_specs:
        try:
            app._show_admin_tab_help_popup(slug)
            _settle(app, ticks=6, dt=0.15)
            _grab(app, out / f'{args.tag}_{suffix}_{name}.png')
        except Exception as exc:
            print(f'[shot] tab popup {slug} failed: {exc!r}')
        _close_popups(app)
        _settle(app, ticks=4, dt=0.1)

    # 3. Notes column "?" popup
    try:
        app._show_admin_tab_help_popup('notes_column')
        _settle(app, ticks=6, dt=0.15)
        _grab(app, out / f'{args.tag}_{suffix}_07_notes_column_help.png')
    except Exception as exc:
        print(f'[shot] notes column popup failed: {exc!r}')
    _close_popups(app)
    _settle(app, ticks=4, dt=0.1)

    # 4. Audit log tab — Entity Type + Timestamp + formatted Notes
    try:
        app.show_admin('Audit Log')
        _settle(app, ticks=8, dt=0.1)
        _grab(app, out / f'{args.tag}_{suffix}_08_audit_log_tab.png')
    except Exception as exc:
        print(f'[shot] audit_log tab failed: {exc!r}')

    # 5. View Details dialog on a JSON-Notes row (only EN run does the full UX)
    if args.lang == 'en':
        try:
            tv = app.audit_tv
            target_iid = None
            for iid in tv.get_children():
                row = app._audit_rows_by_iid.get(iid) or {}
                notes = (row.get('notes') or '').strip()
                if notes.startswith('{') and 'event_type' in notes:
                    target_iid = iid
                    break
            if target_iid:
                tv.selection_set(target_iid)
                tv.focus(target_iid)
                _settle(app, ticks=4, dt=0.1)
                app.show_selected_audit_details()
                _settle(app, ticks=8, dt=0.15)
                _grab(app, out / f'{args.tag}_{suffix}_09_view_details.png')
        except Exception as exc:
            print(f'[shot] view details failed: {exc!r}')
        _close_popups(app)
        _settle(app, ticks=4, dt=0.1)

    # 6. Employees tab — Initial Admin selected (bootstrap protection)
    try:
        try:
            app.show_admin('Employees')
        except Exception as inner_exc:
            # Pre-existing flakiness with refresh_employees touching widgets
            # in other tabs is unrelated to this chunk; we only need the
            # selection state for the screenshot.
            print(f'[shot] show_admin Employees: {inner_exc!r}')
        _settle(app, ticks=10, dt=0.15)
        emp_list = getattr(app, 'emp_list', None)
        if emp_list is not None:
            # Unbind <<TreeviewSelect>> while we drive the selection so the
            # follow-up handler does not touch widgets that live in other tabs.
            try:
                emp_list.unbind('<<TreeviewSelect>>')
            except Exception:
                pass
            try:
                emp_list.selection_set('1')
                emp_list.focus('1')
            except Exception as exc:
                print(f'[shot] employees selection_set failed: {exc!r}')
            try:
                # Apply the protection state directly (banner + button states).
                app._update_employees_bootstrap_protection(1, 'Initial Admin')
            except Exception as exc:
                print(f'[shot] bootstrap update failed: {exc!r}')
            _settle(app, ticks=6, dt=0.1)
            _grab(app, out / f'{args.tag}_{suffix}_10_employees_bootstrap.png')
    except Exception as exc:
        print(f'[shot] employees tab failed: {exc!r}')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
