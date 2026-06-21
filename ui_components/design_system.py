"""Reusable UI components providing a consistent visual language.

This module is the single source of truth for typography, spacing,
status badges, cards, banners, action bars and other building blocks
used across the application. All components are built on top of
ttkbootstrap so they inherit the active light/dark theme automatically.

# DARK MODE COMPLIANCE RULE:
# Every helper in this module MUST fetch colors from the active ttk theme,
# never hardcode hex values. Use ttk.Style().lookup() or get_theme_color().
# Treeviews, Entries, Buttons styled with custom backgrounds, chip pills,
# and any rendered icon backgrounds are common sources of dark-mode bugs.
# When adding a new helper, test it in BOTH light and dark mode before merging.
"""
from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, Callable, Iterable, List, Optional, Tuple

import ttkbootstrap as tb


# ---------------------------------------------------------------------------
# Theme-aware color lookup
# ---------------------------------------------------------------------------

# Fallback hex values when the active ttkbootstrap theme can't be queried
# (e.g. unit tests with no Tk root). Keys mirror the ttkbootstrap Colors API.
_THEME_FALLBACKS = {
    "bg": "#ffffff",
    "fg": "#212529",
    "primary": "#0d6efd",
    "secondary": "#6c757d",
    "success": "#198754",
    "info": "#0dcaf0",
    "warning": "#ffc107",
    "danger": "#dc3545",
    "light": "#f8f9fa",
    "dark": "#212529",
    "border": "#dee2e6",
    "selectbg": "#0d6efd",
    "selectfg": "#ffffff",
    "inputbg": "#ffffff",
    "inputfg": "#212529",
}


def get_theme_color(token: str, fallback: Optional[str] = None) -> str:
    """Return a color from the active ttkbootstrap theme.

    ``token`` is one of: ``bg``, ``fg``, ``primary``, ``secondary``,
    ``success``, ``info``, ``warning``, ``danger``, ``light``, ``dark``,
    ``border``, ``selectbg``, ``selectfg``, ``inputbg``, ``inputfg``.

    Falls back to ``fallback`` (or a sensible default) when the theme
    can't be queried — this keeps headless tests and early-startup paths
    safe.
    """
    default = fallback if fallback is not None else _THEME_FALLBACKS.get(token, "")
    try:
        style = tb.Style()
        colors = getattr(style, "colors", None)
        if colors is None:
            return default
        getter = getattr(colors, "get", None)
        if callable(getter):
            value = getter(token)
            if value:
                return str(value)
        attr = getattr(colors, token, None)
        if attr:
            return str(attr)
    except Exception:
        pass
    return default


def get_theme_palette() -> dict:
    """Return the full set of theme tokens used by the design system.

    Convenience wrapper around :func:`get_theme_color` so callers that
    need several values can grab them in a single call.
    """
    return {token: get_theme_color(token) for token in _THEME_FALLBACKS}


def is_dark_theme() -> bool:
    """Best-effort check whether the active theme is a dark theme.

    Compares the perceived luminance of the theme's background color
    against a midpoint. Falls back to ``False`` on failure.
    """
    bg = get_theme_color("bg", "#ffffff")
    try:
        hex_part = bg.lstrip("#")
        if len(hex_part) == 3:
            hex_part = "".join(ch * 2 for ch in hex_part)
        r, g, b = (int(hex_part[i:i + 2], 16) for i in (0, 2, 4))
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
        return luminance < 0.5
    except Exception:
        return False


def get_muted_foreground() -> str:
    """Return a muted text color that adapts to the active theme.

    Uses the theme's ``secondary`` token when it provides good contrast,
    otherwise blends ``fg`` toward ``bg`` as a fallback.
    """
    secondary = get_theme_color("secondary")
    if secondary:
        return secondary
    return "#6c757d"


def _shift_color(hex_color: str, amount: int) -> str:
    """Lighten (positive ``amount``) or darken (negative) ``hex_color``.

    Returns a new ``#rrggbb`` string. Falls back to ``hex_color`` on failure.
    """
    try:
        h = hex_color.lstrip("#")
        if len(h) == 3:
            h = "".join(ch * 2 for ch in h)
        r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
        r = max(0, min(255, r + amount))
        g = max(0, min(255, g + amount))
        b = max(0, min(255, b + amount))
        return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return hex_color


