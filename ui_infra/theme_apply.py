from __future__ import annotations

import tkinter as tk
import tkinter.font as tkfont


def _pick_font_family(root, preferred):
    families = set(tkfont.families(root))
    if preferred in families:
        return preferred
    for fallback in ('Segoe UI', 'Arial', 'TkDefaultFont'):
        if fallback in families:
            return fallback
    return next(iter(families)) if families else 'TkDefaultFont'


def apply_ui_config(root, style, config, app_context=None):
    font_family = _pick_font_family(root, config.get('font_family', 'Segoe UI'))
    mono_family = _pick_font_family(root, config.get('mono_font_family', 'Consolas'))
    base_size = int(config.get('base_font_size', 10))
    heading_scale = float(config.get('heading_scale', 1.15))

    default_font = tkfont.nametofont('TkDefaultFont')
    default_font.configure(family=font_family, size=base_size)
    text_font = tkfont.nametofont('TkTextFont')
    text_font.configure(family=font_family, size=base_size)
    heading_font = tkfont.nametofont('TkHeadingFont')
    heading_font.configure(family=font_family, size=max(base_size + 1, int(base_size * heading_scale)), weight='bold')
    caption_font = tkfont.nametofont('TkCaptionFont')
    caption_font.configure(family=font_family, size=max(8, base_size - 1))
    fixed_font = tkfont.nametofont('TkFixedFont')
    fixed_font.configure(family=mono_family, size=base_size)

    density = config.get('density', 'normal')
    density_pad = {
        'compact': (6, 4),
        'normal': (10, 6),
        'comfortable': (14, 8),
    }.get(density, (10, 6))
    button_size = config.get('button_size', 'normal')
    btn_scale = {'small': 0.85, 'normal': 1.0, 'large': 1.2}.get(button_size, 1.0)
    btn_padding = (int(density_pad[0] * btn_scale), int(density_pad[1] * btn_scale))

    table_font_size = int(config.get('table_font_size', base_size))
    table_header_font_size = int(config.get('table_header_font_size', table_font_size))
    row_height = int(config.get('table_row_height', 28))

    style.configure('TButton', padding=btn_padding)
    style.configure('Primary.TButton', padding=btn_padding)
    style.configure('Sidebar.TButton', padding=(btn_padding[0], max(3, btn_padding[1] - 1)), anchor='w')
    style.configure('SelectedSidebar.TButton', padding=(btn_padding[0], max(3, btn_padding[1] - 1)), anchor='w')
    style.configure('TNotebook.Tab', padding=(btn_padding[0], btn_padding[1]))
    style.configure('TLabelframe', padding=max(8, density_pad[0]))

    style.configure('Treeview', rowheight=row_height, font=(font_family, table_font_size))
    style.configure('Treeview.Heading', font=(font_family, table_header_font_size, 'bold'))

    if app_context is not None:
        app_context.sidebar_width = int(config.get('sidebar_width', 240))
        if hasattr(app_context, 'sid'):
            if getattr(app_context, 'sidebar_visible', True):
                app_context.sid.configure(width=app_context.sidebar_width)
            app_context.shell.columnconfigure(0, minsize=52 if not getattr(app_context, 'sidebar_visible', True) else app_context.sidebar_width)

    root.update_idletasks()
