#!/usr/bin/env python3
"""Capture screenshots for the Settings polish pass.

Covers PARTS 12 and 13 of the spec:
- 5 categories x ? help button + popup body
- Sliders show value labels
- Advanced category scale anchors
- Action bar Save/Apply enabled state
- Reset Category + overflow Reset All menu
- Live Preview reflecting Typography / Tables / Layout / Advanced
- Disabled button no longer clipped
- Search hint
- Framework footer text
- FR variants for help popups, scale anchors, indicator text, footer.
"""
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

OUT_DIR = os.path.join(SCRIPT_DIR, 'docs', 'admin_settings_polish_screenshots')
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


def _settle(app, ticks=4):
    for _ in range(ticks):
        app.update_idletasks()
        app.update()
        time.sleep(0.05)


def _select_category(app, category):
    app.settings_category_var.set(category)
    app._show_settings_category()
    _settle(app)


def _open_category_help(app, category):
    """Pop up the category help dialog and return the toplevel."""
    descriptor = app._SETTINGS_CATEGORY_HELP.get(category)
    if not descriptor:
        return None
    slug, default_title, default_body = descriptor
    title = app.tr(f'administration.v2.settings.help.{slug}.title', default=default_title)
    body = app.tr(f'administration.v2.settings.help.{slug}.body', default=default_body)
    app._show_admin_popup(title, body)
    _settle(app)
    # Find the most recently opened Toplevel
    import tkinter as tk
    toplevels = [w for w in app.winfo_children() if isinstance(w, tk.Toplevel)]
    if not toplevels:
        return None
    return toplevels[-1]


def _grab_topmost(app, path):
    """Grab whatever toplevel is on top (popup if open, else main window)."""
    import tkinter as tk
    toplevels = [w for w in app.winfo_children() if isinstance(w, tk.Toplevel)]
    if toplevels:
        win = toplevels[-1]
        win.update_idletasks()
        win.lift()
        time.sleep(0.1)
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


def _ensure_settings_built(app):
    app.show_admin('Settings')
    _settle(app, ticks=8)


def _set_lang(app, code):
    """Switch the running app to the given language."""
    if hasattr(app, 'set_language'):
        app.set_language(code)
    _settle(app, ticks=8)


def capture(app, lang='en'):
    suffix = '' if lang == 'en' else f'_{lang}'
    _ensure_settings_built(app)

    # ---- 1. Theme & Color ----
    _select_category(app, 'Theme & Color')
    _grab(app, os.path.join(OUT_DIR, f'01_theme_color_overview{suffix}.png'))
    _open_category_help(app, 'Theme & Color')
    _grab_topmost(app, os.path.join(OUT_DIR, f'02_theme_color_help{suffix}.png'))
    _close_all_popups(app)

    # ---- 2. Typography ----
    _select_category(app, 'Typography')
    _grab(app, os.path.join(OUT_DIR, f'03_typography_overview{suffix}.png'))
    _open_category_help(app, 'Typography')
    _grab_topmost(app, os.path.join(OUT_DIR, f'04_typography_help{suffix}.png'))
    _close_all_popups(app)

    # ---- 3. Tables ----
    _select_category(app, 'Tables')
    _grab(app, os.path.join(OUT_DIR, f'05_tables_overview{suffix}.png'))
    _open_category_help(app, 'Tables')
    _grab_topmost(app, os.path.join(OUT_DIR, f'06_tables_help{suffix}.png'))
    _close_all_popups(app)

    # ---- 4. Layout ----
    _select_category(app, 'Layout')
    _grab(app, os.path.join(OUT_DIR, f'07_layout_overview{suffix}.png'))
    _open_category_help(app, 'Layout')
    _grab_topmost(app, os.path.join(OUT_DIR, f'08_layout_help{suffix}.png'))
    _close_all_popups(app)

    # ---- 5. Advanced ----
    _select_category(app, 'Advanced')
    _grab(app, os.path.join(OUT_DIR, f'09_advanced_overview{suffix}.png'))
    _open_category_help(app, 'Advanced')
    _grab_topmost(app, os.path.join(OUT_DIR, f'10_advanced_help{suffix}.png'))
    _close_all_popups(app)

    # ---- 7. Saved indicator (no pending change) ----
    _select_category(app, 'Theme & Color')
    app._update_settings_dirty_state()
    _settle(app)
    _grab(app, os.path.join(OUT_DIR, f'11_action_bar_saved{suffix}.png'))

    # ---- 8. Make a change → Unsaved indicator + buttons enabled ----
    _select_category(app, 'Typography')
    app.settings_base_font_size_var.set(14)
    _settle(app, ticks=6)
    _grab(app, os.path.join(OUT_DIR, f'12_typography_base_font_14_unsaved{suffix}.png'))

    # Revert to saved baseline so subsequent screenshots reflect saved state.
    app._revert_ui_changes()
    _settle(app)

    # ---- 10. Tables — toggle gridlines off in preview ----
    _select_category(app, 'Tables')
    app.settings_gridlines_var.set(False)
    _settle(app, ticks=6)
    _grab(app, os.path.join(OUT_DIR, f'13_tables_gridlines_off{suffix}.png'))
    app._revert_ui_changes()
    _settle(app)

    # ---- 12. Search box → "row" filter ----
    _select_category(app, 'Theme & Color')
    if hasattr(app, 'settings_search_entry'):
        app.settings_search_entry.focus_set()
        try:
            app._on_settings_search_focus_in()
        except Exception:
            pass
        app.settings_search_var.set('row')
        try:
            app._on_settings_search_changed()
        except Exception:
            pass
        _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'14_search_row_hint{suffix}.png'))
    if hasattr(app, '_clear_settings_search'):
        app._clear_settings_search()
        _settle(app)

    # ---- 13/17. Framework footer (capture full window) ----
    _select_category(app, 'Theme & Color')
    _grab(app, os.path.join(OUT_DIR, f'15_framework_footer{suffix}.png'))

    # ---- 13/17 close-up. Framework footer close-up so the text is legible. ----
    import tkinter as tk
    from tkinter import ttk

    def _find_settings_footer(widget):
        if isinstance(widget, ttk.Label):
            try:
                text = str(widget.cget('text'))
                if ('Event logging' in text or 'Journalisation des événements' in text):
                    return widget
            except Exception:
                pass
        for child in widget.winfo_children():
            found = _find_settings_footer(child)
            if found:
                return found
        return None

    label = _find_settings_footer(app)
    if label is not None:
        label.update_idletasks()
        x = label.winfo_rootx() - 10
        y = label.winfo_rooty() - 8
        w = max(1100, label.winfo_width() + 20)
        h = label.winfo_height() + 20
        try:
            import pyscreenshot as ImageGrab
        except Exception:
            from PIL import ImageGrab
        img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
        img.save(os.path.join(OUT_DIR, f'16_framework_footer_close{suffix}.png'))
        print(f'wrote framework footer close-up ({w}x{h})')


def main():
    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1500x1300+0+0')
    _settle(app, ticks=8)

    # English pass.
    _set_lang(app, 'en')
    capture(app, lang='en')

    # French pass.
    _set_lang(app, 'fr')
    capture(app, lang='fr')

    app.destroy()


if __name__ == '__main__':
    main()
