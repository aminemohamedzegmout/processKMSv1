#!/usr/bin/env python3
"""Capture screenshots for the Deployment v2 rewrite (PARTS 8 + 9 of CHUNK 1).

Covers:
- Page-level "?" popup
- Per-tab "?" popups (Deployment Checklist, Maturity Assessment)
- Cleaned Maturity Level banner (no redundant "Level N — Level N -" prefix)
- Maturity table with clean labels
- New Maturity Assessment dialog with 5 radios (Level 0-4)
- Deployment Checklist with All phases filter — all 4 phase sections render
- Phase context banner above the filter
- Collapse/expand a phase section
- FR variants for all of the above
"""
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

OUT_DIR = os.path.join(SCRIPT_DIR, 'docs', 'deployment_v2_screenshots')
os.makedirs(OUT_DIR, exist_ok=True)


def _grab(window, path, *, x=None, y=None, w=None, h=None):
    window.update_idletasks()
    window.update()
    if x is None:
        x = window.winfo_rootx()
    if y is None:
        y = window.winfo_rooty()
    if w is None:
        w = window.winfo_width()
    if h is None:
        h = window.winfo_height()
    try:
        import pyscreenshot as ImageGrab
    except Exception:
        from PIL import ImageGrab
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    img.save(path)
    print(f'wrote {path} ({w}x{h})')


def _settle(app, ticks=8):
    for _ in range(ticks):
        app.update_idletasks()
        app.update()
        time.sleep(0.06)


def _grab_topmost(app, path):
    import tkinter as tk
    toplevels = [w for w in app.winfo_children() if isinstance(w, tk.Toplevel)]
    if toplevels:
        win = toplevels[-1]
        win.update_idletasks()
        win.lift()
        time.sleep(0.20)
        x = win.winfo_rootx()
        y = win.winfo_rooty()
        w = win.winfo_width()
        h = win.winfo_height()
    else:
        win = app
        x = win.winfo_rootx()
        y = win.winfo_rooty()
        w = win.winfo_width()
        h = win.winfo_height()
    _grab(app, path, x=x, y=y, w=w, h=h)


def _close_all_popups(app):
    import tkinter as tk
    for w in list(app.winfo_children()):
        if isinstance(w, tk.Toplevel):
            try:
                w.destroy()
            except Exception:
                pass
    _settle(app)


def _set_lang(app, code):
    if hasattr(app, 'set_language'):
        app.set_language(code)
    _settle(app, ticks=10)


def _show_deployment(app):
    app.show_page('Deployment')
    _settle(app, ticks=10)


def _select_tab(app, idx):
    nb = app._deployment_notebook
    nb.select(nb.tabs()[idx])
    _settle(app, ticks=6)


def _set_phase_filter(app, display_value):
    app._depl_phase_var.set(display_value)
    app._refresh_checklist_tab()
    _settle(app, ticks=4)


def capture(app, lang='en'):
    suffix = '' if lang == 'en' else f'_{lang}'

    # ---- 0. Setup: open Deployment, default tab is Deployment Checklist ----
    _show_deployment(app)
    _select_tab(app, 0)

    # ---- 1. Page-level "?" popup ----
    app._show_deployment_page_help()
    _settle(app)
    _grab_topmost(app, os.path.join(OUT_DIR, f'01_page_help_popup{suffix}.png'))
    _close_all_popups(app)

    # ---- 2. Deployment Checklist tab "?" popup ----
    _select_tab(app, 0)
    app._show_deployment_checklist_help()
    _settle(app)
    _grab_topmost(app, os.path.join(OUT_DIR, f'02_checklist_help_popup{suffix}.png'))
    _close_all_popups(app)

    # ---- 3. Maturity Assessment tab "?" popup ----
    _select_tab(app, 1)
    _settle(app, ticks=4)
    app._show_deployment_maturity_help()
    _settle(app)
    _grab_topmost(app, os.path.join(OUT_DIR, f'03_maturity_help_popup{suffix}.png'))
    _close_all_popups(app)

    # ---- 4. Maturity Assessment tab — Current Maturity Level banner (no doubled prefix) ----
    _select_tab(app, 1)
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'04_maturity_current_level_clean{suffix}.png'))

    # ---- 5. Maturity Assessment table — clean labels in Label column ----
    _grab(app, os.path.join(OUT_DIR, f'05_maturity_table_labels{suffix}.png'))

    # ---- 6. New Maturity Assessment dialog — 5 radios (Level 0..4) ----
    # Force admin role so the dialog opens.
    try:
        actor_id = None
        for actor in getattr(app, 'all_actors', []) or []:
            role = (actor.get('role') if isinstance(actor, dict) else getattr(actor, 'role', None)) or ''
            if 'admin' in str(role).lower():
                actor_id = actor['id'] if isinstance(actor, dict) else actor.id
                break
        if actor_id is not None:
            app.current_user_var.set(str(actor_id))
            if hasattr(app, '_on_current_user_changed'):
                app._on_current_user_changed()
            _settle(app, ticks=4)
    except Exception:
        pass
    app._open_new_assessment_dialog()
    _settle(app, ticks=4)
    _grab_topmost(app, os.path.join(OUT_DIR, f'06_new_assessment_dialog_5_radios{suffix}.png'))
    _close_all_popups(app)

    # ---- 7. Deployment Checklist with All phases — all 4 sections render ----
    _select_tab(app, 0)
    _settle(app, ticks=4)
    all_phases = app.tr('deployment.v2.phase.all', default='All phases')
    _set_phase_filter(app, all_phases)
    # Expand all phases for the screenshot so the user sees structure.
    for phase in (
        'Phase 0 - Preparation',
        'Phase 1 - Pilot',
        'Phase 2 - Expansion',
        'Phase 3 - Institutionalization',
    ):
        app._depl_phase_open[phase] = True
    app._refresh_checklist_tab()
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'07_checklist_all_phases{suffix}.png'))

    # ---- 8. Phase context banner above the filter ----
    _grab(app, os.path.join(OUT_DIR, f'08_phase_context_banner{suffix}.png'))

    # ---- 9. Collapse a phase section, then expand again ----
    # Start fresh: collapse Phase 1 to demonstrate behavior.
    for phase in (
        'Phase 0 - Preparation',
        'Phase 1 - Pilot',
        'Phase 2 - Expansion',
        'Phase 3 - Institutionalization',
    ):
        app._depl_phase_open[phase] = (phase == 'Phase 0 - Preparation')
    app._refresh_checklist_tab()
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'09a_phase_section_collapsed{suffix}.png'))

    # Now expand all phases and re-grab so the toggle effect is visible.
    for phase in (
        'Phase 0 - Preparation',
        'Phase 1 - Pilot',
        'Phase 2 - Expansion',
        'Phase 3 - Institutionalization',
    ):
        app._depl_phase_open[phase] = True
    app._refresh_checklist_tab()
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'09b_phase_section_expanded{suffix}.png'))

    if lang == 'fr':
        # ---- 13. FR phase filter dropdown values (capture combobox area) ----
        # Closing & reopening the phase combobox requires a click; we just
        # capture the area showing the current selection in FR.
        _grab(app, os.path.join(OUT_DIR, f'13_phase_filter_dropdown_fr.png'))


def main():
    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1500x1100+0+0')
    _settle(app, ticks=12)

    # English pass.
    _set_lang(app, 'en')
    capture(app, lang='en')

    # French pass.
    _set_lang(app, 'fr')
    capture(app, lang='fr')

    app.destroy()


if __name__ == '__main__':
    main()
