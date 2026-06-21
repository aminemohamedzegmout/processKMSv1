import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from services.workflows.process_wizard import (
    process_wizard_auto_number,
    process_wizard_handoff_count,
    process_wizard_quality_report,
    process_wizard_start_end_present,
)


def test_quality_report_warnings_and_critical():
    report = process_wizard_quality_report({'classification': 'Restricted', 'access_group': 'None', 'tasks': []})
    assert report['critical']
    assert any('access group' in w.lower() for w in report['warnings'])


def test_start_end_and_handoffs():
    tasks = [
        {'employee': '1: Alice', 'label': 'Start', 'category': 'Event', 'subtype': 'Start'},
        {'employee': '1: Alice', 'label': 'Task A', 'category': 'Task', 'subtype': 'User Task'},
        {'employee': '2: Bob', 'label': 'Task B', 'category': 'Task', 'subtype': 'User Task'},
        {'employee': '2: Bob', 'label': 'End', 'category': 'Event', 'subtype': 'End'},
    ]
    assert process_wizard_start_end_present(tasks) == (True, True)
    assert process_wizard_handoff_count(tasks) == 1


def test_auto_number_rewrites_sequence():
    tasks = [
        {'label': 'Prepare'},
        {'label': '2. Review'},
        {'label': ''},
    ]
    numbered = process_wizard_auto_number(tasks)
    assert numbered[0]['label'] == '1. Prepare'
    assert numbered[1]['label'] == '2. Review'
    assert numbered[2]['label'] == ''
