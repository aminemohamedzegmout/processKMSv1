"""Shared UI primitives (action bars, status badges, indicators).

# DARK MODE COMPLIANCE RULE:
# Every helper in this module MUST fetch colors from the active ttk theme,
# never hardcode hex values. Use ttk.Style().lookup() or
# ui_components.design_system.get_theme_color(). Treeviews, Entries,
# Buttons styled with custom backgrounds, chip pills, and any rendered
# icon backgrounds are common sources of dark-mode bugs. When adding a
# new helper, test it in BOTH light and dark mode before merging.
"""
import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import ttkbootstrap as tb

try:
    from rendering.widgets import Tooltip as _ExistingTooltip
except Exception:
    _ExistingTooltip = None

PRIMARY_DARK = '#0d8f6f'


_TOOLTIP_REGISTRY = {}


def _resolve_translator(widget):
    try:
        top = widget.winfo_toplevel() if hasattr(widget, 'winfo_toplevel') else None
    except Exception:
        top = None
    translator = getattr(top, 'tr', None) if top is not None else None
    if callable(translator):
        return translator
    return lambda key, default=None, **kw: (default if default is not None else key).format(**kw) if kw else (default if default is not None else key)


def _normalize_hex(value, fallback='#000000'):
    raw = (value or '').strip()
    if not raw.startswith('#'):
        return fallback
    hex_part = raw[1:]
    if len(hex_part) == 3:
        hex_part = ''.join(ch * 2 for ch in hex_part)
    if len(hex_part) != 6:
        return fallback
    try:
        int(hex_part, 16)
    except ValueError:
        return fallback
    return f'#{hex_part.lower()}'


def blend(hex1, hex2, t):
    c1 = _normalize_hex(hex1)
    c2 = _normalize_hex(hex2)
    t = max(0.0, min(1.0, float(t)))

    def _parts(color):
        return tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))

    rgb1 = _parts(c1)
    rgb2 = _parts(c2)
    mixed = tuple(int(round((1.0 - t) * a + t * b)) for a, b in zip(rgb1, rgb2))
    return f'#{mixed[0]:02x}{mixed[1]:02x}{mixed[2]:02x}'


def build_kms_button_styles(style: tb.Style):
    colors = style.colors
    fg = _normalize_hex(getattr(colors, 'fg', '#0f172a'), '#0f172a')
    bg = _normalize_hex(getattr(colors, 'bg', '#ffffff'), '#ffffff')
    primary = _normalize_hex(getattr(colors, 'primary', '#0d6efd'), '#0d6efd')
    success = _normalize_hex(getattr(colors, 'success', '#198754'), '#198754')
    danger = _normalize_hex(getattr(colors, 'danger', '#dc3545'), '#dc3545')

    muted_bg = blend(bg, fg, 0.12)
    muted_fg = blend(fg, bg, 0.55)
    muted_border = blend(fg, bg, 0.75)

    definitions = {
        'KMS.Primary.TButton': {
            'fg': '#ffffff',
            'bg': primary,
            'active_bg': blend(primary, '#000000', 0.10),
            'border': blend(primary, '#000000', 0.18),
        },
        'KMS.Success.TButton': {
            'fg': '#ffffff',
            'bg': success,
            'active_bg': blend(success, '#000000', 0.10),
            'border': blend(success, '#000000', 0.18),
        },
        'KMS.Danger.TButton': {
            'fg': '#ffffff',
            'bg': danger,
            'active_bg': blend(danger, '#000000', 0.10),
            'border': blend(danger, '#000000', 0.18),
        },
        'KMS.Muted.TButton': {
            'fg': muted_fg,
            'bg': muted_bg,
            'active_bg': blend(muted_bg, fg, 0.06),
            'border': muted_border,
        },
    }

    for style_name, tone in definitions.items():
        style.configure(
            style_name,
            foreground=tone['fg'],
            background=tone['bg'],
            bordercolor=tone['border'],
            darkcolor=tone['bg'],
            lightcolor=tone['bg'],
            focuscolor=tone['bg'],
            relief='flat',
            padding=(10, 6),
        )
        style.map(
            style_name,
            foreground=[('pressed', tone['fg']), ('active', tone['fg']), ('!disabled', tone['fg'])],
            background=[('pressed', tone['active_bg']), ('active', tone['active_bg']), ('!disabled', tone['bg'])],
            bordercolor=[('pressed', tone['border']), ('active', tone['border']), ('!disabled', tone['border'])],
            relief=[('pressed', 'flat'), ('active', 'flat'), ('!disabled', 'flat')],
        )


