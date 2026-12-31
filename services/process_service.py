"""Process domain service layer."""

from data.repositories.process_repo import (
    clone_process_with_tasks,
    compute_next_review_date,
    delete_process_cascade,
    get_all_departments,
    get_all_institutions,
    get_all_processes,
    get_connection,
    get_departments_by_institution,
    get_interactions_by_process,
    get_process,
    get_process_by_id,
    get_process_catalog,
    get_process_name,
    get_tasks_by_process,
    insert_process as _insert_process,
    insert_task,
    rewrite_process_tasks,
    update_process,
    update_process_name,
    update_process_status as _write_process_status,
)

from data.repositories.governance_repo import mark_process_reviewed as _mark_process_reviewed
from database import get_employee_role


def insert_process(name, description, actor_id=None, context='Process Form', **metadata):
    """The application creates drafts through this entry point. Revisions use clone."""
    if get_employee_role(actor_id) not in ('Editor', 'Admin'):
        raise PermissionError('An editor or administrator is required to create a process')
    if metadata.get('status', 'Draft') != 'Draft' or metadata.get('supersedes_process_id') is not None:
        raise ValueError('Use the workflow controls to create revisions and publish processes')
    return _insert_process(name, description, actor_id=actor_id, context=context, **metadata)


def update_process_status(process_id, status, actor_id=None, timestamp=None, context='Process Form',
                          *, feedback=None):
    """All interface routes enforce policy and re-read current state under the write lock."""
    return _write_process_status(process_id, status, actor_id, timestamp, context,
                                 feedback=feedback, strict=True)


def mark_process_reviewed(process_id, actor_id=None, context='Process Form'):
    return _mark_process_reviewed(process_id, actor_id=actor_id, context=context, strict=True)


__all__ = [name for name in list(globals()) if not name.startswith('_')]
