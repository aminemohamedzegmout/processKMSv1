import sys
import types
from pathlib import Path

import pytest
pytest.importorskip('tkinter', reason='tkinter not available in this environment')
import tkinter as tk

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

graphviz_module = types.ModuleType('graphviz')
graphviz_module.Digraph = object
sys.modules.setdefault('graphviz', graphviz_module)
backend_module = types.ModuleType('graphviz.backend')
execute_module = types.ModuleType('graphviz.backend.execute')
execute_module.ExecutableNotFound = RuntimeError
sys.modules.setdefault('graphviz.backend', backend_module)
sys.modules.setdefault('graphviz.backend.execute', execute_module)

from pages.user_guide_page import UserGuidePageMixin


class _DestroyedWidget:
    def winfo_exists(self):
        return 0


class _DummyGuide(UserGuidePageMixin):
    def __init__(self):
        self.user_guide_sections = _DestroyedWidget()
        self.called = False

    def _current_user_role(self):
        self.called = True
        return 'Viewer'


def test_refresh_user_guide_skips_destroyed_container():
    guide = _DummyGuide()
    guide.refresh_user_guide()
    assert guide.called is False


class _ExplodingWidget:
    def winfo_exists(self):
        raise tk.TclError('bad window path name')


class _DummyExplodingGuide(UserGuidePageMixin):
    def __init__(self):
        self.user_guide_sections = _ExplodingWidget()
        self.called = False

    def _current_user_role(self):
        self.called = True
        return 'Viewer'


def test_refresh_user_guide_handles_tclerror_from_destroyed_widget():
    guide = _DummyExplodingGuide()
    guide.refresh_user_guide()
    assert guide.called is False
