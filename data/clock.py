"""Time written to the existing SQLite schema is UTC without an offset."""
from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc).replace(tzinfo=None)
