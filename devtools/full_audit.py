"""Comprehensive human-tester style audit of the ProcessKMS app.

Exercises every sidebar item, every visible Button, and every notebook tab
across all roles, capturing screenshots and logging anything that looks like
a bug. Also seeds Test Admin/Editor/Reviewer/Viewer actors before starting.
"""
from __future__ import annotations

import json
import os
import sys
import time
import traceback
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tkinter as tk
from tkinter import ttk

from PIL import ImageGrab  # type: ignore

OUT_DIR = Path('/tmp/audit_screens')
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT_DIR / 'audit_log.json'

ROLE_TEST_NAMES = {
    'Admin': 'Test Admin',
    'Editor': 'Test Editor',
    'Reviewer': 'Test Reviewer',
    'Viewer': 'Test Viewer',
}

bugs: list[dict] = []


def log_event(role: str, page: str, action: str, status: str, severity: str = 'OK', detail: str = '') -> None:
    entry = {
        'role': role,
        'page': page,
        'action': action,
        'status': status,
        'severity': severity,
        'detail': detail[:400],
    }
    bugs.append(entry)
    print(f"[audit] {role:10s} {page:25s} {action:60s} {status:12s} {severity}")
    if detail:
        print(f"        detail: {detail[:200]}")


def pump(app, secs: float = 0.3) -> None:
    end = time.time() + secs
    while time.time() < end:
        try:
            app.update_idletasks()
            app.update()
        except tk.TclError:
            return
        time.sleep(0.02)


def grab(app, name: str) -> Path:
    pump(app, 0.15)
    try:
        x = app.winfo_rootx()
        y = app.winfo_rooty()
        w = app.winfo_width()
        h = app.winfo_height()
        bbox = (x, y, x + w, y + h)
        img = ImageGrab.grab(bbox=bbox)
        path = OUT_DIR / f'{name}.png'
        img.save(path)
        return path
    except Exception as exc:
        print(f'[grab-err] {name}: {exc!r}')
        return OUT_DIR / f'{name}.MISSING.png'


def find_descendants(widget, predicate, max_depth=20):
    out = []
    def walk(w, depth=0):
        if depth > max_depth:
            return
        try:
            kids = w.winfo_children()
        except tk.TclError:
            return
        for k in kids:
            try:
                if predicate(k):
                    out.append(k)
            except tk.TclError:
                pass
            walk(k, depth + 1)
    walk(widget)
    return out


def widget_visible(w):
    try:
        return bool(w.winfo_ismapped())
    except tk.TclError:
        return False


def widget_text(w):
    try:
        return str(w.cget('text'))
    except tk.TclError:
        return ''


def widget_state(w):
    try:
        return str(w.cget('state'))
    except tk.TclError:
        return 'normal'


def safe_invoke(app, btn) -> tuple[bool, str]:
    try:
        if widget_state(btn) == 'disabled':
            return True, 'disabled'
        btn.invoke()
        pump(app, 0.1)
        return True, 'invoked'
    except Exception as exc:
        return False, f'{type(exc).__name__}: {exc}'


def install_dialog_autoclose(app):
    """Auto-close common Tk dialog popups so the audit doesn't deadlock."""
    from tkinter import messagebox as _mb
    from tkinter import filedialog as _fd
    from tkinter import simpledialog as _sd
    last_dialog = {'kind': '', 'msg': ''}

    def _logged(label, retval):
        def fn(*args, **kwargs):
            msg = ' '.join(str(a) for a in args[:2]) if args else kwargs.get('message', '')
            last_dialog['kind'] = label
            last_dialog['msg'] = msg
            print(f'[dialog] {label}: {msg[:200]}')
            return retval
        return fn

    _mb.showinfo = _logged('showinfo', None)
    _mb.showwarning = _logged('showwarning', None)
    _mb.showerror = _logged('showerror', None)
    _mb.askyesno = _logged('askyesno', False)
    _mb.askokcancel = _logged('askokcancel', False)
    _mb.askretrycancel = _logged('askretrycancel', False)
    _mb.askquestion = _logged('askquestion', 'no')
    _mb.askyesnocancel = _logged('askyesnocancel', None)
    _fd.askopenfilename = _logged('askopenfilename', '')
    _fd.askopenfilenames = _logged('askopenfilenames', [])
    _fd.asksaveasfilename = _logged('asksaveasfilename', '')
    _fd.askdirectory = _logged('askdirectory', '')
    _sd.askstring = _logged('askstring', None)
    _sd.askinteger = _logged('askinteger', None)
    _sd.askfloat = _logged('askfloat', None)

    # Patch within ui module too (it may have imported the symbols by name)
    import ui as ui_mod  # type: ignore
    for n in ('messagebox', 'filedialog', 'simpledialog'):
        if hasattr(ui_mod, n):
            for k, v in vars(_mb if n == 'messagebox' else (_fd if n == 'filedialog' else _sd)).items():
                if k.startswith('_'):
                    continue
                try:
                    setattr(getattr(ui_mod, n), k, v)
                except Exception:
                    pass
    return last_dialog


