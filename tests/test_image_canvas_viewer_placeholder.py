"""Regression test for ImageCanvasViewer placeholder centering.

When ``show_message`` was called before the canvas had been laid out,
``winfo_width()`` returned 1 and the placeholder text was anchored at
x=100 (the floor in the original code), which clipped most of it past
the left edge of the canvas. The viewer must re-center the placeholder
when the canvas is resized.
"""
import pytest

pytest.importorskip('tkinter', reason='tkinter not available in this environment')

import tkinter as tk
from tkinter import ttk

from rendering.widgets import ImageCanvasViewer


def _find_text_item(canvas):
    for item in canvas.find_all():
        if canvas.type(item) == 'text':
            return item
    return None


def test_placeholder_recenters_on_canvas_resize():
    root = tk.Tk()
    try:
        root.geometry('1000x600')
        viewer = ImageCanvasViewer(root, show_toolbar=False)
        viewer.pack(fill='both', expand=True)

        viewer.show_message('Hello')

        for _ in range(20):
            root.update_idletasks()
            root.update()

        canvas_w = viewer.canvas.winfo_width()
        canvas_h = viewer.canvas.winfo_height()
        assert canvas_w > 200, f'canvas did not get a real width: {canvas_w}'

        text_id = _find_text_item(viewer.canvas)
        assert text_id is not None, 'placeholder text not drawn on canvas'

        x, y = viewer.canvas.coords(text_id)
        assert abs(x - canvas_w / 2) < 2, f'text x={x} not centered for canvas_w={canvas_w}'
        assert abs(y - canvas_h / 2) < 2, f'text y={y} not centered for canvas_h={canvas_h}'
    finally:
        root.destroy()


def test_set_image_clears_placeholder_state():
    root = tk.Tk()
    try:
        viewer = ImageCanvasViewer(root, show_toolbar=False)
        viewer.pack(fill='both', expand=True)
        viewer.show_message('placeholder')
        assert viewer._placeholder_text == 'placeholder'

        try:
            from PIL import Image
        except Exception:
            pytest.skip('Pillow not available')
        viewer.set_image(Image.new('RGB', (40, 40), 'white'))
        assert viewer._placeholder_text is None
    finally:
        root.destroy()
