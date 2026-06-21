"""KM Strategy orchestration service."""

from data.repositories.strategy_repo import *  # noqa: F401,F403
from policy import strategy_policy


def require_permission(checker, role, strategy, actor_id=None):
    allowed, reason = checker(role, strategy) if actor_id is None else checker(role, strategy, actor_id=actor_id)
    if not allowed:
        raise PermissionError(reason)
    return True
