import importlib
import sys
import types


def test_analysis_count_tasks_uses_database_count(monkeypatch):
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

    monkeypatch.setattr(analysis_utils, 'count_tasks_sql', lambda: 42)

    assert analysis_utils.count_tasks() == 42

