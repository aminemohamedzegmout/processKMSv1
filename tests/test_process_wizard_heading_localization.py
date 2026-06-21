"""Regression: ``_process_wizard_step_heading`` was hardcoded to English.
Switching language now must change the headings.
"""
import pytest
pytest.importorskip('tkinter', reason='tkinter not available')


class _StubWizard:  # noqa: E302
    """Just enough to call ``_process_wizard_step_heading`` via the mixin."""

    def __init__(self, lang='en'):
        from ui_infra.localization import Localizer
        self._localizer = Localizer(language=lang)

    def tr(self, key, default=None, **kw):
        return self._localizer.tr(key, default=default, **kw)


def test_process_wizard_step_heading_translates_to_french():
    from pages.model.capture_wizard_section import CaptureWizardSectionMixin

    en = _StubWizard('en')
    fr = _StubWizard('fr')
    # Bind the method to the stub instances.
    heading = CaptureWizardSectionMixin._process_wizard_step_heading

    assert heading(en, 1) == 'Basics'
    assert heading(en, 5) == 'Review & confirm'

    assert heading(fr, 1) == 'Bases'
    assert heading(fr, 2) == 'Gouvernance'
    assert heading(fr, 3) == 'Tâches'
    assert heading(fr, 4) == 'Contrôles qualité'
    assert heading(fr, 5) == 'Revue et confirmation'


def test_process_wizard_step_heading_unknown_step():
    en = _StubWizard('en')
    from pages.model.capture_wizard_section import CaptureWizardSectionMixin
    assert CaptureWizardSectionMixin._process_wizard_step_heading(en, 99) == ''