class _SimpleTooltip:
    def __init__(self, widget, text='', delay=350):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.tip = None
        self._after_id = None
        widget.bind('<Enter>', self._schedule, add='+')
        widget.bind('<Leave>', self.hide, add='+')

    def _schedule(self, _event=None):
        self._unschedule()
        self._after_id = self.widget.after(self.delay, self.show)

    def _unschedule(self):
        if self._after_id:
            self.widget.after_cancel(self._after_id)
            self._after_id = None

    def show(self):
        if self.tip or not self.text:
            return
        x = self.widget.winfo_rootx() + 16
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.tip = tip = tk.Toplevel(self.widget)
        tip.wm_overrideredirect(True)
        tip.wm_geometry(f'+{x}+{y}')
        tk.Label(tip, text=self.text, bg='#ffffe0', relief='solid', bd=1, padx=4, pady=2).pack()

    def hide(self, _event=None):
        if self.tip:
            self.tip.destroy()
            self.tip = None
        self._unschedule()


def set_tooltip(btn, text):
    if btn is None:
        return None
    tip = _TOOLTIP_REGISTRY.get(btn)
    if tip is None:
        tip_cls = _ExistingTooltip or _SimpleTooltip
        tip = tip_cls(btn, text or '')
        _TOOLTIP_REGISTRY[btn] = tip
    else:
        tip.text = text or ''
    return tip


def _action_button_palette(theme, dark_mode=False):
    disabled_bg = '#334155' if dark_mode else '#cbd5e1'
    disabled_fg = '#e2e8f0' if dark_mode else '#334155'
    return {
        'primary': {'bg': theme['accent_bg'], 'fg': '#ffffff', 'active_bg': PRIMARY_DARK, 'active_fg': '#ffffff'},
        'secondary': {'bg': theme['panel2'], 'fg': theme['fg'], 'active_bg': theme['panel2'], 'active_fg': theme['fg']},
        'danger': {'bg': '#c24141', 'fg': '#ffffff', 'active_bg': '#a13737', 'active_fg': '#ffffff'},
        'muted': {'bg': theme['panel2'], 'fg': theme['muted_fg'], 'active_bg': theme['panel2'], 'active_fg': theme['muted_fg']},
        'disabled_bg': disabled_bg,
        'disabled_fg': disabled_fg,
    }


def set_btn_state(btn, enabled: bool, kind='primary', reason: str = '', theme=None, dark_mode=False):
    set_button_enabled(btn, enabled, kind=kind, reason=reason, theme=theme, dark_mode=dark_mode)


def set_button_enabled(btn, enabled: bool, kind='primary', reason: str = '', theme=None, dark_mode=False):
    apply_button_state(btn, enabled, kind=kind, reason=reason, theme=theme, dark_mode=dark_mode)


def apply_button_state(btn, enabled: bool, kind='primary', reason: str = '', theme=None, dark_mode=False):
    if btn is None:
        return
    theme = theme or {'accent_bg': '#10a37f', 'panel2': '#e2e8f0', 'fg': '#0f172a', 'muted_fg': '#475569'}
    palette = _action_button_palette(theme, dark_mode=dark_mode)
    tone = palette.get(kind, palette['primary'])
    muted_tone = palette['muted']
    blocked_reason = (reason or '').strip() if not enabled else None
    btn._blocked_reason = blocked_reason
    if isinstance(btn, tk.Button):
        if enabled:
            btn.configure(state='normal', cursor='hand2', bg=tone['bg'], fg=tone['fg'], activebackground=tone['active_bg'], activeforeground=tone['active_fg'], disabledforeground=palette['disabled_fg'])
        else:
            btn.configure(state='normal', cursor='arrow', bg=muted_tone['bg'], fg=muted_tone['fg'], activebackground=muted_tone['bg'], activeforeground=muted_tone['fg'], disabledforeground=palette['disabled_fg'])
        if blocked_reason:
            set_tooltip(btn, blocked_reason)
        return
    kind_to_style = {
        'primary': 'KMS.Primary.TButton',
        'success': 'KMS.Success.TButton',
        'danger': 'KMS.Danger.TButton',
        'secondary': 'KMS.Primary.TButton',
        'warning': 'KMS.Danger.TButton',
    }
    target_style = kind_to_style.get(kind, 'KMS.Primary.TButton') if enabled else 'KMS.Muted.TButton'
    btn.configure(style=target_style)
    btn.configure(state='normal', cursor='hand2' if enabled else 'arrow', takefocus=1 if enabled else 0)
    if blocked_reason:
        set_tooltip(btn, blocked_reason)


