import sys
from pathlib import Path
import pytest
pytest.importorskip('tkinter', reason='tkinter not available in this environment')
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ui_shared.forms.process_fields import bind_institution_department


class FakeCombo:
    def __init__(self, value=''):
        self._value = value
        self.values = []
        self._handlers = []

    def get(self):
        return self._value

    def winfo_exists(self):
        return 1

    def set(self, value):
        self._value = value

    def bind(self, event, handler, add=None):
        self._handlers.append(handler)

    def __setitem__(self, key, value):
        if key == 'values':
            self.values = list(value)


def test_bind_institution_department_filters_and_clears_invalid_department():
    options = {
        'departments_by_institution': {
            'A': ['D1', 'D2'],
            'B': ['D3'],
        },
        'departments_all': ['D1', 'D2', 'D3'],
    }
    inst = FakeCombo('A')
    dept = FakeCombo('D3')

    apply_values = bind_institution_department(inst, dept, options)
    assert dept.values == ['D1', 'D2']
    assert dept.get() == ''

    inst.set('')
    apply_values()
    assert dept.values == ['D1', 'D2', 'D3']
