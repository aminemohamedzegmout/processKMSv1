"""Drive the app under Xvfb to screenshot key pages and measure spacing.

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/spacing_screenshots.py [--out DIR]
"""
from __future__ import annotations

import os
import sys
import time
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import ImageGrab  # type: ignore

PAGES = [
    ('Dashboard', None),
    ('Knowledge Audit', None),
    ('Knowledge Assets', None),
    ('Processes', None),
    ('Framework Health', None),
    ('Reports', None),
]


def _grab_window(app, path: Path) -> tuple[int, int, int, int]:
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


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/tmp/ks')
    parser.add_argument('--tag', default='before')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # Force a deterministic geometry so before/after diffs are comparable.
    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1400x900+0+0')
    app.update()
    time.sleep(0.5)

    for label, _ in PAGES:
        try:
            app.show_page(label)
        except Exception as exc:
            print(f'[screenshot] show_page({label}) raised: {exc!r}')
            continue
        # Let async refreshes settle.
        for _ in range(8):
            app.update_idletasks()
            app.update()
            time.sleep(0.1)
        safe = label.replace(' ', '_').replace('&', 'and')
        path = out / f'{args.tag}_{safe}.png'
        try:
            _grab_window(app, path)
            print(f'[screenshot] {label} -> {path}')
        except Exception as exc:
            print(f'[screenshot] {label} grab failed: {exc!r}')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
