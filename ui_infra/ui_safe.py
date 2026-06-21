import tkinter as tk


def widget_exists(widget):
    if not widget or not hasattr(widget, 'winfo_exists'):
        return False
    try:
        return int(widget.winfo_exists()) == 1
    except tk.TclError:
        return False


def safe_notebook_tabs(notebook):
    if not widget_exists(notebook):
        return []
    try:
        return list(notebook.tabs())
    except tk.TclError:
        return []


def safe_notebook_select(notebook):
    if not widget_exists(notebook):
        return ''
    try:
        return notebook.select()
    except tk.TclError:
        return ''


def safe_get_current_tab_name(notebook, tab_id_map):
    selected = safe_notebook_select(notebook)
    if not selected:
        return None
    for tab_name, tab_id in (tab_id_map or {}).items():
        if tab_id == selected:
            return tab_name
    return None


def safe_configure(widget, **kwargs):
    if widget_exists(widget):
        try:
            widget.configure(**kwargs)
        except tk.TclError:
            pass


def safe_get(widget, default=''):
    if widget_exists(widget):
        try:
            return widget.get()
        except tk.TclError:
            return default
    return default


def safe_set_var(var, value):
    try:
        var.set(value)
    except Exception:
        pass
