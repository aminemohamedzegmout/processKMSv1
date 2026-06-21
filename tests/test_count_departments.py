import importlib
import sys
import types


def test_count_departments_handles_role_column(monkeypatch):
    fake_pyplot = types.SimpleNamespace(
        subplots=lambda: (None, None),
        close=lambda fig: None,
    )
    fake_image_module = types.SimpleNamespace(Image=types.SimpleNamespace(new=lambda *args, **kwargs: None))

    monkeypatch.setitem(sys.modules, 'matplotlib', types.SimpleNamespace(pyplot=fake_pyplot))
    monkeypatch.setitem(sys.modules, 'matplotlib.pyplot', fake_pyplot)
    monkeypatch.setitem(sys.modules, 'PIL', fake_image_module)
    monkeypatch.setitem(sys.modules, 'PIL.Image', fake_image_module.Image)

    analysis_utils = importlib.import_module('analytics.metrics')

    monkeypatch.setattr(analysis_utils, 'get_all_employees', lambda: [
        (1, 'Alice', 'Manager', 'Ops', 'HQ', 'Admin'),
        (2, 'Bob', 'Analyst', 'Ops', 'HQ', 'Viewer'),
        (3, 'Cara', 'Engineer', 'IT', 'HQ', 'Editor'),
        (4, 'Dan', 'Engineer', None, 'HQ', 'Viewer'),
    ])

    assert analysis_utils.count_departments() == 2
