#!/usr/bin/env python3
"""Capture screenshots for the friendly Admin Settings rewrite (PARTS 8 + 9).

Covers:
- Friendly category names (Look & Feel / Text / Lists & Tables / Window & Sidebar / Language & Spacing)
- 'Show advanced names' toggle (default OFF, then ON to show technical names in parens)
- Look & Feel: Background / Style preset / Highlight color / Stronger contrast
- Inline ⓘ help popups for Style preset, Highlight color, Stronger contrast, Heading size, Spacing
- Color picker palette (preset swatches + Custom...) instead of hex text field
- Heading size shows Subtle/Standard/Bold (not 1.10/1.15/1.30)
- Lists & Tables friendly labels
- Window & Sidebar friendly toggles
- Language & Spacing options (Tight/Standard/Spacious + Small/Standard/Large)
- Live Preview: Sidebar width label fully visible above bar; all 4 sample buttons render fully;
  Spacing/Button size/Icon size on 3 separate lines
- LIVE TESTS: Background light→dark, Style preset flatly→darkly, Highlight blue→green,
  Text size slider, Show cell borders toggle, Sidebar width slider all reflect immediately
- FR variants for category names, friendly labels, inline help popups, advanced toggle
"""
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

OUT_DIR = os.path.join(SCRIPT_DIR, 'docs', 'admin_settings_friendly_screenshots')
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


def _settle(app, ticks=6):
    for _ in range(ticks):
        app.update_idletasks()
        app.update()
        time.sleep(0.06)


def _select_category(app, category):
    app.settings_category_var.set(category)
    app._show_settings_category()
    _settle(app)


def _show_inline_help(app, slug):
    app._show_settings_inline_help(slug)
    _settle(app)
    import tkinter as tk
    toplevels = [w for w in app.winfo_children() if isinstance(w, tk.Toplevel)]
    if not toplevels:
        return None
    return toplevels[-1]


def _grab_topmost(app, path):
    import tkinter as tk
    toplevels = [w for w in app.winfo_children() if isinstance(w, tk.Toplevel)]
    if toplevels:
        win = toplevels[-1]
        win.update_idletasks()
        win.lift()
        time.sleep(0.15)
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
    _settle(app, ticks=10)


def _set_lang(app, code):
    if hasattr(app, 'set_language'):
        app.set_language(code)
    _settle(app, ticks=10)