def get_chip_palette() -> dict:
    """Return a theme-aware color palette for chip / pill buttons.

    Inactive chips use a subtle muted background; active chips use the
    theme's primary/accent color with a contrasting foreground. The
    returned values adapt to both light and dark themes.
    """
    bg = get_theme_color("bg", "#ffffff")
    fg = get_theme_color("fg", "#212529")
    primary = get_theme_color("primary", "#0d6efd")
    selectfg = get_theme_color("selectfg", "#ffffff")
    if is_dark_theme():
        idle_bg = _shift_color(bg, 24)
        idle_hover = _shift_color(bg, 40)
    else:
        idle_bg = _shift_color(bg, -16)
        idle_hover = _shift_color(bg, -32)
    active_hover = _shift_color(primary, -20)
    return {
        "idle_bg": idle_bg,
        "idle_fg": fg,
        "idle_hover_bg": idle_hover,
        "active_bg": primary,
        "active_fg": selectfg,
        "active_hover_bg": active_hover,
    }


def style_chip_button(btn: tk.Misc, active: bool) -> None:
    """Paint a ``tk.Button`` chip with theme-aware idle / active colors.

    Use this from any place that renders a row of filter or tab chips
    backed by ``tk.Button``. Falls back silently if the widget is gone.
    """
    palette = get_chip_palette()
    try:
        if active:
            btn.configure(
                bg=palette["active_bg"],
                fg=palette["active_fg"],
                activebackground=palette["active_hover_bg"],
                activeforeground=palette["active_fg"],
            )
        else:
            btn.configure(
                bg=palette["idle_bg"],
                fg=palette["idle_fg"],
                activebackground=palette["idle_hover_bg"],
                activeforeground=palette["idle_fg"],
            )
    except tk.TclError:
        pass


def style_treeview_for_theme(tree: Optional[ttk.Treeview] = None) -> None:
    """Configure ``ttk.Treeview`` so rows render correctly in dark mode.

    ttkbootstrap's default styling does not always cascade to the
    Treeview row body and ``fieldbackground`` (the empty area below
    rows). This helper looks up the active theme's frame background,
    label foreground and selection colors and applies them to the
    global ``Treeview`` style — which means every Treeview in the
    application picks up the change.

    When a specific ``tree`` is passed, it also reapplies the alternating
    row tags ``oddrow`` / ``evenrow`` so any rows inserted before the
    theme switch repaint with the new shade.
    """
    try:
        style = tb.Style()
        # Resolve theme tokens. ttkbootstrap provides ``bg`` for the active
        # theme background — but we use ``ttk.Style().lookup('TFrame', ...)``
        # as a more authoritative source since it reflects whatever the
        # current ttk theme decided for frames.
        bg = style.lookup("TFrame", "background") or get_theme_color("bg", "#ffffff")
        fg = style.lookup("TLabel", "foreground") or get_theme_color("fg", "#212529")
        primary = get_theme_color("primary", "#0d6efd")
        selectfg = get_theme_color("selectfg", "#ffffff")
        # Heading: a slightly darker / lighter shade of the body so the
        # column header strip doesn't blur into the rows.
        if is_dark_theme():
            heading_bg = _shift_color(bg, 20)
            stripe_bg = _shift_color(bg, 12)
        else:
            heading_bg = _shift_color(bg, -12)
            stripe_bg = _shift_color(bg, -8)

        style.configure(
            "Treeview",
            background=bg,
            foreground=fg,
            fieldbackground=bg,
            bordercolor=bg,
            lightcolor=bg,
            darkcolor=bg,
        )
        style.map(
            "Treeview",
            background=[("selected", primary)],
            foreground=[("selected", selectfg)],
        )
        style.configure(
            "Treeview.Heading",
            background=heading_bg,
            foreground=fg,
            relief="flat",
        )
        style.map(
            "Treeview.Heading",
            background=[("active", _shift_color(heading_bg, 10 if is_dark_theme() else -10))],
        )

        if tree is not None:
            try:
                tree.tag_configure("oddrow", background=bg, foreground=fg)
                tree.tag_configure("evenrow", background=stripe_bg, foreground=fg)
            except tk.TclError:
                pass
    except Exception:
        pass


