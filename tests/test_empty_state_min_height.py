"""Regression test for create_empty_state minimum height.

The placeholder uses ``place()`` to position the inner icon/message frame.
``place()`` does not propagate the inner size to its parent, so when the
empty-state container is gridded inside a parent whose row height is
determined by its children's natural heights (e.g. inside a
ScrollableFrame), the container would collapse to zero pixels and the
icon/message would never become visible. The container must therefore
reserve a minimum natural height of its own.
"""
import pytest

pytest.importorskip('tkinter', reason='tkinter not available in this environment')

import tkinter as tk
from tkinter import ttk

from ui_components.design_system import create_empty_state
from ui_components.scrollable_frame import ScrollableFrame


def _pump(root, n=10):
    for _ in range(n):
        root.update_idletasks()
        root.update()


def test_empty_state_visible_inside_scrollable_frame():
    root = tk.Tk()
    try:
        root.geometry('800x600')
        scroll = ScrollableFrame(root)
        scroll.pack(fill='both', expand=True)

        scroll.content.grid_columnconfigure(0, weight=1)
        scroll.content.grid_rowconfigure(1, weight=1)
        ttk.Label(scroll.content, text='Title').grid(row=0, column=0, sticky='w')

        empty = create_empty_state(
            scroll.content,
            icon='X',
            message_key='unused.key',
        )
        empty.grid(row=1, column=0, sticky='nsew')

        _pump(root, 20)
        assert empty.winfo_height() >= 100, (
            f'empty state collapsed to height={empty.winfo_height()} '
            'inside ScrollableFrame; placeholder content would be invisible'
        )
    finally:
        root.destroy()


def test_empty_state_visible_with_top_anchor_inside_scrollable_frame():
    root = tk.Tk()
    try:
        root.geometry('800x600')
        scroll = ScrollableFrame(root)
        scroll.pack(fill='both', expand=True)
        scroll.content.grid_columnconfigure(0, weight=1)

        empty = create_empty_state(
            scroll.content,
            icon='X',
            message_key='unused.key',
            anchor='top',
        )
        empty.grid(row=0, column=0, sticky='nsew')

        _pump(root, 20)
        assert empty.winfo_height() >= 100, (
            f'empty state (anchor=top) collapsed to height={empty.winfo_height()}'
        )
    finally:
        root.destroy()
