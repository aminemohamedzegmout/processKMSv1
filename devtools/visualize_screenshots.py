"""Drive the app under Xvfb to screenshot Visualizations tabs.

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/visualize_screenshots.py [--out DIR --tag TAG --lang en|fr]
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


VIS_TABS = (
    'Process Flow',
    'Interactions',
    'Institution',
    'Departments',
    'System Map',
    'Process Read',
    'Knowledge Asset Read',
)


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
    img = ImageGrab.grab(bbox=bbox)
    img.save(path)
    print(f'[shot] {path}')


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/tmp/vis')
    parser.add_argument('--tag', default='before')
    parser.add_argument('--lang', default='en')
    parser.add_argument('--tabs', default=','.join(VIS_TABS))
    parser.add_argument('--process-id', type=int, default=None,
                        help='Optional process_id to load on Process Read.')
    parser.add_argument('--asset-id', type=int, default=None,
                        help='Optional asset_id to load on Knowledge Asset Read.')
    parser.add_argument('--click-open-in-flow', action='store_true',
                        help='After loading Process Read, click Open in Process Flow tab')
    parser.add_argument('--scroll-process-read', action='store_true',
                        help='Scroll Process Read to show the embedded figure and Open button')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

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
    _settle(app, ticks=4, dt=0.2)

    app.show_page('Visualizations')
    _settle(app, ticks=8, dt=0.15)

    target_tabs = [t.strip() for t in args.tabs.split(',') if t.strip()]
    for tab in target_tabs:
        try:
            app.show_visualize(tab)
        except Exception as exc:
            print(f'[shot] show_visualize({tab}) raised: {exc!r}')
            continue
        _settle(app, ticks=10, dt=0.15)

        if tab == 'Process Read' and args.process_id and hasattr(app, 'process_read_cb'):
            try:
                values = list(app.process_read_cb['values'])
                match = next(
                    (v for v in values if str(v).split(':', 1)[0].strip() == str(args.process_id)),
                    None,
                )
                if match:
                    app.process_read_cb.set(match)
                    app.load_process_read_selected()
                    _settle(app, ticks=12, dt=0.15)
                if args.scroll_process_read and hasattr(app, 'process_read_scroll'):
                    try:
                        app.process_read_scroll.canvas.yview_moveto(0.55)
                    except Exception:
                        pass
                    _settle(app, ticks=4, dt=0.1)
            except Exception as exc:
                print(f'[shot] process_read load failed: {exc!r}')
        if tab == 'Knowledge Asset Read' and args.asset_id and hasattr(app, 'asset_read_cb'):
            try:
                values = list(app.asset_read_cb['values'])
                match = next(
                    (v for v in values if str(v).split(':', 1)[0].strip() == str(args.asset_id)),
                    None,
                )
                if match:
                    app.asset_read_cb.set(match)
                    app.load_asset_read_selected()
                    _settle(app, ticks=12, dt=0.15)
            except Exception as exc:
                print(f'[shot] asset_read load failed: {exc!r}')

        safe = tab.replace(' ', '_')
        path = out / f'{args.tag}_{args.lang}_{safe}.png'
        try:
            _grab(app, path)
        except Exception as exc:
            print(f'[shot] grab failed for {tab}: {exc!r}')

    if args.click_open_in_flow and 'Process Read' in target_tabs:
        # Programmatically simulate the "Open in Process Flow tab" button:
        try:
            pid = args.process_id or getattr(app, 'current_process_read_id', None)
            if pid:
                app._open_process_in_bpmn_tab(pid)
                _settle(app, ticks=12, dt=0.15)
                _grab(app, out / f'{args.tag}_{args.lang}_after_click_open.png')
        except Exception as exc:
            print(f'[shot] click open in flow failed: {exc!r}')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