def guarded_command(btn, real_handler, blocked_handler=None, tr=None):
    def _wrapped(*args, **kwargs):
        reason = (getattr(btn, '_blocked_reason', '') or '').strip()
        if reason:
            if callable(blocked_handler):
                blocked_handler(reason)
            else:
                def _fallback_tr(key, default=None, **kw):
                    top = btn.winfo_toplevel() if hasattr(btn, 'winfo_toplevel') else None
                    translator = getattr(top, 'tr', None)
                    if callable(translator):
                        return translator(key, default=default, **kw)
                    return default or key
                _tr = tr or _fallback_tr
                messagebox.showinfo(_tr('my_work.dialog.action_unavailable_title', default='Action unavailable'), reason)
            return
        return real_handler(*args, **kwargs)
    return _wrapped


def build_action_bar(parent, theme, buttons_spec, dark_mode=False):
    bar = tb.Frame(parent)
    bar.pack(fill='x')
    buttons = {}
    for idx, spec in enumerate(buttons_spec):
        btn = tb.Button(bar, text=spec['text'], command=spec['command'])
        btn.pack(side=tk.LEFT, padx=(0 if idx == 0 else 8, 0), pady=0)
        set_btn_state(btn, True, kind=spec.get('kind', 'primary'), theme=theme, dark_mode=dark_mode)
        buttons[spec['name']] = btn
    buttons['_action_bar'] = bar
    return buttons


def apply_actionbar_theme(action_bar, theme):
    _ = (action_bar, theme)


def render_status_badge(container, status, editable: bool, unsaved: bool, theme, tr_status=None, tr=None):
    tr_status = tr_status or (lambda value: value)
    tr = tr or (lambda key, default=None: default or key)
    status_label = tr_status(status)
    if unsaved:
        text = f"{status_label.upper()} ({tr('badge.unsaved', default='unsaved')}) — {tr('badge.save_to_create', default='click Save to create record')}"
        fg, bg = theme['warning_fg'], theme['panel2']
    elif status == 'Published':
        text = f"{tr_status('Published').upper()} — {tr('badge.read_only', default='read-only')}"
        fg, bg = '#ffffff', theme['accent_bg']
    elif status in ('Under Review',):
        text = f"{tr_status('Under Review').upper()} — {tr('badge.locked', default='locked')}"
        fg, bg = theme['warning_fg'], theme['panel2']
    elif status in ('Retired', 'Superseded'):
        text = f"{status_label.upper()} — {tr('status.archived', default='archived')}"
        fg, bg = theme['muted_fg'], theme['panel2']
    else:
        text = f"{tr_status('Draft').upper()} — {tr('badge.editable', default='editable') if editable else tr('badge.read_only', default='read-only')}"
        if editable:
            fg, bg = '#ffffff', theme['accent_bg']
        else:
            fg, bg = theme['muted_fg'], theme['panel2']
    container.configure(text=text, fg=fg, bg=bg)


def compute_missing_prereqs(owner, validator, effective_date, tr=None):
    resolver = tr or (lambda key, default=None, **kw: default if default is not None else key)
    missing = []
    if not owner:
        missing.append(resolver('shared_ui.prereq.owner', default='Owner'))
    if not validator:
        missing.append(resolver('shared_ui.prereq.validator', default='Validator'))
    if not effective_date:
        missing.append(resolver('shared_ui.prereq.effective_date', default='Effective Date'))
    return missing


