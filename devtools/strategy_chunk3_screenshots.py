"""Drive the app under Xvfb to screenshot Strategy page CHUNK 3 changes.

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/strategy_chunk3_screenshots.py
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


def _settle(app, ticks=10, dt=0.15):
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


def _select_tab(app, tab_name):
    notebook = getattr(app, 'strategy_notebook', None)
    tabs = getattr(app, 'strategy_tabs', None)
    if notebook is None or tabs is None or tab_name not in tabs:
        return False
    try:
        notebook.select(tabs[tab_name])
    except Exception as exc:
        print(f'[shot] select tab {tab_name!r}: {exc!r}')
        return False
    return True


def _select_first_row(app, attr):
    tree = getattr(app, attr, None)
    if tree is None:
        return False
    items = tree.get_children()
    if not items:
        return False
    tree.selection_set(items[0])
    tree.focus(items[0])
    tree.event_generate('<<TreeviewSelect>>')
    return True


def _ensure_candidate(actor_id):
    """Ensure at least one km_strategy_candidate row exists for screenshots."""
    import database as db
    conn = db.get_connection()
    cur = conn.cursor()
    existing = cur.execute('SELECT COUNT(*) FROM km_strategy_candidates').fetchone()[0]
    if existing:
        return cur.execute('SELECT id FROM km_strategy_candidates ORDER BY id DESC LIMIT 1').fetchone()[0]
    now = '2026-04-30T10:00:00'
    # Need a feedback entry + promotion to satisfy FK constraints.
    cur.execute(
        'INSERT INTO km_feedback_entries(submitted_by_actor_id, category, title, description, status, created_at, updated_at) '
        "VALUES(?, 'Strategy', 'Increase contributor diversity', 'Suggestion to broaden contributor base across departments.', 'Promoted', ?, ?)",
        (actor_id, now, now),
    )
    feedback_id = cur.lastrowid
    cur.execute(
        'INSERT INTO km_feedback_promotions(feedback_entry_id, promotion_type, status, '
        'created_by_actor_id, decision_history_json, created_at, updated_at) '
        "VALUES(?, 'StrategyCandidate', 'Executed', ?, '[]', ?, ?)",
        (feedback_id, actor_id, now, now),
    )
    promo_id = cur.lastrowid
    strat_row = cur.execute("SELECT id FROM km_strategies WHERE status='Active' LIMIT 1").fetchone()
    strategy_id = strat_row[0] if strat_row else None
    cur.execute(
        'INSERT INTO km_strategy_candidates(promotion_id, feedback_entry_id, strategy_id, title, summary, '
        'disposition, disposition_rationale, created_at, updated_at) '
        "VALUES(?, ?, ?, 'Increase contributor diversity', "
        "'User-submitted suggestion to add an inclusion goal to next strategy version.', "
        "'Pending Strategy Review', "
        "'Reviewer flagged this for the next strategy review cycle. Will revisit with HR partners before activation.', "
        '?, ?)',
        (promo_id, feedback_id, strategy_id, now, now),
    )
    cand_id = cur.lastrowid
    conn.commit()
    print(f'[shot] seeded candidate id={cand_id}')
    return cand_id


def _delete_objectives(strategy_id):
    """Delete all objectives for a strategy and return their dicts so we can restore them."""
    import database as db
    rows = db.list_strategy_objectives(strategy_id)
    conn = db.get_connection()
    cur = conn.cursor()
    cur.execute('DELETE FROM km_strategy_objectives WHERE strategy_id=?', (int(strategy_id),))
    conn.commit()
    print(f'[shot] deleted {len(rows)} objectives for strategy={strategy_id}')
    return rows


def _restore_objectives(strategy_id, rows, actor_id):
    import database as db
    for row in rows:
        payload = {k: v for k, v in row.items() if k not in ('id', 'strategy_id', 'created_at', 'updated_at')}
        db.add_strategy_objective(strategy_id, payload, actor_id=actor_id, context='Screenshot restore')
    print(f'[shot] restored {len(rows)} objectives')


def _set_lang(app, lang):
    if hasattr(app, 'set_language'):
        try:
            app.set_language(lang)
            return
        except Exception:
            pass
    if hasattr(app, 'localizer'):
        try:
            app.localizer.set_language(lang)
        except Exception:
            pass


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/tmp/strategy_chunk3')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    import database as db
    actor_row = db.get_connection().cursor().execute(
        'SELECT id FROM actors ORDER BY id LIMIT 1'
    ).fetchone()
    actor_id = actor_row[0] if actor_row else None
    cand_id = _ensure_candidate(actor_id)

    from ui import ProcessKMSApp
    app = ProcessKMSApp()
    app.geometry('1400x900+0+0')
    _settle(app, ticks=6, dt=0.2)
    app.show_page('Strategy')
    _settle(app, ticks=10, dt=0.15)

    # ---------------- EN screenshots with data ----------------
    _set_lang(app, 'en')
    _settle(app)
    if hasattr(app, 'refresh_strategy_page'):
        app.refresh_strategy_page()
    _settle(app)

    en_with_data_specs = (
        ('Objectives', 'objectives_with_data'),
        ('Priority Domains', 'domains_with_data'),
        ('Roadmap', 'roadmap_with_data'),
        ('KPI Targets', 'kpis_with_data'),
    )
    for tab, label in en_with_data_specs:
        if _select_tab(app, tab):
            _settle(app)
            _grab(app, out / f'en_{label}.png')

    # Feedback Candidates: no selection (buttons disabled)
    if _select_tab(app, 'Feedback Candidates'):
        _settle(app)
        _grab(app, out / 'en_candidates_no_selection.png')
        # Now select a candidate
        if _select_first_row(app, 'strategy_candidate_tree'):
            _settle(app)
            _grab(app, out / 'en_candidates_selected.png')
            # Clear selection so button states reset before going back
            try:
                app.strategy_candidate_tree.selection_set(())
                app.strategy_candidate_tree.event_generate('<<TreeviewSelect>>')
            except Exception:
                pass

    # ---------------- EN empty state for Objectives ----------------
    strategy = db.get_active_strategy()
    saved_objectives = []
    if strategy:
        saved_objectives = _delete_objectives(strategy['id'])
        if hasattr(app, 'refresh_strategy_page'):
            app.refresh_strategy_page()
        _settle(app)
        if _select_tab(app, 'Objectives'):
            _settle(app)
            _grab(app, out / 'en_objectives_empty.png')

        # Switch to FR while empty for the FR empty-state shot
        _set_lang(app, 'fr')
        if hasattr(app, 'refresh_strategy_page'):
            app.refresh_strategy_page()
        _settle(app)
        if _select_tab(app, 'Objectives'):
            _settle(app)
            _grab(app, out / 'fr_objectives_empty.png')

        # Restore data
        _restore_objectives(strategy['id'], saved_objectives, actor_id)

    # ---------------- FR screenshots with data ----------------
    _set_lang(app, 'fr')
    if hasattr(app, 'refresh_strategy_page'):
        app.refresh_strategy_page()
    _settle(app)

    fr_specs = (
        ('Objectives', 'objectives_with_data'),
        ('Priority Domains', 'domains_with_data'),
        ('Roadmap', 'roadmap_with_data'),
        ('KPI Targets', 'kpis_with_data'),
    )
    for tab, label in fr_specs:
        if _select_tab(app, tab):
            _settle(app)
            _grab(app, out / f'fr_{label}.png')

    if _select_tab(app, 'Feedback Candidates'):
        _settle(app)
        _grab(app, out / 'fr_candidates_no_selection.png')
        if _select_first_row(app, 'strategy_candidate_tree'):
            _settle(app)
            _grab(app, out / 'fr_candidates_selected.png')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