def style_entries_for_theme() -> None:
    """Configure ``ttk.Entry`` / ``ttk.Combobox`` for the active theme.

    Some custom Entry styles can leave ``fieldbackground`` hardcoded to
    a light value. This helper resets the ``TEntry`` and ``TCombobox``
    styles so input fields render correctly on dark themes.
    """
    try:
        style = tb.Style()
        bg = get_theme_color("inputbg") or style.lookup("TFrame", "background") or get_theme_color("bg", "#ffffff")
        fg = get_theme_color("inputfg") or style.lookup("TLabel", "foreground") or get_theme_color("fg", "#212529")
        style.configure(
            "TEntry",
            fieldbackground=bg,
            foreground=fg,
            insertcolor=fg,
        )
        style.map(
            "TEntry",
            fieldbackground=[("readonly", bg)],
            foreground=[("readonly", fg)],
        )
        style.configure(
            "TCombobox",
            fieldbackground=bg,
            foreground=fg,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("readonly", bg)],
            foreground=[("readonly", fg)],
            selectbackground=[("readonly", bg)],
            selectforeground=[("readonly", fg)],
        )
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Design tokens
# ---------------------------------------------------------------------------

TITLE_FONT = ("Segoe UI", 18, "bold")
SUBTITLE_FONT = ("Segoe UI", 11)
SECTION_FONT = ("Segoe UI", 13, "bold")
BODY_FONT = ("Segoe UI", 10)
SMALL_FONT = ("Segoe UI", 9)
METRIC_FONT = ("Segoe UI", 24, "bold")
ICON_FONT = ("Segoe UI", 24)

CARD_PAD = 16
SECTION_GAP = 20
PAGE_PAD_X = 24
PAGE_PAD_Y = 16
BUTTON_PAD_X = 4

STATUS_MAP = {
    "Draft": "info",
    "Brouillon": "info",
    "Under Review": "warning",
    "En revue": "warning",
    "Published": "success",
    "Publié": "success",
    "Retired": "secondary",
    "Retiré": "secondary",
    "Superseded": "secondary",
    "Remplacé": "secondary",
    "Overdue": "danger",
    "En retard": "danger",
    "Active": "success",
    "Actif": "success",
    "Open": "info",
    "Ouvert": "info",
    "Closed": "secondary",
    "Fermé": "secondary",
}

DESIGN_TOKENS = {
    "TITLE_FONT": TITLE_FONT,
    "SUBTITLE_FONT": SUBTITLE_FONT,
    "SECTION_FONT": SECTION_FONT,
    "BODY_FONT": BODY_FONT,
    "SMALL_FONT": SMALL_FONT,
    "METRIC_FONT": METRIC_FONT,
    "ICON_FONT": ICON_FONT,
    "CARD_PAD": CARD_PAD,
    "SECTION_GAP": SECTION_GAP,
    "PAGE_PAD_X": PAGE_PAD_X,
    "PAGE_PAD_Y": PAGE_PAD_Y,
    "BUTTON_PAD_X": BUTTON_PAD_X,
    "STATUS_MAP": STATUS_MAP,
}


_VALID_CARD_STYLES = {"default", "info", "success", "warning", "danger"}
_VALID_BANNER_LEVELS = {"info", "success", "warning", "danger"}
_BANNER_ICONS = {
    "info": "ℹ️",
    "success": "✅",
    "warning": "⚠️",
    "danger": "\U0001f534",
}


def _identity_tr(key: Optional[str], default: Optional[str] = None, **_: object) -> str:
    """Translator fallback used when no ``tr_func`` is supplied."""
    if key is None:
        return default or ""
    return default if default is not None else key


def _maybe_translate(tr_func: Optional[Callable[..., str]], key: Optional[str]) -> str:
    """Translate ``key`` if a translator was provided, else return the key."""
    if key is None:
        return ""
    if tr_func is None:
        return key
    try:
        return tr_func(key)
    except TypeError:
        return tr_func(key, key)


# ---------------------------------------------------------------------------
# Components
# ---------------------------------------------------------------------------