def compute_next_step(entity_type, status, role, missing_fields, tr=None):
    _ = (entity_type, missing_fields)
    resolver = tr or (lambda key, default=None, **kw: (default if default is not None else key).format(**kw) if kw else (default if default is not None else key))
    if role == 'Viewer':
        return resolver('shared_ui.guidance.view_only', default='View-only. Ask Admin to grant edit access.')
    if status == 'Published':
        return resolver('shared_ui.guidance.use_new_version', default='Use Create New Version to edit.')
    if status == 'Draft':
        if role in ('Admin', 'Editor'):
            return (
                resolver('shared_ui.guidance.next_resolution_steps', default='Next: write resolution steps, then Submit for Review.')
                if entity_type == 'adr'
                else resolver('shared_ui.guidance.next_add_tasks', default='Next: add tasks, then Submit for Review.')
            )
        return resolver('shared_ui.guidance.read_only_state', default='Read-only state.')
    if status == 'Under Review':
        if role in ('Admin', 'Reviewer'):
            return resolver('shared_ui.guidance.next_approve_publish', default='Next: Approve Publish.')
        if missing_fields:
            return resolver('shared_ui.guidance.complete_prereqs', default='Next: complete publish prerequisites ({fields}), then Approve Publish.', fields=', '.join(missing_fields))
        return resolver('shared_ui.guidance.read_only_state', default='Read-only state.')
    return resolver('shared_ui.guidance.read_only_state', default='Read-only state.')


def update_badge_and_guidance(badge_widget, guidance_var, entity_type, status, role, missing_fields, editable, unsaved, theme):
    # The app (which owns ``tr``/``tr_status``) is the toplevel window, not the
    # badge's immediate ``master`` (that is just the containing frame). Using
    # ``master`` left ``tr`` as None and forced English status badges/guidance
    # even when the UI language was French.
    app = badge_widget.winfo_toplevel()
    tr_status = getattr(app, 'tr_status', None)
    tr = getattr(app, 'tr', None)
    render_status_badge(badge_widget, status, editable=editable, unsaved=unsaved, theme=theme, tr_status=tr_status, tr=tr)
    guidance_var.set(compute_next_step(entity_type, status, role, missing_fields, tr=tr))


def set_indicator(label_widget, ok: bool, theme):
    if label_widget is None:
        return
    try:
        if not bool(label_widget.winfo_exists()):
            return
    except (tk.TclError, RuntimeError):
        return
    tr = _resolve_translator(label_widget)
    label_text = tr('shared_ui.indicator.ok', default='ok') if ok else tr('shared_ui.indicator.missing', default='missing')
    try:
        label_widget.configure(text=label_text, fg=theme['success_fg'] if ok else theme['danger_fg'], bg=theme['panel'])
    except (tk.TclError, RuntimeError):
        return


def render_prereq_summary(summary_label, missing_list, theme=None):
    if summary_label is None:
        return
    try:
        if not bool(summary_label.winfo_exists()):
            return
    except (tk.TclError, RuntimeError):
        return
    theme = theme or {}
    tr = _resolve_translator(summary_label)
    try:
        if missing_list:
            summary_label.configure(text=tr('shared_ui.prereq.summary.missing', default='Publish prerequisites: missing {fields}', fields=', '.join(sorted(missing_list))))
            if theme:
                summary_label.configure(fg=theme['danger_fg'], bg=theme['panel'])
        else:
            summary_label.configure(text=tr('shared_ui.prereq.summary.ready', default='Publish prerequisites: ready'))
            if theme:
                summary_label.configure(fg=theme['success_fg'], bg=theme['panel'])
    except (tk.TclError, RuntimeError):
        return


def update_explain_panel(panel_widgets, current_user, entity, perm_results):
    if not panel_widgets:
        return
    txt = f"User: {current_user} | Entity: {entity.get('id', 'unsaved')}\n" + '\n'.join([f"{k}: {'Allowed' if v[0] else 'Denied'} — {v[1]}" for k, v in perm_results.items()])
    panel_widgets.get('text_var').set(txt)
