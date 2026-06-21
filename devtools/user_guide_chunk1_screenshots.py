"""Interactive screenshots for User Guide CHUNK 1 changes.

Captures:
  1. EN top with search/TOC/help button visible
  2. EN search-in-action: type "decision" -> matches highlighted, count visible
  3. EN page-level help popup
  4. FR top with translated TOC + search placeholder
  5. FR page-level help popup
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import Image, ImageGrab  # type: ignore


def _settle(app, ticks: int = 12, delay: float = 0.08) -> None:
    for _ in range(ticks):
        app.update_idletasks()
        app.update()
        time.sleep(delay)


def _grab(app, out_path: Path, height: int = 900) -> None:
    app.update_idletasks()
    app.update()
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    w = app.winfo_width()
    h = min(app.winfo_height(), height)
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    img.save(out_path)


def _grab_widget(widget, out_path: Path) -> None:
    widget.update_idletasks()
    widget.update()
    x = widget.winfo_rootx()
    y = widget.winfo_rooty()
    w = widget.winfo_width()
    h = widget.winfo_height()
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    img.save(out_path)


def _switch_to_admin(app) -> None:
    try:
        from database import get_all_employees, normalize_role  # type: ignore
        rows = get_all_employees()
        admin = next(
            (r for r in rows if normalize_role(r[5]) == 'Admin'), None
        )
        if admin is not None:
            app.current_user_var.set(f'{admin[0]}: {admin[1]}')
            app._on_current_user_changed()
            _settle(app, ticks=10)
    except Exception as exc:
        print(f'[WARN] role switch failed: {exc!r}')


def _set_search_query(app, query: str) -> None:
    entry = app._user_guide_search_entry
    entry._placeholder_active = False
    try:
        entry.configure(foreground=entry._default_fg)
    except Exception:
        pass
    app._user_guide_search_query.set(query)
    _settle(app, ticks=12)


def main() -> int:
    out = Path('/tmp/user_guide_chunk1')
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1280x900+0+0')
    _settle(app, ticks=24, delay=0.1)
    _switch_to_admin(app)

    # === EN ===
    app.set_language('en')
    _settle(app, ticks=10)
    app.show_page('User Guide')
    _settle(app, ticks=20, delay=0.1)

    # 1. EN top — search/TOC/help button
    _grab(app, out / 'en_01_top.png', height=600)
    print('[OK ] en_01_top')

    # 2. EN search "decision" — highlight matches across glossary/quickstart
    _set_search_query(app, 'decision')
    _grab(app, out / 'en_02_search_decision_top.png', height=900)
    # Scroll down to see highlighted match
    try:
        app.user_guide_scroll.canvas.yview_moveto(0.0)
        _settle(app, ticks=4)
    except Exception:
        pass
    _grab(app, out / 'en_03_search_decision_full.png', height=900)
    print('[OK ] en search decision')

    # Click "next match" twice to verify navigation
    try:
        app._user_guide_search_next()
        _settle(app, ticks=8)
        _grab(app, out / 'en_04_search_next.png', height=900)
        app._user_guide_search_next()
        _settle(app, ticks=8)
        _grab(app, out / 'en_05_search_next2.png', height=900)
        app._user_guide_search_prev()
        _settle(app, ticks=8)
        _grab(app, out / 'en_06_search_prev.png', height=900)
    except Exception as exc:
        print(f'[WARN] next/prev: {exc!r}')

    # Clear search
    app._user_guide_search_clear()
    _settle(app, ticks=8)

    # 3. EN page-level help popup
    try:
        app._show_user_guide_page_help()
        _settle(app, ticks=12)
        _grab(app, out / 'en_07_help_popup.png', height=900)
        print('[OK ] en help popup')
    except Exception as exc:
        print(f'[ERR] help popup en: {exc!r}')

    # Close any open popup by destroying its toplevel.
    for child in app.winfo_children():
        if str(child).startswith('.!toplevel'):
            try:
                child.destroy()
            except Exception:
                pass
    _settle(app, ticks=6)

    # === FR ===
    app.set_language('fr')
    _settle(app, ticks=10)
    app.show_page('User Guide')
    _settle(app, ticks=20, delay=0.1)

    # 4. FR top
    _grab(app, out / 'fr_01_top.png', height=600)
    print('[OK ] fr_01_top')

    # 5. FR page-level help popup
    try:
        app._show_user_guide_page_help()
        _settle(app, ticks=12)
        _grab(app, out / 'fr_02_help_popup.png', height=900)
        print('[OK ] fr help popup')
    except Exception as exc:
        print(f'[ERR] help popup fr: {exc!r}')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
