"""Capture full-length screenshots of the User Guide in EN and FR.

The User Guide page is too tall to fit on a single window, so we scroll the
inner canvas in increments and stitch the captured frames into one tall PNG.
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


def _grab_window(app) -> Image.Image:
    app.update_idletasks()
    app.update()
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    w = app.winfo_width()
    h = app.winfo_height()
    return ImageGrab.grab(bbox=(x, y, x + w, y + h))


def _grab_full_user_guide(app, out_path: Path) -> Path:
    """Grab the full User Guide by resizing the window taller than the content.

    Requires the underlying display (Xvfb) to be at least as tall as the
    content. We resize the toplevel so the ScrollableFrame's content fits
    without scrolling, then ImageGrab the whole window.
    """
    scroll = app.user_guide_scroll
    canvas = scroll.canvas
    content = scroll.content

    _settle(app)
    content_height = content.winfo_reqheight()

    # Compute chrome (topbar/sidebar/etc.) overhead by comparing canvas root y
    # to app root y, plus a fudge factor for bottom padding/scrollbar.
    app_y = app.winfo_rooty()
    canvas_y = canvas.winfo_rooty()
    chrome = max(canvas_y - app_y, 0) + 40

    target_h = content_height + chrome + 60
    cur_w = max(app.winfo_width(), 1200)
    app.geometry(f'{cur_w}x{target_h}+0+0')
    _settle(app, ticks=20, delay=0.1)

    # Force scroll back to top, in case the resize affected scroll state.
    canvas.yview_moveto(0.0)
    _settle(app, ticks=10, delay=0.08)

    img = _grab_window(app)
    img.save(out_path)
    return out_path


def main() -> int:
    out = Path('/tmp/user_guide_screens')
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1280x900+0+0')
    _settle(app, ticks=24, delay=0.1)

    # Switch to an Admin actor so all role-conditional sections render.
    try:
        from database import get_all_employees, normalize_role  # type: ignore

        rows = get_all_employees()
        admin_row = next(
            (r for r in rows if normalize_role(r[5]) == 'Admin'),
            None,
        )
        if admin_row is not None:
            app.current_user_var.set(f'{admin_row[0]}: {admin_row[1]}')
            app._on_current_user_changed()
            _settle(app, ticks=10, delay=0.08)
            print(f'[INFO] acting as Admin: {admin_row[1]}')
        else:
            print('[WARN] no Admin actor found in seeded data')
    except Exception as exc:
        print(f'[WARN] role switch to Admin failed: {exc!r}')

    for lang, suffix in (('en', 'en'), ('fr', 'fr')):
        try:
            app.set_language(lang)
        except Exception as exc:
            print(f'[ERR ] set_language({lang}): {exc!r}')
        _settle(app, ticks=10, delay=0.08)
        try:
            app.show_page('User Guide')
        except Exception as exc:
            print(f'[ERR ] show_page User Guide ({lang}): {exc!r}')
            continue
        _settle(app, ticks=24, delay=0.1)

        path = out / f'user_guide_{suffix}.png'
        try:
            _grab_full_user_guide(app, path)
            print(f'[OK  ] {lang} -> {path}')
        except Exception as exc:
            print(f'[ERR ] grab {lang}: {exc!r}')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
