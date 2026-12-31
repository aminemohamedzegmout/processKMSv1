"""Translate read-only choices without persisting their display strings."""

import tkinter as tk
from tkinter import ttk

from ui_infra.localization import STATUS_KEY_BY_CODE


def governance_labels(codes, tr):
    return {
        code: tr(STATUS_KEY_BY_CODE.get(code, 'governance.option.' + code.lower()), default=code)
        for code in codes
    }


def choice_combo(parent, code_var, labels, **kwargs):
    """Keep the canonical code in the model and expose the translated label in Tk."""
    codes = {label: code for code, label in labels.items()}
    if len(codes) != len(labels):
        raise ValueError('Choice labels must distinguish different options')
    display = tk.StringVar(master=parent, value=labels.get(code_var.get(), code_var.get()))
    combo = ttk.Combobox(parent, textvariable=display, values=list(codes), state='readonly', **kwargs)

    def show_code(*_):
        text = labels.get(code_var.get(), code_var.get())
        if display.get() != text:
            display.set(text)

    def choose_code(*_):
        # Dynamic actor/group choices are already labelled with their numeric ID.
        # Only the leading All/None option needs translation in these lists.
        value = codes.get(display.get(), display.get())
        if code_var.get() != value:
            code_var.set(value)

    to_label = code_var.trace_add('write', show_code)
    to_code = display.trace_add('write', choose_code)

    def detach(_event):
        code_var.trace_remove('write', to_label)
        display.trace_remove('write', to_code)

    combo.bind('<Destroy>', detach, add='+')
    return combo