def create_page_header(
    parent: tk.Misc,
    title_key: str,
    subtitle_key: Optional[str],
    tr_func: Optional[Callable[..., str]] = None,
) -> ttk.Frame:
    """Create the standard page header (title + subtitle + separator).

    Returns the container ``ttk.Frame`` so callers can place it themselves.
    """
    frame = ttk.Frame(parent)

    title_label = ttk.Label(
        frame,
        text=_maybe_translate(tr_func, title_key),
        font=TITLE_FONT,
    )
    title_label.pack(
        anchor="w",
        padx=PAGE_PAD_X,
        pady=(4, 0),
    )

    if subtitle_key:
        subtitle_label = ttk.Label(
            frame,
            text=_maybe_translate(tr_func, subtitle_key),
            font=SUBTITLE_FONT,
            foreground=get_muted_foreground(),
            wraplength=900,
        )
        subtitle_label.pack(
            anchor="w",
            padx=PAGE_PAD_X,
            pady=(0, 2),
        )

    ttk.Separator(frame, orient="horizontal").pack(fill="x", padx=PAGE_PAD_X, pady=(0, 0))
    return frame


def create_card(
    parent: tk.Misc,
    title: Optional[str] = None,
    padding: int = CARD_PAD,
    style: str = "default",
) -> ttk.Frame:
    """Create a card container with consistent padding and an optional title.

    ``style`` controls the ttkbootstrap accent: ``default``, ``info``,
    ``success``, ``warning`` or ``danger``. A ``LabelFrame`` is returned
    when ``title`` is provided, otherwise a plain ``Frame``.
    """
    if style not in _VALID_CARD_STYLES:
        style = "default"

    if title is not None:
        if style != "default":
            return tb.LabelFrame(parent, text=title, padding=padding, bootstyle=style)
        return ttk.LabelFrame(parent, text=title, padding=padding)

    if style != "default":
        return tb.Frame(parent, padding=padding, bootstyle=style)
    return ttk.Frame(parent, padding=padding)


def create_status_badge(
    parent: tk.Misc,
    status: str,
    tr_func: Optional[Callable[..., str]] = None,
) -> ttk.Label:
    """Create a pill-shaped label whose color reflects the status string."""
    bootstyle = STATUS_MAP.get(status, "secondary")
    text = _maybe_translate(tr_func, status) if tr_func else status

    badge = tb.Label(
        parent,
        text=text,
        bootstyle=f"inverse-{bootstyle}",
        font=SMALL_FONT,
        anchor="center",
    )
    badge.configure(padding=(8, 2))
    return badge


def create_empty_state(
    parent: tk.Misc,
    icon: str,
    message_key: Optional[str] = None,
    action_text_key: Optional[str] = None,
    action_callback: Optional[Callable[[], None]] = None,
    tr_func: Optional[Callable[..., str]] = None,
    anchor: str = "center",
    title_key: Optional[str] = None,
    body_key: Optional[str] = None,
) -> ttk.Frame:
    """Create a "nothing here yet" placeholder.

    Supports two layouts:
    - Single-line: pass ``message_key`` (legacy).
    - Title + body: pass ``title_key`` and ``body_key`` for a bolded title
      above a softer-toned body paragraph.

    ``anchor`` controls vertical placement of the inner content.
    """
    # The placeholder gets a natural height since place() does not propagate
    # size to the container; without it the placeholder collapses to zero
    # height when its grid row has no other content.
    height = 200 if title_key or body_key else 160
    container = ttk.Frame(parent, height=height)
    container.pack_propagate(False)
    container.grid_propagate(False)

    inner = ttk.Frame(container)
    if anchor == "top":
        inner.place(relx=0.5, y=24, anchor="n")
    else:
        inner.place(relx=0.5, rely=0.5, anchor="center")

    ttk.Label(inner, text=icon, font=ICON_FONT, anchor="center").pack(pady=(0, 4))

    if title_key is not None:
        ttk.Label(
            inner,
            text=_maybe_translate(tr_func, title_key),
            font=SECTION_FONT,
            anchor="center",
            justify="center",
        ).pack(pady=(0, 4))

    body_text_key = body_key if body_key is not None else message_key
    if body_text_key is not None:
        ttk.Label(
            inner,
            text=_maybe_translate(tr_func, body_text_key),
            font=SUBTITLE_FONT,
            foreground=get_muted_foreground(),
            wraplength=600,
            anchor="center",
            justify="center",
        ).pack(pady=(0, 6))

    if action_text_key and action_callback:
        tb.Button(
            inner,
            text=_maybe_translate(tr_func, action_text_key),
            bootstyle="primary",
            command=action_callback,
        ).pack()

    return container