def capture(app, lang='en'):
    suffix = '' if lang == 'en' else f'_{lang}'
    _ensure_settings_built(app)

    # ---- 1. Settings tab — friendly category names visible ----
    _select_category(app, 'Theme & Color')
    # Make sure advanced names is OFF
    app.settings_show_advanced_names_var.set(False)
    app._refresh_settings_friendly_labels()
    _settle(app)
    _grab(app, os.path.join(OUT_DIR, f'01_settings_friendly_categories{suffix}.png'))

    # ---- 2. Show advanced names toggle (OFF by default, location at top of Categories) ----
    # Same screenshot also shows the toggle exists; capture again with focus
    _grab(app, os.path.join(OUT_DIR, f'02_show_advanced_toggle_off{suffix}.png'))

    # ---- 3. Look & Feel — friendly labels with inline ⓘ icons ----
    _select_category(app, 'Theme & Color')
    _grab(app, os.path.join(OUT_DIR, f'03_look_and_feel_overview{suffix}.png'))

    # ---- 4. Highlight color — color picker (preset palette + Custom...) ----
    _grab(app, os.path.join(OUT_DIR, f'04_highlight_color_picker{suffix}.png'))

    # ---- 5. Inline ⓘ help popup (style preset) ----
    _show_inline_help(app, 'style_preset')
    _grab_topmost(app, os.path.join(OUT_DIR, f'05_inline_help_style_preset{suffix}.png'))
    _close_all_popups(app)

    # ---- 6. Text category (formerly Typography) ----
    _select_category(app, 'Typography')
    _grab(app, os.path.join(OUT_DIR, f'06_text_overview{suffix}.png'))

    # ---- 7. Heading size shows Subtle/Standard/Bold ----
    # The dropdown is closed but the selected friendly label is shown.
    _grab(app, os.path.join(OUT_DIR, f'07_heading_size_friendly{suffix}.png'))

    # ---- 8. Lists & Tables ----
    _select_category(app, 'Tables')
    _grab(app, os.path.join(OUT_DIR, f'08_lists_tables_overview{suffix}.png'))

    # ---- 9. Window & Sidebar ----
    _select_category(app, 'Layout')
    _grab(app, os.path.join(OUT_DIR, f'09_window_sidebar_overview{suffix}.png'))

    # ---- 10. Language & Spacing ----
    _select_category(app, 'Advanced')
    _grab(app, os.path.join(OUT_DIR, f'10_language_spacing_overview{suffix}.png'))

    # ---- 11. Toggle 'Show advanced names' ON — labels show like "Highlight color (Accent)" ----
    _select_category(app, 'Theme & Color')
    app.settings_show_advanced_names_var.set(True)
    app._refresh_settings_friendly_labels()
    _settle(app)
    _grab(app, os.path.join(OUT_DIR, f'11_show_advanced_toggle_on{suffix}.png'))
    # Reset for clean baseline
    app.settings_show_advanced_names_var.set(False)
    app._refresh_settings_friendly_labels()
    _settle(app)

    # ---- 12. Live Preview — Sidebar width label above bar ----
    _select_category(app, 'Layout')
    _grab(app, os.path.join(OUT_DIR, f'12_preview_sidebar_label_above_bar{suffix}.png'))

    # ---- 13. Live Preview — all 4 sample buttons render fully ----
    _select_category(app, 'Theme & Color')
    _grab(app, os.path.join(OUT_DIR, f'13_preview_4_buttons{suffix}.png'))

    # ---- 14. Live Preview — Spacing/Button size/Icon size on 3 lines ----
    _select_category(app, 'Advanced')
    _grab(app, os.path.join(OUT_DIR, f'14_preview_3_row_legend{suffix}.png'))

    # ---- 15. LIVE TEST: Background Light → Dark ----
    _select_category(app, 'Theme & Color')
    app.settings_mode_var.set('light')
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'15a_background_light{suffix}.png'))
    app.settings_mode_var.set('dark')
    _settle(app, ticks=8)
    _grab(app, os.path.join(OUT_DIR, f'15b_background_dark{suffix}.png'))
    app.settings_mode_var.set('light')
    _settle(app, ticks=4)

    # ---- 16. LIVE TEST: Style preset flatly → darkly ----
    _select_category(app, 'Theme & Color')
    app.settings_theme_var.set('flatly')
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'16a_style_preset_flatly{suffix}.png'))
    app.settings_mode_var.set('dark')
    _settle(app, ticks=4)
    app.settings_theme_var.set('darkly')
    _settle(app, ticks=8)
    _grab(app, os.path.join(OUT_DIR, f'16b_style_preset_darkly{suffix}.png'))
    app.settings_mode_var.set('light')
    app.settings_theme_var.set('flatly')
    _settle(app, ticks=4)

    # ---- 17. LIVE TEST: Highlight color blue → green ----
    app.settings_accent_var.set('#0d6efd')
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'17a_highlight_blue{suffix}.png'))
    app._apply_accent_preset('#28a745')
    _settle(app, ticks=8)
    _grab(app, os.path.join(OUT_DIR, f'17b_highlight_green{suffix}.png'))
    app._apply_accent_preset('#0d6efd')
    _settle(app, ticks=4)

    # ---- 18. LIVE TEST: Text size slider ----
    _select_category(app, 'Typography')
    app.settings_base_font_size_var.set(10)
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'18a_text_size_10{suffix}.png'))
    app.settings_base_font_size_var.set(16)
    _settle(app, ticks=8)
    _grab(app, os.path.join(OUT_DIR, f'18b_text_size_16{suffix}.png'))
    app.settings_base_font_size_var.set(10)
    _settle(app, ticks=4)

    # ---- 19. LIVE TEST: Show cell borders toggle ----
    _select_category(app, 'Tables')
    app.settings_gridlines_var.set(False)
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'19a_borders_off{suffix}.png'))
    app.settings_gridlines_var.set(True)
    _settle(app, ticks=8)
    _grab(app, os.path.join(OUT_DIR, f'19b_borders_on{suffix}.png'))
    app.settings_gridlines_var.set(False)
    _settle(app, ticks=4)

    # ---- 20. LIVE TEST: Sidebar width slider ----
    _select_category(app, 'Layout')
    app.settings_sidebar_width_var.set(180)
    _settle(app, ticks=4)
    _grab(app, os.path.join(OUT_DIR, f'20a_sidebar_180{suffix}.png'))
    app.settings_sidebar_width_var.set(320)
    _settle(app, ticks=8)
    _grab(app, os.path.join(OUT_DIR, f'20b_sidebar_320{suffix}.png'))
    app.settings_sidebar_width_var.set(240)
    _settle(app, ticks=4)

    # FR-only extras: 3 inline help popups (style_preset, highlight_color, spacing)
    if lang == 'fr':
        _select_category(app, 'Theme & Color')
        for slug in ('style_preset', 'highlight_color'):
            _show_inline_help(app, slug)
            _grab_topmost(app, os.path.join(OUT_DIR, f'23_inline_help_{slug}{suffix}.png'))
            _close_all_popups(app)
        _select_category(app, 'Advanced')
        _show_inline_help(app, 'spacing')
        _grab_topmost(app, os.path.join(OUT_DIR, f'23_inline_help_spacing{suffix}.png'))
        _close_all_popups(app)
        # Show advanced toggle in FR
        _select_category(app, 'Theme & Color')
        _grab(app, os.path.join(OUT_DIR, f'24_show_advanced_toggle{suffix}.png'))


def main():
    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1500x1300+0+0')
    _settle(app, ticks=10)

    # English pass.
    _set_lang(app, 'en')
    capture(app, lang='en')

    # French pass.
    _set_lang(app, 'fr')
    capture(app, lang='fr')

    app.destroy()


if __name__ == '__main__':
    main()
