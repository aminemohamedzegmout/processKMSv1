"""Governance queue/calendar composition service."""

from data.evidence_repo import fetch_governance_snapshot
from data.queue_repo import fetch_review_calendar_rows


def build_review_calendar(actor_id=None, role=None, scope='global', window='all', limit=2000):
    return fetch_review_calendar_rows(actor_id=actor_id, role=role, scope=scope, window=window, limit=limit)


def build_compliance_snapshot(actor_id=None, stale_draft_days=30, under_review_days=14):
    return fetch_governance_snapshot(
        actor_id=actor_id,
        stale_draft_days=stale_draft_days,
        under_review_days=under_review_days,
    )