def create_action_bar(
    parent: tk.Misc,
    primary_actions: Optional[Iterable[Tuple[str, Callable[[], None], str]]] = None,
    secondary_actions: Optional[Iterable[Tuple[str, Callable[[], None], str]]] = None,
) -> ttk.Frame:
    """Create a horizontal bar with primary actions left, secondary right.

    Each entry is a ``(text, callback, bootstyle)`` tuple.
    """
    bar = ttk.Frame(parent)

    left = ttk.Frame(bar)
    left.pack(side="left")
    right = ttk.Frame(bar)
    right.pack(side="right")

    for text, callback, bootstyle in primary_actions or []:
        tb.Button(
            left,
            text=text,
            command=callback,
            bootstyle=bootstyle or "primary",
        ).pack(side="left", padx=BUTTON_PAD_X)

    for text, callback, bootstyle in secondary_actions or []:
        tb.Button(
            right,
            text=text,
            command=callback,
            bootstyle=bootstyle or "secondary-outline",
        ).pack(side="left", padx=BUTTON_PAD_X)

    return bar


def create_metric_card(
    parent: tk.Misc,
    label: str,
    value: str,
    subtitle: Optional[str] = None,
    color: str = "info",
    icon: Optional[str] = None,
    trend_arrow: Optional[str] = None,
    trend_text: Optional[str] = None,
    trend_color: Optional[str] = None,
    trend_tooltip: Optional[str] = None,
) -> ttk.Frame:
    """Create a compact horizontal metric tile.

    Layout: a thin colored accent strip on the left, then the icon, then a
    vertical text stack containing the value (colored, large), the label
    (small gray) and an optional subtitle (smaller gray). The card keeps a
    neutral background so the typography carries the visual weight.

    If ``trend_arrow`` and ``trend_text`` are provided a small trend pill
    appears next to the value (e.g. ``↑ +2``).
    """
    if color not in _VALID_CARD_STYLES or color == "default":
        color = "info"

    # Slightly wider card (240px) so labels like "Active contributors"
    # render in full instead of being truncated at the right edge.
    # height must be set alongside width because pack_propagate(False) below
    # would otherwise leave the frame at its default 0-pixel height and the
    # whole "Quick Overview" strip would render as an invisible separator.
    card = ttk.Frame(parent, width=240, height=110)
    card.pack_propagate(False)

    accent = tb.Frame(card, bootstyle=color, width=4)
    accent.pack(side="left", fill="y")

    content = ttk.Frame(card, padding=(10, 6))
    content.pack(side="left", fill="both", expand=True)

    if icon:
        tb.Label(
            content,
            text=icon,
            font=("Segoe UI", 22),
            bootstyle=color,
        ).pack(side="left", padx=(0, 10))

    text_area = ttk.Frame(content)
    text_area.pack(side="left", fill="both", expand=True)

    value_row = ttk.Frame(text_area)
    value_row.pack(anchor="w", fill="x")

    tb.Label(
        value_row,
        text=str(value),
        font=("Segoe UI", 22, "bold"),
        bootstyle=color,
    ).pack(side="left")

    if trend_arrow and trend_text is not None:
        trend_style = trend_color if trend_color in _VALID_CARD_STYLES else "secondary"
        trend_lbl = tb.Label(
            value_row,
            text=f"{trend_arrow} {trend_text}",
            bootstyle=trend_style,
            font=("Segoe UI", 9, "bold"),
        )
        trend_lbl.pack(side="left", padx=(8, 0), pady=(6, 0))
        if trend_tooltip:
            _attach_tooltip(trend_lbl, trend_tooltip)

    # Slightly smaller font + wider wraplength so labels wrap to two lines
    # when needed instead of being clipped at the right edge of the card.
    muted_fg = get_muted_foreground()
    ttk.Label(
        text_area,
        text=label,
        font=("Segoe UI", 8),
        foreground=muted_fg,
        wraplength=200,
        justify="left",
    ).pack(anchor="w")

    if subtitle:
        ttk.Label(
            text_area,
            text=subtitle,
            font=("Segoe UI", 8),
            foreground=muted_fg,
            wraplength=200,
            justify="left",
        ).pack(anchor="w")

    return card


