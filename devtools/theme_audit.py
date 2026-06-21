"""Drive the app under Xvfb in both light and dark themes and screenshot
every sidebar page. Saves output to ``devtools/screenshots/theme_audit/``
so the two variants can be diffed side-by-side for visual review.

The audit also runs a programmatic contrast check on every visible Label
and flags entries whose foreground equals the parent background — the
classic "white-on-white" symptom.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import tkinter as tk
from tkinter import ttk

from PIL import ImageGrab  # type: ignore

PAGES = [
    'My Tasks',
    'Search',
    'Processes',
    'Knowledge Assets',
    'Capture Wizard',
    'Process Wizard',
    'Dashboard',
    'Framework Health',
    'Reports',
    'Visualizations',
    'Review & Approve',
    'Strategy',
    'Sharing & Culture',
    'Knowledge Audit',
    'Administration',
    'Deployment',
    'User Guide',
]

# The 9 pages the dark-mode audit cares about most. Used by the report
# summary so reviewers can jump straight to them.
PRIORITY_PAGES = {
    'Dashboard',
    'Framework Health',
    'Reports',
    'Visualizations',
    'Review & Approve',
    'Strategy',
    'Sharing & Culture',
    'Knowledge Audit',
    'Administration',
}

OUT_DIR = ROOT / 'devtools' / 'screenshots' / 'theme_audit'
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOG_PATH = OUT_DIR / 'audit_log.json'


def _normalize_color(value: object) -> Optional[str]:
    """Normalize ``value`` to a lowercase ``#rrggbb`` string when possible."""
    if value is None:
        return None
    s = str(value).strip().lower()
    if not s:
        return None
    if s.startswith('#'):
        hex_part = s[1:]
        if len(hex_part) == 3:
            hex_part = ''.join(c * 2 for c in hex_part)
        if len(hex_part) == 6:
            try:
                int(hex_part, 16)
                return f'#{hex_part}'
            except ValueError:
                return None
    return s


def _resolve_widget_color(widget: tk.Misc, key: str) -> Optional[str]:
    """Try ``cget`` first, fall back to a ttk.Style lookup."""
    try:
        value = widget.cget(key)
        if value:
            return _normalize_color(value)
    except (tk.TclError, AttributeError):
        pass
    try:
        style_name = widget.cget('style')
    except (tk.TclError, AttributeError):
        style_name = ''
    if not style_name:
        cls = widget.winfo_class() or ''
        style_name = cls if cls.startswith('T') else 'TLabel'
    try:
        looked = ttk.Style(widget).lookup(style_name, key)
        return _normalize_color(looked)
    except tk.TclError:
        return None


def _audit_widget_tree(root: tk.Misc, mode: str, page: str, issues: list) -> None:
    """Walk ``root`` and flag any Label whose fg matches the parent bg."""
    for widget in root.winfo_children():
        try:
            cls = widget.winfo_class()
        except tk.TclError:
            continue

        if cls in ('Label', 'TLabel'):
            try:
                fg = _resolve_widget_color(widget, 'foreground')
                parent = widget.master
                if parent is not None:
                    parent_bg = (
                        _resolve_widget_color(parent, 'background')
                        or _resolve_widget_color(widget, 'background')
                    )
                else:
                    parent_bg = _resolve_widget_color(widget, 'background')
                if fg and parent_bg and fg == parent_bg:
                    text = ''
                    try:
                        text = str(widget.cget('text') or '')[:60]
                    except tk.TclError:
                        pass
                    issues.append({
                        'mode': mode,
                        'page': page,
                        'widget': str(widget),
                        'text': text,
                        'foreground': fg,
                        'background': parent_bg,
                    })
            except tk.TclError:
                pass

        try:
            _audit_widget_tree(widget, mode, page, issues)
        except tk.TclError:
            continue


def _pump(app, secs: float = 0.25) -> None:
    end = time.time() + secs
    while time.time() < end:
        try:
            app.update_idletasks()
            app.update()
        except tk.TclError:
            return
        time.sleep(0.02)


def _grab(app, path: Path) -> Optional[tuple]:
    _pump(app, 0.15)
    try:
        x = app.winfo_rootx()
        y = app.winfo_rooty()
        w = app.winfo_width()
        h = app.winfo_height()
        bbox = (x, y, x + w, y + h)
        img = ImageGrab.grab(bbox=bbox)
        img.save(path)
        return bbox
    except Exception as exc:
        print(f'[grab-err] {path.name}: {exc!r}')
        return None


def _switch_theme(app, mode: str) -> None:
    """Switch the app to ``light`` or ``dark`` mode and let it settle."""
    fallback = 'darkly' if mode == 'dark' else 'flatly'
    try:
        app.apply_theme(theme_name=fallback, mode=mode)
    except Exception as exc:
        print(f'[theme-err] could not switch to {mode}: {exc!r}')
    _pump(app, 0.5)


def main() -> int:
    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1400x900+0+0')
    _pump(app, 3.0)

    issues: list = []

    for mode in ('light', 'dark'):
        _switch_theme(app, mode)
        for label in PAGES:
            try:
                app.show_page(label)
            except Exception as exc:
                print(f'[ERR] show_page({label!r}) raised: {exc!r}')
                continue
            _pump(app, 1.2)
            safe = label.replace(' ', '_').replace('&', 'and')
            path = OUT_DIR / f'{safe}__{mode}.png'
            if _grab(app, path) is not None:
                marker = '*' if label in PRIORITY_PAGES else ' '
                print(f'[OK ]{marker}{mode:5s} {label} -> {path.name}')
            try:
                _audit_widget_tree(app, mode, label, issues)
            except tk.TclError:
                pass

    with LOG_PATH.open('w', encoding='utf-8') as fh:
        json.dump({'invisible_labels': issues}, fh, indent=2)

    print()
    if issues:
        print(f'[WARN] {len(issues)} label(s) have foreground == background:')
        for issue in issues[:20]:
            print(f"  - [{issue['mode']:5s}] {issue['page']:25s} {issue['text']!r}")
        if len(issues) > 20:
            print(f'  ... and {len(issues) - 20} more (see {LOG_PATH})')
    else:
        print('[OK] no white-on-white / black-on-black labels detected.')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
