"""Drive the app under Xvfb to screenshot the Sharing & Culture Feedback / Improvement tab.

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/feedback_tab_screenshots.py [--out DIR --lang en|fr]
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


def _settle(app, ticks=8, dt=0.15):
    for _ in range(ticks):
        app.update_idletasks()
        app.update()
        time.sleep(dt)


def _grab(app, path: Path, region=None):
    app.update_idletasks()
    app.update()
    if region is None:
        x = app.winfo_rootx()
        y = app.winfo_rooty()
        w = app.winfo_width()
        h = app.winfo_height()
        bbox = (x, y, x + w, y + h)
    else:
        bbox = region
    img = ImageGrab.grab(bbox=bbox)
    img.save(path)
    print(f'[shot] {path}')


def _select_feedback_tab(app):
    notebook = getattr(app, 'sharing_notebook', None)
    tabs = getattr(app, 'sharing_tabs', None)
    if notebook is None or tabs is None:
        return False
    target = tabs.get('Feedback / Improvement')
    if target is None:
        return False
    try:
        notebook.select(target)
        return True
    except Exception as exc:
        print(f'[shot] select feedback tab failed: {exc!r}')
        return False


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/tmp/feedback_tab_shots')
    parser.add_argument('--lang', default='en')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1500x1000+0+0')
    if args.lang and hasattr(app, 'set_language'):
        try:
            app.set_language(args.lang)
        except Exception:
            try:
                app.localizer.set_language(args.lang)
            except Exception:
                pass
    _settle(app, ticks=6, dt=0.2)

    app.show_page('Sharing & Culture')
    _settle(app, ticks=10, dt=0.15)
    if not _select_feedback_tab(app):
        print('[shot] failed to select Feedback / Improvement tab')
        app.destroy()
        return 1
    _settle(app, ticks=10, dt=0.15)

    # Debug: show available feedback attributes
    fb_attrs = [a for a in dir(app) if 'feedback' in a.lower()]
    print(f'[shot] feedback attrs on app: {fb_attrs}')

    # Shot 1: full layout (also confirms orphan label is gone, since orphan would be in this body)
    _grab(app, out / f'01_layout_{args.lang}.png')

    # Shot 2: with seeded data (already loaded at startup)
    _grab(app, out / f'02_seeded_{args.lang}.png')

    # Shot 3: select first row (an Open Bug) so action buttons enable
    tree = getattr(app, 'feedback_tree', None)
    if tree is not None:
        children = tree.get_children()
        if children:
            tree.selection_set(children[0])
            tree.focus(children[0])
            tree.event_generate('<<TreeviewSelect>>')
        _settle(app, ticks=6, dt=0.15)
        _grab(app, out / f'03_row_selected_{args.lang}.png')
    else:
        print('[shot] feedback_tree not found, skipping selection shot')

    # Shot 4: open Submit New Feedback dialog
    submit_btn = getattr(app, 'feedback_submit_btn', None)
    if submit_btn is not None:
        submit_btn.invoke()
        _settle(app, ticks=8, dt=0.2)
        _grab(app, out / f'04_submit_dialog_{args.lang}.png')
        # Close any modal Toplevel that appeared
        for w in app.winfo_children():
            try:
                if str(w.winfo_class()).lower() == 'toplevel':
                    w.destroy()
            except Exception:
                pass
        _settle(app, ticks=4, dt=0.1)
    else:
        print('[shot] feedback_submit_btn not found, skipping submit dialog')

    # Shot 5: select an Open row, click Mark Resolved -> confirm prompt opens
    if tree is not None and tree.get_children():
        # Find a row that's Open or In Progress
        target_iid = None
        rows = getattr(app, '_feedback_item_rows', []) or []
        for row in rows:
            if (row.get('status') or '') in ('Open', 'In Progress'):
                target_iid = str(row.get('id'))
                break
        if target_iid and target_iid in tree.get_children():
            tree.selection_set(target_iid)
            tree.focus(target_iid)
            tree.event_generate('<<TreeviewSelect>>')
            _settle(app, ticks=6, dt=0.15)
            mark_btn = getattr(app, 'feedback_mark_resolved_btn', None)
            if mark_btn is not None and str(mark_btn.cget('state')) == 'normal':
                # simpledialog blocks; schedule a screenshot then dismiss
                def _shoot_and_close():
                    try:
                        _grab(app, out / f'05_mark_resolved_prompt_{args.lang}.png')
                    finally:
                        for w in app.winfo_children():
                            try:
                                if str(w.winfo_class()).lower() == 'toplevel':
                                    w.destroy()
                            except Exception:
                                pass
                app.after(700, _shoot_and_close)
                try:
                    mark_btn.invoke()
                except Exception as exc:
                    print(f'[shot] mark_resolved invoke failed: {exc!r}')
                _settle(app, ticks=10, dt=0.15)
        else:
            print('[shot] no Open/In Progress rows to mark resolved')

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
