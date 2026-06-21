"""Sharing & Culture orchestration service."""

from data.repositories.sharing_repo import *  # noqa: F401,F403
from policy import sharing_policy


def require_permission(checker, role):
    allowed, reason = checker(role)
    if not allowed:
        raise PermissionError(reason)
    return True
