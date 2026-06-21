"""Drive the app under Xvfb and screenshot every sidebar page in order."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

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


def grab_window(app, path: Path) -> tuple[int, int, int, int]:
    app.update_idletasks()
    app.update()
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    w = app.winfo_width()
    h = app.winfo_height()
    bbox = (x, y, x + w, y + h)
    img = ImageGrab.grab(bbox=bbox)
    img.save(path)
    return bbox


def _apply_theme(app, mode: str) -> None:
    """Switch the running app to light or dark mode and let it settle."""
    fallback = 'darkly' if mode == 'dark' else 'flatly'
    try:
        app.apply_theme(theme_name=fallback, mode=mode)
    except Exception as exc:
        print(f'[theme-err] {mode}: {exc!r}')
    end = time.time() + 0.5
    while time.time() < end:
        app.update_idletasks()
        app.update()
        time.sleep(0.05)


def main() -> int:
    out = Path(os.environ.get('SCREENSHOT_OUT_DIR', '/tmp/pages_screens'))
    out.mkdir(parents=True, exist_ok=True)

    # ``--theme=light`` (default), ``--theme=dark`` or ``--theme=both``.
    mode_arg = 'light'
    for arg in sys.argv[1:]:
        if arg.startswith('--theme='):
            mode_arg = arg.split('=', 1)[1].strip().lower()

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1400x900+0+0')
    app.update_idletasks()
    app.update()

    # Initial 3-second wait per task instructions.
    end = time.time() + 3.0
    while time.time() < end:
        app.update_idletasks()
        app.update()
        time.sleep(0.05)

    modes = ('light', 'dark') if mode_arg == 'both' else (mode_arg,)
    for mode in modes:
        if mode_arg == 'both' or mode != 'light':
            _apply_theme(app, mode)

        for label in PAGES:
            try:
                app.show_page(label)
            except Exception as exc:
                print(f'[ERR] show_page({label!r}) raised: {exc!r}')
                continue
            # Let async refreshes settle.
            for _ in range(12):
                app.update_idletasks()
                app.update()
                time.sleep(0.1)
            safe = label.replace(' ', '_').replace('&', 'and')
            suffix = f'__{mode}' if mode_arg == 'both' else ''
            path = out / f'{safe}{suffix}.png'
            try:
                grab_window(app, path)
                print(f'[OK ] {mode:5s} {label} -> {path}')
            except Exception as exc:
                print(f'[ERR] {label} grab failed: {exc!r}')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