def _attach_tooltip(widget: tk.Misc, text: str) -> None:
    """Attach a lightweight hover tooltip to ``widget``.

    A small toplevel is shown on ``<Enter>`` and destroyed on ``<Leave>``.
    """
    state = {"tip": None}

    def show(_event=None):
        if state["tip"] is not None:
            return
        try:
            x = widget.winfo_rootx() + 16
            y = widget.winfo_rooty() + widget.winfo_height() + 4
        except Exception:
            return
        tip = tk.Toplevel(widget)
        tip.wm_overrideredirect(True)
        tip.wm_geometry(f"+{x}+{y}")
        try:
            tip.attributes("-topmost", True)
        except tk.TclError:
            pass
        # Tooltips invert the theme so they're always legible: dark bubble
        # in light mode, light bubble in dark mode.
        if is_dark_theme():
            tip_bg = get_theme_color("light", "#f8f9fa")
            tip_fg = get_theme_color("dark", "#212529")
        else:
            tip_bg = get_theme_color("dark", "#212529")
            tip_fg = get_theme_color("light", "#f8f9fa")
        ttk.Label(
            tip,
            text=text,
            background=tip_bg,
            foreground=tip_fg,
            padding=(6, 3),
            font=SMALL_FONT,
        ).pack()
        state["tip"] = tip

    def hide(_event=None):
        tip = state["tip"]
        if tip is not None:
            try:
                tip.destroy()
            except tk.TclError:
                pass
            state["tip"] = None

    widget.bind("<Enter>", show, add="+")
    widget.bind("<Leave>", hide, add="+")
    widget.bind("<ButtonPress>", hide, add="+")


def create_help_button(
    parent: tk.Misc,
    on_click: Optional[Callable[[], None]] = None,
    size: str = "small",
    tooltip: Optional[str] = None,
) -> ttk.Button:
    """Create a small theme-aware "?" help button.

    The button is a plain ``ttk.Button`` so it picks up the active
    ttkbootstrap theme — foreground and background adapt automatically
    in both light and dark modes.

    ``size``: ``"small"`` (default, width=3) or ``"tiny"`` (width=2).
    ``tooltip``: optional hover text shown via :func:`_attach_tooltip`.
    """
    width = 2 if size == "tiny" else 3
    btn = ttk.Button(
        parent,
        text="?",
        width=width,
        command=on_click or (lambda: None),
    )
    if tooltip:
        _attach_tooltip(btn, tooltip)
    return btn


def create_info_banner(
    parent: tk.Misc,
    message_key: str,
    level: str = "info",
    tr_func: Optional[Callable[..., str]] = None,
    dismissible: bool = False,
) -> ttk.Frame:
    """Create an alert bar that spans the full width of its parent."""
    if level not in _VALID_BANNER_LEVELS:
        level = "info"

    banner = tb.Frame(parent, bootstyle=level, padding=(12, 8))

    icon = _BANNER_ICONS.get(level, "")
    text = _maybe_translate(tr_func, message_key)

    tb.Label(
        banner,
        text=f"{icon}  {text}".strip(),
        bootstyle=f"inverse-{level}",
        font=BODY_FONT,
    ).pack(side="left", fill="x", expand=True, anchor="w")

    if dismissible:
        close_btn = tb.Button(
            banner,
            text="✕",
            bootstyle=f"{level}-link",
            command=banner.destroy,
            width=2,
        )
        close_btn.pack(side="right")

    return banner


def create_section_header(
    parent: tk.Misc,
    title_key: str,
    tr_func: Optional[Callable[..., str]] = None,
    subtitle_key: Optional[str] = None,
) -> ttk.Frame:
    """Create a section title block (title + optional subtitle + separator)."""
    frame = ttk.Frame(parent)

    ttk.Label(
        frame,
        text=_maybe_translate(tr_func, title_key),
        font=SECTION_FONT,
    ).pack(anchor="w", pady=(4, 0))

    if subtitle_key:
        ttk.Label(
            frame,
            text=_maybe_translate(tr_func, subtitle_key),
            font=SMALL_FONT,
            foreground=get_muted_foreground(),
        ).pack(anchor="w", pady=(0, 6))

    ttk.Separator(frame, orient="horizontal").pack(fill="x", pady=(0, 0))
    return frame


