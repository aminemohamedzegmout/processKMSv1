"""Verify TOC scroll-to-section behavior."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import ImageGrab  # type: ignore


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


def main() -> int:
    out = Path('/tmp/user_guide_chunk1')
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1280x900+0+0')
    _settle(app, ticks=24, delay=0.1)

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
        print(f'[WARN] {exc!r}')

    app.set_language('en')
    _settle(app, ticks=10)
    app.show_page('User Guide')
    _settle(app, ticks=20, delay=0.1)

    # TOC scroll: jump to Glossary
    app._scroll_to_user_guide_section('glossary')
    _settle(app, ticks=20, delay=0.1)
    _grab(app, out / 'en_08_toc_jump_glossary.png', height=900)
    print('[OK ] TOC jump to Glossary')

    # Reset scroll, jump to Status
    app.user_guide_scroll.canvas.yview_moveto(0.0)
    _settle(app, ticks=8)
    app._scroll_to_user_guide_section('status')
    _settle(app, ticks=20, delay=0.1)
    _grab(app, out / 'en_09_toc_jump_status.png', height=900)
    print('[OK ] TOC jump to Status')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