def seed_test_actors():
    from database import insert_employee, get_all_employees, ROLES
    existing = {row[1]: row for row in get_all_employees()}
    for role_key, name in ROLE_TEST_NAMES.items():
        if name in existing:
            continue
        insert_employee(
            name=name,
            position='Auditor',
            department='QA',
            institution='Test Org',
            role=ROLES[role_key.upper()],
        )
    print('[seed] actors:', [(r[0], r[1], r[5]) for r in get_all_employees()])


def switch_to_actor(app, name: str) -> bool:
    cb = app.current_user_cb
    values = list(cb['values'])
    target = next((v for v in values if v.endswith(f': {name}')), None)
    if target is None:
        log_event('—', '—', f'switch_actor:{name}', 'NOT_FOUND', 'ERROR', f'Available={values}')
        return False
    app.current_user_var.set(target)
    try:
        app._on_current_user_changed()
    except Exception as exc:
        log_event('—', '—', f'switch_actor:{name}', 'CRASH', 'CRASH', traceback.format_exc())
        return False
    pump(app, 0.4)
    return True


def get_visible_sidebar_pages(app) -> list[str]:
    return [name for name, btn in app.nav_buttons.items() if widget_visible(btn)]


def click_sidebar(app, page_name: str, role: str) -> bool:
    btn = app.nav_buttons.get(page_name)
    if btn is None:
        log_event(role, page_name, 'sidebar_click', 'MISSING', 'MISSING_FEATURE')
        return False
    try:
        btn.invoke()
    except Exception as exc:
        log_event(role, page_name, 'sidebar_click', 'CRASH', 'CRASH', traceback.format_exc())
        return False
    pump(app, 0.3)
    return True


def get_current_page_widget(app):
    name = getattr(app, 'current_page_name', None)
    if not name:
        return None, None
    canonical = app.NAV_ALIASES.get(name, name)
    canonical_page, _tab = app.PAGE_TAB_ROUTES.get(canonical, (canonical, None))
    page = app.pages.get(canonical_page) or app.pages.get(canonical)
    return name, page


def exercise_visible_buttons(app, role: str, page_name: str, page_widget, *, name_prefix: str, max_clicks: int = 40):
    """Click every visible (and not yet clicked) ttk.Button under page_widget.

    We only click buttons whose label looks safe (no permanent destructive
    action like 'Delete Database' that has no dialog protection — but we
    auto-confirm dialogs anyway).
    """
    if page_widget is None:
        return
    visited_signatures: set[str] = set()
    clicks = 0

    def collect_buttons():
        return [
            b for b in find_descendants(
                page_widget,
                lambda w: isinstance(w, (ttk.Button, tk.Button)) and widget_visible(w),
            )
        ]

    for round_idx in range(3):  # multiple rounds because some clicks reveal new buttons
        buttons = collect_buttons()
        if not buttons:
            return
        progress = False
        for btn in buttons:
            if clicks >= max_clicks:
                return
            label = widget_text(btn).strip()
            try:
                cmd = btn.cget('command')
            except tk.TclError:
                cmd = ''
            try:
                wid = btn.winfo_id()
            except tk.TclError:
                # Widget was destroyed during a previous click
                continue
            sig = f'{label}|{cmd}|{wid}'
            if sig in visited_signatures:
                continue
            visited_signatures.add(sig)

            # Skip the topbar role-switcher and theme/sidebar toggles — they'd
            # disrupt the audit harness itself.
            if label in ('🌙', '«', '»'):
                continue
            # Skip dangerous buttons that completely wipe data.
            if 'Delete Database' in label or 'Reset Demo' in label:
                continue

            ok, msg = safe_invoke(app, btn)
            clicks += 1
            progress = True
            sev = 'OK'
            status = 'OK'
            if not ok:
                status = 'CRASH'
                sev = 'CRASH'
                log_event(role, page_name, f'click_button:{label or "<no-label>"}', status, sev, msg)
            elif msg == 'disabled':
                status = 'disabled'
            grab(app, f'{name_prefix}_btn_{clicks:02d}_{re_safe(label)}')
            close_any_modal_toplevels(app)
        if not progress:
            break


def re_safe(s: str) -> str:
    out = []
    for c in s[:40]:
        if c.isalnum() or c in '-_':
            out.append(c)
        elif c == ' ':
            out.append('_')
    return ''.join(out) or 'unnamed'


def close_any_modal_toplevels(app, max_close: int = 8):
    closed = 0
    for child in list(app.winfo_children()):
        # Destroy stray top-levels and unposted-but-undestroyed Menu widgets,
        # which would otherwise float over subsequent pages in screenshots.
        if isinstance(child, (tk.Toplevel, tk.Menu)):
            try:
                if isinstance(child, tk.Menu):
                    try:
                        child.unpost()
                    except tk.TclError:
                        pass
                child.destroy()
                closed += 1
                if closed >= max_close:
                    return
            except Exception:
                pass


