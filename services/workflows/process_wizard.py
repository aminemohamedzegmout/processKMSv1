from copy import deepcopy


def process_wizard_start_end_present(tasks):
    start_present = any((t.get('category') == 'Event' and (t.get('subtype') or '').lower() == 'start') for t in tasks)
    end_present = any((t.get('category') == 'Event' and (t.get('subtype') or '').lower() == 'end') for t in tasks)
    return start_present, end_present


def process_wizard_handoff_count(tasks):
    handoffs = 0
    prev = None
    for task in tasks:
        actor = (task.get('actor_name') or task.get('employee') or '').strip()
        if prev and actor and actor != prev:
            handoffs += 1
        if actor:
            prev = actor
    return handoffs


def process_wizard_quality_report(draft):
    tasks = draft.get('tasks', [])
    warnings = []
    critical = []
    if len(tasks) < 1:
        critical.append('Must have at least 1 task.')
    start_present, end_present = process_wizard_start_end_present(tasks)
    if not start_present:
        warnings.append('Start event is recommended.')
    if not end_present:
        warnings.append('End event is recommended.')
    if any(not (t.get('label') or '').strip() for t in tasks):
        warnings.append('One or more task labels are empty.')
    if (draft.get('classification') in ('Confidential', 'Restricted')) and draft.get('access_group') in ('', 'None'):
        warnings.append('Classification requires access group.')
    if any((t.get('classification') in ('Confidential', 'Restricted')) and (t.get('access_group') in ('', 'None')) for t in tasks):
        critical.append('Access group is required for Confidential/Restricted tasks.')
    return {
        'task_count': len(tasks),
        'start_present': start_present,
        'end_present': end_present,
        'handoffs_count': process_wizard_handoff_count(tasks),
        'warnings': warnings,
        'critical': critical,
    }


def process_wizard_auto_number(tasks):
    out = deepcopy(tasks)
    step = 1
    for row in out:
        label = (row.get('label') or '').strip()
        if not label:
            continue
        if len(label) >= 3 and label[0].isdigit() and '. ' in label[:5]:
            label = label.split('. ', 1)[1]
        row['label'] = f'{step}. {label}'
        step += 1
    return out
