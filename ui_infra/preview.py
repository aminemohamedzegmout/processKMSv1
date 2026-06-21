from __future__ import annotations

PRIMARY = '#10a37f'
ROW_EVEN_LIGHT = '#f8fafc'
ROW_ODD_LIGHT = '#eef4fb'
ROW_EVEN_DARK = '#1a1f26'
ROW_ODD_DARK = '#151b23'


def preview_palette_for_ui(ui_preview):
    mode = ui_preview.get('mode', 'light')
    dark = mode == 'dark'
    high_contrast = bool(ui_preview.get('high_contrast', False))
    accent = ui_preview.get('accent', PRIMARY) or PRIMARY
    if dark:
        bg = '#0f1318'
        fg = '#f5f9ff'
        muted = '#dbe7ff' if high_contrast else '#aab3c2'
        panel = '#161b22' if high_contrast else '#1b222b'
        even, odd = ROW_EVEN_DARK, ROW_ODD_DARK
    else:
        bg = '#ffffff'
        fg = '#111827'
        muted = '#1f2937' if high_contrast else '#5b6472'
        panel = '#f3f6fb' if high_contrast else '#f8fafc'
        even, odd = ROW_EVEN_LIGHT, ROW_ODD_LIGHT
    return {'bg': bg, 'fg': fg, 'muted': muted, 'panel': panel, 'accent': accent, 'even': even, 'odd': odd}
