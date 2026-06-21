"""Drive the app under Xvfb to screenshot Knowledge Audit chunk 2 changes.

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/knowledge_audit_chunk2_screenshots.py [--out DIR --tag TAG --lang en|fr]

Captures: health score card, governance gaps & promoted feedback tables (Audit
Inputs tab); Knowledge Map heading/columns/action bar; Risk Register
heading/description column/action bar with Change Status dialog.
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


def _close_popups(app):
    import tkinter as tk
    try:
        for child in list(app.winfo_children()):
            if isinstance(child, tk.Toplevel):
                child.destroy()
    except Exception:
        pass


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/tmp/knowledge_audit_chunk2')
    parser.add_argument('--tag', default='after')
    parser.add_argument('--lang', default='en')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1500x950+0+0')
    if args.lang and hasattr(app, 'set_language'):
        try:
            app.set_language(args.lang)
        except Exception:
            try:
                app.localizer.set_language(args.lang)
            except Exception:
                pass
    _settle(app, ticks=6, dt=0.2)

    app.show_page('Knowledge Audit')
    _settle(app, ticks=10, dt=0.15)

    suffix = args.lang

    # 1. Audit Inputs tab — Health Score card + governance gaps + promoted feedback
    try:
        # ensure on Audit Inputs
        ai_id = app.ka_tab_ids.get('Audit Inputs')
        if ai_id:
            app.ka_notebook.select(ai_id)
            _settle(app, ticks=8, dt=0.15)
        _grab(app, out / f'{args.tag}_{suffix}_01_audit_inputs_health.png')
    except Exception as exc:
        print(f'[shot] audit inputs failed: {exc!r}')

    # 2. Scroll to governance gaps area
    try:
        if hasattr(app, '_scroll_audit_section_from_summary'):
            app._scroll_audit_section_from_summary('governance')
            _settle(app, ticks=6, dt=0.1)
        _grab(app, out / f'{args.tag}_{suffix}_02_audit_inputs_governance.png')
    except Exception as exc:
        print(f'[shot] governance scroll failed: {exc!r}')

    # 3. Scroll to promoted feedback
    try:
        if hasattr(app, '_scroll_audit_section_from_summary'):
            app._scroll_audit_section_from_summary('promoted')
            _settle(app, ticks=6, dt=0.1)
        _grab(app, out / f'{args.tag}_{suffix}_03_audit_inputs_promoted.png')
    except Exception as exc:
        print(f'[shot] promoted scroll failed: {exc!r}')

    # 4. Knowledge Map tab
    try:
        km_id = app.ka_tab_ids.get('Knowledge Map')
        if km_id:
            app.ka_notebook.select(km_id)
            _settle(app, ticks=10, dt=0.15)
        _grab(app, out / f'{args.tag}_{suffix}_04_knowledge_map.png')
    except Exception as exc:
        print(f'[shot] knowledge map failed: {exc!r}')

    # 5. Knowledge Map — select first row to enable action buttons
    try:
        tree = getattr(app, 'km_map_tree', None)
        if tree is not None:
            children = tree.get_children()
            if children:
                tree.selection_set(children[0])
                tree.focus(children[0])
                if hasattr(app, '_km_map_update_action_state'):
                    app._km_map_update_action_state()
                _settle(app, ticks=4, dt=0.1)
        _grab(app, out / f'{args.tag}_{suffix}_05_knowledge_map_selected.png')
    except Exception as exc:
        print(f'[shot] knowledge map selected failed: {exc!r}')

    # 6. Risk Register tab
    try:
        rr_id = app.ka_tab_ids.get('Risk Register')
        if rr_id:
            app.ka_notebook.select(rr_id)
            _settle(app, ticks=10, dt=0.15)
        _grab(app, out / f'{args.tag}_{suffix}_06_risk_register.png')
    except Exception as exc:
        print(f'[shot] risk register failed: {exc!r}')

    # 7. Risk Register — select first row, enable action bar, screenshot
    try:
        tree = getattr(app, 'km_risk_tree', None)
        if tree is not None:
            children = tree.get_children()
            if children:
                tree.selection_set(children[0])
                tree.focus(children[0])
                if hasattr(app, '_km_risk_update_action_state'):
                    app._km_risk_update_action_state()
                _settle(app, ticks=4, dt=0.1)
        _grab(app, out / f'{args.tag}_{suffix}_07_risk_register_selected.png')
    except Exception as exc:
        print(f'[shot] risk register selected failed: {exc!r}')

    # 8. Risk Register — change status dialog (EN only)
    if args.lang == 'en':
        try:
            tree = getattr(app, 'km_risk_tree', None)
            if tree is not None:
                children = tree.get_children()
                if children:
                    tree.selection_set(children[0])
                    tree.focus(children[0])
                    if hasattr(app, '_km_risk_update_action_state'):
                        app._km_risk_update_action_state()
                    _settle(app, ticks=4, dt=0.1)
                    # Force a non-current new status
                    current = app.km_risk_change_status_var.get()
                    new_status = 'Mitigated' if current != 'Mitigated' else 'Closed'
                    app.km_risk_change_status_var.set(new_status)
                    # Open the prompt non-blockingly: schedule a destroy of the dialog
                    import tkinter as tk
                    def _dismiss_simple_dialog():
                        for child in list(app.winfo_children()):
                            if isinstance(child, tk.Toplevel):
                                _grab(app, out / f'{args.tag}_{suffix}_08_risk_change_status_prompt.png')
                                child.destroy()
                                break
                    app.after(700, _dismiss_simple_dialog)
                    try:
                        if hasattr(app, '_km_risk_change_status_selected'):
                            app._km_risk_change_status_selected()
                    except Exception:
                        pass
                    _settle(app, ticks=6, dt=0.15)
        except Exception as exc:
            print(f'[shot] change status prompt failed: {exc!r}')

    _close_popups(app)
    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
