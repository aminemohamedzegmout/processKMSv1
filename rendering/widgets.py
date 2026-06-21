import io
import os
import threading
import time
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk, ImageDraw
from database import get_connection
from rendering.graph import generate_graph, generate_bpmn, generate_institution_bpmn

# for zooming
try:
    RESAMPLE = Image.LANCZOS
except AttributeError:
    RESAMPLE = Image.Resampling.LANCZOS

class Tooltip:
    def __init__(self, widget, text, delay=400):
        self.widget, self.text, self.delay = widget, text, delay
        self.tip, self.id = None, None
        widget.bind("<Enter>", self.schedule)
        widget.bind("<Leave>", self.hide)
    def schedule(self, _e=None):
        self.unschedule()
        self.id = self.widget.after(self.delay, self.show)
    def unschedule(self):
        if self.id:
            self.widget.after_cancel(self.id)
            self.id = None
    def show(self):
        if self.tip: return
        x = self.widget.winfo_rootx()+20
        y = self.widget.winfo_rooty()+self.widget.winfo_height()+4
        self.tip = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(tw, text=self.text,
                       bg="#ffffe0", relief=tk.SOLID, bd=1,
                       padx=4, pady=2)
        lbl.pack()
    def hide(self, _e=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None
        self.unschedule()

def async_render(app, canvas, render_fn, *args, loading_text='Rendering…', on_error=None, on_success=None):
    viewer = getattr(app, '_viewer_for_canvas', lambda _c: None)(canvas)
    if viewer is not None:
        viewer.show_message(loading_text)
    else:
        canvas.delete('all')
        w, h = canvas.winfo_width() // 2, canvas.winfo_height() // 2
        canvas.create_text(w, h, text=loading_text, font=("Segoe UI", 14), fill="gray")

    result = {'done': False, 'img': None, 'err': None}

    def _resolve_render_path(path):
        if os.path.exists(path):
            return path
        if not os.path.splitext(path)[1]:
            png_path = f"{path}.png"
            if os.path.exists(png_path):
                return png_path
        return path

    def worker():
        try:
            out = render_fn(*args)
            if isinstance(out, str):
                path = _resolve_render_path(out)
                if not os.path.exists(path):
                    time.sleep(0.05)
                    retry = render_fn(*args)
                    if isinstance(retry, str):
                        path = _resolve_render_path(retry)
                    else:
                        out = retry
                if isinstance(out, str):
                    with Image.open(path) as tmp:
                        result['img'] = tmp.copy()
                else:
                    result['img'] = out
            else:
                result['img'] = out
        except Exception as exc:
            result['err'] = exc
        finally:
            result['done'] = True

    def finish():
        err = result['err']
        img = result['img']
        if err is not None:
            if viewer is not None:
                viewer.show_message(f"Error: {err}")
            else:
                canvas.delete('all')
                w, h = canvas.winfo_width() // 2, canvas.winfo_height() // 2
                canvas.create_text(w, h, text=f"Error: {err}", font=("Segoe UI", 12), fill="red")
            if on_error is not None:
                on_error(err)
            return
        if viewer is not None:
            viewer.set_image(img)
            if on_success is not None:
                on_success(img)
        else:
            canvas.delete('all')
            w, h = max(1, canvas.winfo_width()), max(1, canvas.winfo_height())
            tk_img = ImageTk.PhotoImage(img.resize((w, h), RESAMPLE))
            canvas.image = tk_img
            canvas.create_image(0, 0, anchor='nw', image=tk_img)
            if on_success is not None:
                on_success(img)

    def poll_worker():
        try:
            if not app.winfo_exists() or not canvas.winfo_exists():
                return
        except tk.TclError:
            return
        if result['done']:
            finish()
            return
        app.after(40, poll_worker)

    threading.Thread(target=worker, daemon=True).start()
    app.after(40, poll_worker)


class DisabledTooltipWrapper:
    """Hover proxy so tooltips still show for disabled buttons."""

    def __init__(self, button, text=''):
        self.button = button
        self._text = text
        self._overlay = tk.Label(button.master, text='', bd=0, highlightthickness=0, cursor='question_arrow')
        self._overlay_tip = Tooltip(self._overlay, text)
        self._button_tip = Tooltip(button, text)
        button.bind('<Configure>', self._sync_overlay, add='+')
        button.master.bind('<Configure>', self._sync_overlay, add='+')

    @property
    def text(self):
        return self._text

    @text.setter
    def text(self, value):
        self._text = value
        self._overlay_tip.text = value
        self._button_tip.text = value

    def set_enabled(self, enabled):
        if enabled:
            self._overlay.place_forget()
            self._overlay_tip.hide()
            return
        self._sync_overlay()

    def _sync_overlay(self, _event=None):
        blocked = bool((getattr(self.button, '_blocked_reason', '') or '').strip())
        if not blocked:
            self._overlay.place_forget()
            return
        self.button.update_idletasks()
        self._overlay.place(x=self.button.winfo_x(), y=self.button.winfo_y(), width=self.button.winfo_width(), height=self.button.winfo_height())
        try:
            self._overlay.lift()
        except tk.TclError:
            pass


def _wheel_units_from_event(event):
    if getattr(event, 'delta', 0) == 0:
        return 0
    units = int(-event.delta / 120)
    return units if units != 0 else (-1 if event.delta > 0 else 1)


def _scroll_target(target, units, horizontal=False, event=None):
    if units == 0:
        return
    if hasattr(target, 'handle_mousewheel_event'):
        target.handle_mousewheel_event(units=units, horizontal=horizontal, event=event)
        return
    if horizontal and hasattr(target, 'xview_scroll'):
        target.xview_scroll(units, 'units')
        return
    if hasattr(target, 'yview_scroll'):
        target.yview_scroll(units, 'units')


def bind_mousewheel(widget, scroll_target):
    root = widget.winfo_toplevel()

    if not getattr(root, '_wheel_dispatch_installed', False):
        root._active_mousewheel_target = None

        def _dispatch_vertical(event):
            target = getattr(root, '_active_mousewheel_target', None)
            if target is None:
                return
            units = _wheel_units_from_event(event)
            if units == 0 and getattr(event, 'num', None) in (4, 5):
                units = -1 if event.num == 4 else 1
            _scroll_target(target, units, horizontal=False, event=event)
            return 'break'

        def _dispatch_horizontal(event):
            target = getattr(root, '_active_mousewheel_target', None)
            if target is None:
                return
            units = _wheel_units_from_event(event)
            _scroll_target(target, units, horizontal=True, event=event)
            return 'break'

        root.bind_all('<MouseWheel>', _dispatch_vertical, add='+')
        root.bind_all('<Button-4>', _dispatch_vertical, add='+')
        root.bind_all('<Button-5>', _dispatch_vertical, add='+')
        root.bind_all('<Shift-MouseWheel>', _dispatch_horizontal, add='+')
        root._wheel_dispatch_installed = True

    def _set_active(_event=None):
        root._active_mousewheel_target = scroll_target

    def _clear_active(_event=None):
        pointer = root.winfo_containing(root.winfo_pointerx(), root.winfo_pointery())
        while pointer is not None:
            if pointer is widget:
                return
            pointer = pointer.master
        if getattr(root, '_active_mousewheel_target', None) is scroll_target:
            root._active_mousewheel_target = None

    def _bind_scope(node):
        bound_targets = getattr(node, '_mousewheel_targets', set())
        if scroll_target not in bound_targets:
            node.bind('<Enter>', _set_active, add='+')
            node.bind('<Leave>', _clear_active, add='+')
            bound_targets.add(scroll_target)
            node._mousewheel_targets = bound_targets
        for child in node.winfo_children():
            _bind_scope(child)

    _bind_scope(widget)


class ImageCanvasViewer(ttk.Frame):
    def __init__(
        self,
        master,
        bg='#ffffff',
        show_toolbar=True,
        enable_mousewheel=True,
        show_scrollbars=True,
        fit_scale_cap=None,
    ):
        super().__init__(master)
        self._mode = 'fit'
        self._orig_image = None
        self._display_image = None
        self._tk_image = None
        self._scale = 1.0
        self._resize_after_id = None
        self._fit_scale_cap = fit_scale_cap
        self._placeholder_text = None

        next_row = 0
        if show_toolbar:
            toolbar = ttk.Frame(self)
            toolbar.grid(row=0, column=0, sticky='ew')
            ttk.Button(toolbar, text='Fit', width=7, command=self.fit_to_window).pack(side=tk.LEFT, padx=(0, 4))
            ttk.Button(toolbar, text='100%', width=7, command=lambda: self.set_zoom(1.0)).pack(side=tk.LEFT, padx=4)
            ttk.Button(toolbar, text='Zoom +', width=8, command=lambda: self.set_zoom(self._scale * 1.1)).pack(side=tk.LEFT, padx=4)
            ttk.Button(toolbar, text='Zoom -', width=8, command=lambda: self.set_zoom(self._scale * 0.9)).pack(side=tk.LEFT, padx=4)
            ttk.Button(toolbar, text='Reset pan', width=10, command=self.reset_pan).pack(side=tk.LEFT, padx=4)
            next_row = 1

        body = ttk.Frame(self)
        body.grid(row=next_row, column=0, sticky='nsew')
        body.rowconfigure(0, weight=1)
        body.columnconfigure(0, weight=1)
        self.rowconfigure(next_row, weight=1)
        self.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(body, bg=bg, highlightthickness=0)
        self.v_scroll = ttk.Scrollbar(body, orient='vertical', command=self.canvas.yview)
        self.h_scroll = ttk.Scrollbar(body, orient='horizontal', command=self.canvas.xview)
        self.canvas.configure(yscrollcommand=self.v_scroll.set, xscrollcommand=self.h_scroll.set)
        self.canvas.grid(row=0, column=0, sticky='nsew')
        if show_scrollbars:
            self.v_scroll.grid(row=0, column=1, sticky='ns')
            self.h_scroll.grid(row=1, column=0, sticky='ew')

        self._img_id = self.canvas.create_image(0, 0, anchor='nw')
        self.canvas.bind('<Configure>', self.on_resize)
        self.canvas.bind('<ButtonPress-1>', self._on_pan_start)
        self.canvas.bind('<B1-Motion>', self._on_pan_drag)
        if enable_mousewheel:
            bind_mousewheel(self, self)

    def set_canvas_bg(self, color):
        try:
            if int(self.winfo_exists()) != 1 or int(self.canvas.winfo_exists()) != 1:
                return
            self.canvas.configure(bg=color)
        except tk.TclError:
            # Widget can be destroyed while theme repaint is in-flight.
            return

    def set_image(self, pil_image):
        self._orig_image = pil_image
        self._placeholder_text = None
        self._mode = 'fit'
        self.fit_to_window()

    def show_message(self, text):
        self._orig_image = None
        self._display_image = None
        self._tk_image = None
        self._placeholder_text = text
        self._render_placeholder()

    def _render_placeholder(self):
        text = self._placeholder_text
        if text is None:
            return
        # Force layout so winfo_width/height return real sizes the first time
        # the placeholder is drawn (otherwise canvas reports width=1 and the
        # centred text gets clipped against the left edge).
        try:
            self.canvas.update_idletasks()
        except tk.TclError:
            return
        c_w = self.canvas.winfo_width()
        c_h = self.canvas.winfo_height()
        w = max(100, c_w // 2)
        h = max(40, c_h // 2)
        self.canvas.delete('all')
        self.canvas.create_text(w, h, text=text, font=('Segoe UI', 12), fill='gray')
        self.canvas.configure(scrollregion=(0, 0, max(1, c_w), max(1, c_h)))

    def fit_to_window(self):
        if self._orig_image is None:
            return
        self._mode = 'fit'
        c_w = max(1, self.canvas.winfo_width())
        c_h = max(1, self.canvas.winfo_height())
        i_w, i_h = self._orig_image.size
        if i_w <= 0 or i_h <= 0:
            return
        fit_scale = max(0.05, min((c_w / i_w), (c_h / i_h)) * 0.98)
        if self._fit_scale_cap is not None:
            fit_scale = min(float(self._fit_scale_cap), fit_scale)
        self._scale = fit_scale
        self._render_at_scale(self._scale)

    def set_zoom(self, scale):
        if self._orig_image is None:
            return
        self._mode = 'manual'
        self._scale = max(0.2, min(6.0, scale))
        self._render_at_scale(self._scale)

    def reset_pan(self):
        self.canvas.xview_moveto(0)
        self.canvas.yview_moveto(0)

    def on_resize(self, _event=None):
        if self._orig_image is None:
            if self._placeholder_text is not None:
                self._render_placeholder()
            return
        if self._mode != 'fit':
            return
        if self._resize_after_id:
            self.after_cancel(self._resize_after_id)
        self._resize_after_id = self.after(150, self.fit_to_window)

    def _render_at_scale(self, scale):
        i_w, i_h = self._orig_image.size
        n_w = max(1, int(i_w * scale))
        n_h = max(1, int(i_h * scale))
        old_x = self.canvas.xview()[0] if self._mode == 'manual' else None
        old_y = self.canvas.yview()[0] if self._mode == 'manual' else None
        self._display_image = self._orig_image.resize((n_w, n_h), RESAMPLE)
        self._tk_image = ImageTk.PhotoImage(self._display_image)
        self.canvas.delete('all')
        if self._mode == 'fit':
            c_w = max(1, self.canvas.winfo_width())
            c_h = max(1, self.canvas.winfo_height())
            x0 = max((c_w - n_w) // 2, 0)
            y0 = max((c_h - n_h) // 2, 0)
            self._img_id = self.canvas.create_image(x0, y0, image=self._tk_image, anchor='nw')
            self.canvas.configure(scrollregion=(0, 0, max(c_w, x0 + n_w), max(c_h, y0 + n_h)))
            self.canvas.xview_moveto(0)
            self.canvas.yview_moveto(0)
            return

        self._img_id = self.canvas.create_image(0, 0, image=self._tk_image, anchor='nw')
        self.canvas.configure(scrollregion=(0, 0, n_w, n_h))
        if old_x is not None and old_y is not None:
            self.canvas.xview_moveto(old_x)
            self.canvas.yview_moveto(old_y)

    def handle_mousewheel_event(self, units, horizontal=False, event=None):
        if self._orig_image is None:
            return
        event_state = getattr(event, 'state', 0) if event is not None else 0
        ctrl_pressed = bool(event_state & 0x0004)

        if horizontal:
            self.canvas.xview_scroll(units, 'units')
            return

        if ctrl_pressed:
            factor = 1.1 if units < 0 else 0.9
            self.set_zoom(self._scale * factor)
            return

        self.canvas.yview_scroll(units, 'units')


    def _on_pan_start(self, event):
        self.canvas.scan_mark(event.x, event.y)

    def _on_pan_drag(self, event):
        self.canvas.scan_dragto(event.x, event.y, gain=1)
