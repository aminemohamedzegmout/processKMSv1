import pytest
pytest.importorskip('tkinter', reason='tkinter not available in this environment')

from ui_shared.shared_ui import render_status_badge, compute_next_step


class DummyWidget:
    def __init__(self):
        self.kw = {}

    def configure(self, **kwargs):
        self.kw.update(kwargs)


def _theme():
    return {
        'warning_fg': '#aa7700',
        'panel2': '#f2d5e5',
        'accent_bg': '#10a37f',
        'muted_fg': '#445566',
        'success_fg': '#228833',
    }


def test_draft_editable_badge_is_not_panel2():
    widget = DummyWidget()
    render_status_badge(widget, 'Draft', editable=True, unsaved=False, theme=_theme())
    assert widget.kw['text'] == 'DRAFT — editable'
    assert widget.kw['bg'] == '#10a37f'


def test_published_badge_text():
    widget = DummyWidget()
    render_status_badge(widget, 'Published', editable=False, unsaved=False, theme=_theme())
    assert widget.kw['text'] == 'PUBLISHED — read-only'


def test_guidance_for_required_roles_and_statuses():
    assert compute_next_step('process', 'Draft', 'Editor', []) == 'Next: add tasks, then Submit for Review.'
    assert compute_next_step('process', 'Under Review', 'Reviewer', []) == 'Next: Approve Publish.'
    assert compute_next_step('process', 'Published', 'Admin', []) == 'Use Create New Version to edit.'
    assert compute_next_step('process', 'Published', 'Viewer', []) == 'View-only. Ask Admin to grant edit access.'
