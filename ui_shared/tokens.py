"""Shared design tokens (spacing, fonts, card builders).

# DARK MODE COMPLIANCE RULE:
# Every helper in this module MUST fetch colors from the active ttk theme,
# never hardcode hex values. Use ttk.Style().lookup() or
# ui_components.design_system.get_theme_color(). Treeviews, Entries,
# Buttons styled with custom backgrounds, chip pills, and any rendered
# icon backgrounds are common sources of dark-mode bugs. When adding a
# new helper, test it in BOTH light and dark mode before merging.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk

SPACING = {
    'xs': 4,
    'sm': 8,
    'md': 12,
    'lg': 16,
    'xl': 24,
}

CARD_RADIUS = 10
CARD_BORDER_WIDTH = 1
CARD_RELIEF = 'solid'

FONT = {
    'title': ('Segoe UI', 11, 'bold'),
    'body': ('Segoe UI', 10),
    'small': ('Segoe UI', 9),
    'number': ('Segoe UI', 22, 'bold'),
}

SECTION_GAP = SPACING['lg']
CARD_GAP = SPACING['md']
MIN_WINDOW_SIZE = (1100, 700)


def pad(all: int = SPACING['md']):
    return (all, all)


def make_section(parent, title: str):
    section = ttk.Frame(parent, style='Card.TFrame', padding=pad(SPACING['lg']))
    section.grid_columnconfigure(0, weight=1)

    title_label = ttk.Label(section, text=title, font=FONT['title'])
    title_label.grid(row=0, column=0, sticky='w')

    content = ttk.Frame(section)
    content.grid(row=1, column=0, sticky='nsew', pady=(SPACING['md'], 0))
    content.grid_columnconfigure(0, weight=1)
    section.content = content
    return section, title_label


def make_card(
    parent,
    title: str,
    value,
    icon: str | None = None,
    subtitle=None,
    style: str = 'secondary',
    badge_text: str | None = None,
    badge_style: str = 'info',
):
    card = ttk.Frame(parent, bootstyle=style, style='Card.TFrame', padding=pad(SPACING['md']))
    card.grid_columnconfigure(0, weight=1)

    top = ttk.Frame(card)
    top.grid(row=0, column=0, sticky='ew')
    top.grid_columnconfigure(1, weight=1)
    if icon:
        ttk.Label(top, text=icon, font=FONT['body']).grid(row=0, column=0, sticky='w', padx=(0, SPACING['sm']))
    ttk.Label(top, text=title, font=FONT['body']).grid(row=0, column=1, sticky='w')
    if badge_text:
        badge = ttk.Label(top, text=badge_text, bootstyle=badge_style, padding=(SPACING['sm'], SPACING['xs']))
        badge.grid(row=0, column=2, sticky='e')
        card.badge_label = badge
    card.top_frame = top

    value_label = ttk.Label(card, textvariable=value if isinstance(value, tk.Variable) else None, text='' if isinstance(value, tk.Variable) else str(value), font=FONT['number'])
    value_label.grid(row=1, column=0, sticky='w', pady=(SPACING['sm'], 0))

    if subtitle:
        subtitle_label = ttk.Label(
            card,
            textvariable=subtitle if isinstance(subtitle, tk.Variable) else None,
            text='' if isinstance(subtitle, tk.Variable) else str(subtitle),
            font=FONT['small'],
        )
        subtitle_label.grid(row=2, column=0, sticky='w', pady=(SPACING['xs'], 0))
        card.subtitle_label = subtitle_label

    return card