def cycle_notebook_tabs(app, role: str, page_name: str, page_widget, *, name_prefix: str):
    if page_widget is None:
        return []
    notebooks = find_descendants(page_widget, lambda w: isinstance(w, ttk.Notebook) and widget_visible(w))
    visited = []
    for nb in notebooks:
        try:
            tab_ids = nb.tabs()
        except tk.TclError:
            continue
        for tab_id in tab_ids:
            try:
                title = nb.tab(tab_id, 'text')
                nb.select(tab_id)
            except tk.TclError as exc:
                log_event(role, page_name, f'select_tab:{tab_id}', 'CRASH', 'CRASH', str(exc))
                continue
            pump(app, 0.2)
            try:
                grab(app, f'{name_prefix}_tab_{re_safe(title)}')
            except Exception:
                pass
            visited.append(title)
            log_event(role, page_name, f'tab:{title}', 'shown', 'OK')
    return visited


def audit_role(app, role: str, actor_name: str):
    print(f'\n========== AUDIT ROLE: {role} ({actor_name}) ==========')
    if not switch_to_actor(app, actor_name):
        return
    pump(app, 0.4)

    sidebar_pages = get_visible_sidebar_pages(app)
    log_event(role, '<sidebar>', f'visible_pages={sidebar_pages}', 'OK', 'OK')
    grab(app, f'{role}_00_sidebar')

    for page_name in sidebar_pages:
        try:
            ok = click_sidebar(app, page_name, role)
        except Exception:
            log_event(role, page_name, 'sidebar_click', 'CRASH', 'CRASH', traceback.format_exc())
            continue
        if not ok:
            continue
        pump(app, 0.3)
        # capture the page itself
        prefix = f'{role}_{re_safe(page_name)}'
        grab(app, f'{prefix}_initial')
        current_name, page_widget = get_current_page_widget(app)
        if page_widget is None:
            log_event(role, page_name, 'page_widget', 'NOT_BUILT', 'ERROR')
            continue
        # Cycle tabs
        cycle_notebook_tabs(app, role, page_name, page_widget, name_prefix=prefix)
        # Exercise buttons (after cycling tabs we are on the last tab; rebuild set)
        try:
            tabs = find_descendants(page_widget, lambda w: isinstance(w, ttk.Notebook))
            if tabs:
                # restart on first tab
                first = tabs[0].tabs()
                if first:
                    tabs[0].select(first[0])
                    pump(app, 0.15)
        except Exception:
            pass
        try:
            exercise_visible_buttons(app, role, page_name, page_widget, name_prefix=prefix)
        except Exception:
            log_event(role, page_name, 'exercise_buttons', 'CRASH', 'CRASH', traceback.format_exc())


def test_french_switch(app):
    print('\n========== LANGUAGE: switch to French ==========')
    try:
        app.set_language('fr')
        pump(app, 0.5)
        grab(app, 'lang_fr_dashboard')
        # Visit each visible page once in French to surface localization gaps
        for pg in get_visible_sidebar_pages(app)[:6]:
            click_sidebar(app, pg, 'fr')
            grab(app, f'lang_fr_{re_safe(pg)}')
            pump(app, 0.2)
        log_event('any', '<lang>', 'set_language(fr)', 'OK', 'OK')
    except Exception:
        log_event('any', '<lang>', 'set_language(fr)', 'CRASH', 'CRASH', traceback.format_exc())
    try:
        app.set_language('en')
        pump(app, 0.5)
        log_event('any', '<lang>', 'set_language(en)', 'OK', 'OK')
    except Exception:
        log_event('any', '<lang>', 'set_language(en)', 'CRASH', 'CRASH', traceback.format_exc())


def main() -> int:
    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')
    seed_test_actors()

    from ui import ProcessKMSApp
    app = ProcessKMSApp()
    app.geometry('1600x1000+0+0')
    pump(app, 1.0)

    install_dialog_autoclose(app)

    try:
        for role, actor_name in [
            ('Admin', 'Test Admin'),
            ('Editor', 'Test Editor'),
            ('Reviewer', 'Test Reviewer'),
            ('Viewer', 'Test Viewer'),
        ]:
            audit_role(app, role, actor_name)
        # Switch back to Admin for the language smoke test (Viewer hides Admin pages)
        switch_to_actor(app, 'Test Admin')
        test_french_switch(app)
    finally:
        with LOG_PATH.open('w', encoding='utf-8') as fh:
            json.dump(bugs, fh, indent=2)
        print(f'\n[done] log -> {LOG_PATH}')
        try:
            app.destroy()
        except Exception:
            pass

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
