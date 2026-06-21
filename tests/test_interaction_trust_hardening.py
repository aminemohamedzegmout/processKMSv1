import sys
from pathlib import Path
import types

import pytest
pytest.importorskip('tkinter', reason='tkinter not available in this environment')

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

if 'graphviz' not in sys.modules:
    graphviz_mod = types.ModuleType('graphviz')
    graphviz_mod.Digraph = object
    backend_mod = types.ModuleType('graphviz.backend')
    execute_mod = types.ModuleType('graphviz.backend.execute')
    execute_mod.ExecutableNotFound = RuntimeError
    sys.modules['graphviz'] = graphviz_mod
    sys.modules['graphviz.backend'] = backend_mod
    sys.modules['graphviz.backend.execute'] = execute_mod

from pages.my_work_page import MyWorkPageMixin
from pages.governance_page import GovernancePageMixin
from ui_infra.interaction_messages import (
    access_denied_text,
    action_unavailable_text,
    item_missing_text,
    stale_action_text,
)


class _DummyMyWork(MyWorkPageMixin):
    pass


class _DummyGovernance(GovernancePageMixin):
    current_user_actor_id = 1

    def _current_user_role(self):
        return 'Reviewer'

    def tr(self, _key, default=None, **kwargs):
        text = default if default is not None else ''
        return text.format(**kwargs) if kwargs else text


def test_interaction_message_helpers_are_consistent():
    assert action_unavailable_text('Approve Publish', 'Role mismatch').startswith('Approve Publish is unavailable.')
    assert stale_action_text('Submit for Review').endswith('Refresh and try again.')
    assert item_missing_text('Process', 42) == 'Process #42 is no longer available. Refresh and try again.'
    assert access_denied_text('Restricted item requires matching access group.').startswith('Access denied.')


def test_my_work_submit_for_review_reports_missing_item(monkeypatch):
    page = _DummyMyWork()
    monkeypatch.setattr('pages.my_work_page.get_current_user', lambda _self: (1, 'Editor'))
    monkeypatch.setattr('pages.my_work_page.get_process_by_id', lambda _pid: None)

    allowed, reason = page._my_work_action_allowed({'item_type': 'process', 'id': 999, 'workflow_action_allowed': True}, 'Submit for Review')
    assert not allowed
    assert reason == item_missing_text('Process', 999)


def test_governance_publish_missing_row_shows_stale_message(monkeypatch):
    page = _DummyGovernance()
    monkeypatch.setattr('pages.governance_page.get_process_by_id', lambda _pid: None)

    observed = {}

    def _capture(title, message):
        observed['title'] = title
        observed['message'] = message

    monkeypatch.setattr('pages.governance_page.messagebox.showwarning', _capture)
    page._governance_publish_row({'type': 'Process', 'id': 10})

    assert observed['title'] == 'Action unavailable'
    assert observed['message'] == stale_action_text('Approve Publish')
