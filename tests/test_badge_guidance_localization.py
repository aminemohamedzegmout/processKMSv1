"""Regression test: status badge + next-step guidance must localize.

``update_badge_and_guidance`` resolves the application's ``tr``/``tr_status``
helpers from the badge widget. It previously used ``badge_widget.master``,
which is only the *containing frame* (it has no ``tr`` attribute), so the
resolver silently fell back to the hard-coded English defaults even when the
UI language was French. The app object is the *toplevel* window, so the
helper must resolve it via ``winfo_toplevel()``.

These fakes deliberately mirror the real widget tree: ``.master`` has no
translator, while ``winfo_toplevel()`` returns the app that does. No Tk root
is created so the test stays fast and side-effect free.
"""
from ui_shared.shared_ui import update_badge_and_guidance

_THEME = {
    'warning_fg': '#a15c00',
    'panel2': '#eeeeee',
    'accent_bg': '#2563eb',
    'muted_fg': '#777777',
}


class _FakeApp:
    def tr(self, key, default=None, **kwargs):
        value = f'FR::{key}'
        return value.format(**kwargs) if kwargs else value

    def tr_status(self, code):
        return f'FR_STATUS::{code}'


class _FakeFrame:
    """The badge's immediate master — intentionally has no translator."""


class _FakeBadge:
    def __init__(self, app):
        self.master = _FakeFrame()
        self._app = app
        self.kw = {}

    def winfo_toplevel(self):
        return self._app

    def configure(self, **kwargs):
        self.kw.update(kwargs)


class _FakeVar:
    def __init__(self):
        self._value = ''

    def set(self, value):
        self._value = value

    def get(self):
        return self._value


def test_guidance_and_badge_use_toplevel_translator():
    badge = _FakeBadge(_FakeApp())
    guidance = _FakeVar()

    update_badge_and_guidance(
        badge, guidance,
        entity_type='adr', status='Draft', role='Admin',
        missing_fields=[], editable=True, unsaved=False, theme=_THEME,
    )

    # Guidance text must come from the app's translator (resolved via the
    # toplevel), not the English default ("Next: write resolution steps, ...").
    assert guidance.get() == 'FR::shared_ui.guidance.next_resolution_steps'
    assert 'Next:' not in guidance.get()
    # Badge text must be built from the translated status helper
    # (render_status_badge upper-cases the status label).
    assert 'FR_STATUS::DRAFT' in badge.kw['text']
    assert 'FR::badge.editable' in badge.kw['text']