def create_data_table(
    parent: tk.Misc,
    columns: List[Tuple[str, str, int, str]],
    show_stripes: bool = True,
) -> Tuple[ttk.Treeview, ttk.Frame]:
    """Create a Treeview with consistent row height and a vertical scrollbar.

    ``columns`` is a list of ``(id, heading, width, anchor)`` tuples. A
    ``(tree, container_frame)`` pair is returned so the caller can pack
    the container as a single widget.
    """
    container = ttk.Frame(parent)
    container.columnconfigure(0, weight=1)
    container.rowconfigure(0, weight=1)

    column_ids = [c[0] for c in columns]
    tree = ttk.Treeview(
        container,
        columns=column_ids,
        show="headings",
        style="Treeview",
    )

    for col_id, heading, width, anchor in columns:
        tree.heading(col_id, text=heading)
        tree.column(col_id, width=width, anchor=anchor or "w")

    scrollbar = ttk.Scrollbar(container, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=scrollbar.set)

    tree.grid(row=0, column=0, sticky="nsew")
    scrollbar.grid(row=0, column=1, sticky="ns")

    style = tb.Style()
    style.configure("Treeview", rowheight=28)

    # Apply theme-aware Treeview background / foreground / fieldbackground
    # so rows remain readable in dark mode. ``style_treeview_for_theme``
    # also configures the alternating-row tags when ``show_stripes`` is on.
    style_treeview_for_theme(tree if show_stripes else None)

    return tree, container


# ---------------------------------------------------------------------------
# Manual visual test harness
# ---------------------------------------------------------------------------


def _demo() -> None:
    """Render every component once so the file can be eyeballed."""
    app = tb.Window(themename="flatly")
    app.title("Design System Demo")
    app.geometry("1100x800")

    def tr(key: str) -> str:
        return key

    create_page_header(
        app,
        "Design System",
        "A small showcase of every reusable component.",
        tr,
    ).pack(fill="x")

    body = ttk.Frame(app, padding=PAGE_PAD_X)
    body.pack(fill="both", expand=True)

    create_info_banner(
        body,
        "This is a dismissible info banner.",
        level="info",
        tr_func=tr,
        dismissible=True,
    ).pack(fill="x", pady=(0, SECTION_GAP))

    metrics = ttk.Frame(body)
    metrics.pack(fill="x", pady=(0, SECTION_GAP))
    for label, value, color, icon in (
        ("Open tasks", "12", "info", "\U0001f4cb"),
        ("Published docs", "47", "success", "✅"),
        ("Overdue", "3", "danger", "⚠️"),
        ("In review", "8", "warning", "\U0001f50d"),
    ):
        card = create_metric_card(metrics, label, value, color=color, icon=icon)
        card.pack(side="left", padx=(0, 12))

    create_section_header(
        body,
        "Status badges",
        tr_func=tr,
        subtitle_key="One badge for every supported status",
    ).pack(fill="x", pady=(0, 8))

    badges = ttk.Frame(body)
    badges.pack(fill="x", pady=(0, SECTION_GAP))
    for status in ("Draft", "Under Review", "Published", "Retired", "Overdue", "Open"):
        create_status_badge(badges, status).pack(side="left", padx=4)

    card = create_card(body, title="Card with title", style="info")
    card.pack(fill="x", pady=(0, SECTION_GAP))
    ttk.Label(card, text="Anything can live inside a card.", font=BODY_FONT).pack(anchor="w")

    create_action_bar(
        body,
        primary_actions=[
            ("Save", lambda: None, "primary"),
            ("Publish", lambda: None, "success"),
        ],
        secondary_actions=[
            ("Cancel", lambda: None, "secondary-outline"),
        ],
    ).pack(fill="x", pady=(0, SECTION_GAP))

    tree, table_container = create_data_table(
        body,
        columns=[
            ("id", "ID", 60, "w"),
            ("name", "Name", 240, "w"),
            ("status", "Status", 120, "center"),
        ],
    )
    table_container.pack(fill="both", expand=True, pady=(0, SECTION_GAP))
    for i, row in enumerate([
        ("1", "Onboarding policy", "Published"),
        ("2", "Risk register", "Draft"),
        ("3", "Audit trail", "Under Review"),
    ]):
        tree.insert("", "end", values=row, tags=("evenrow" if i % 2 else "oddrow",))

    empty = create_empty_state(
        body,
        icon="\U0001f4ed",
        message_key="No items yet — create your first one to get started.",
        action_text_key="Create item",
        action_callback=lambda: None,
        tr_func=tr,
    )
    empty.pack(fill="both", expand=True)

    app.mainloop()


if __name__ == "__main__":
    _demo()
