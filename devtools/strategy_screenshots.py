"""Drive the app under Xvfb to screenshot Strategy page tabs (chunk 2 review).

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/strategy_screenshots.py [--out DIR --tag TAG --lang en|fr]
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import ImageGrab  # type: ignore


STRATEGY_TABS = (
    'Overview',
    'Strategy Editor',
    'Priority Domains',
    'KPI Targets',
    'Review / Decisions',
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
    parser.add_argument('--out', default='/tmp/strategy_chunk2')
    parser.add_argument('--tag', default='after')
    parser.add_argument('--lang', default='en')
    parser.add_argument('--tabs', default=','.join(STRATEGY_TABS))
    parser.add_argument('--add-draft', action='store_true',
                        help='Insert a Draft strategy before screenshotting so the picker combobox is visible.')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    # Ensure at least one domain and one KPI target carry an owner_actor_id so
    # the resolved-name column has something to render in screenshots.
    try:
        import database as _db
        _conn = _db.get_connection()
        _cur = _conn.cursor()
        _row = _cur.execute('SELECT id FROM actors ORDER BY id LIMIT 1').fetchone()
        if _row:
            _aid = _row[0]
            _cur.execute(
                'UPDATE km_strategy_domains SET owner_actor_id=? '
                'WHERE id IN (SELECT id FROM km_strategy_domains LIMIT 1)',
                (_aid,),
            )
            _cur.execute(
                'UPDATE km_strategy_kpi_targets SET owner_actor_id=? '
                'WHERE id IN (SELECT id FROM km_strategy_kpi_targets LIMIT 1)',
                (_aid,),
            )
            _conn.commit()
        if args.add_draft:
            existing = _cur.execute(
                "SELECT COUNT(*) FROM km_strategies WHERE status='Draft'"
            ).fetchone()[0]
            if existing == 0:
                _db.create_strategy(
                    {
                        'title': 'ProcessKMS 2027 Strategy (Draft)',
                        'status': 'Draft',
                        'version': 'v2.0',
                        'effective_date': '2027-01-15',
                    },
                    actor_id=_row[0] if _row else None,
                    context='Strategy screenshot prep',
                )
    except Exception as _exc:
        print(f'[shot] data prep skipped: {_exc!r}')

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
    _settle(app, ticks=6, dt=0.2)

    app.show_page('Strategy')
    _settle(app, ticks=10, dt=0.15)

    notebook = getattr(app, 'strategy_notebook', None)
    tab_map = getattr(app, 'strategy_tabs', None)

    target_tabs = [t.strip() for t in args.tabs.split(',') if t.strip()]
    for tab in target_tabs:
        if notebook is not None and tab_map is not None and tab in tab_map:
            try:
                notebook.select(tab_map[tab])
            except Exception as exc:
                print(f'[shot] select tab {tab!r}: {exc!r}')
        _settle(app, ticks=10, dt=0.15)
        safe = tab.replace(' ', '_').replace('/', '-')
        path = out / f'{args.tag}_{args.lang}_{safe}.png'
        try:
            _grab(app, path)
        except Exception as exc:
            print(f'[shot] grab failed for {tab}: {exc!r}')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
