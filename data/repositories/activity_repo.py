"""Activity/bookmark repository functions extracted from legacy database monolith."""

from database import (
    bookmark_feature_enabled,
    add_bookmark,
    has_bookmark,
    log_audit,
    log_recent_activity,
    remove_bookmark,
)

__all__ = [name for name in list(globals()) if not name.startswith('_')]
