from __future__ import annotations

from data.clock import utc_now
from datetime import datetime, timedelta
from statistics import median
from typing import Optional

from database import get_connection


def _to_float(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _to_iso_day(value: Optional[str]):
    if not value:
        return None
    txt = value.strip()
    if not txt:
        return None
    for fmt in ('%Y-%m-%d', '%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S'):
        try:
            return datetime.strptime(txt, fmt).date()
        except ValueError:
            continue
    try:
        return datetime.fromisoformat(txt).date()
    except ValueError:
        return None


def _pct(numerator, denominator):
    if not denominator:
        return None
    return (numerator / denominator) * 100.0


def get_monthly_review_snapshot():
    conn = get_connection()
    c = conn.cursor()

    solved, total_feedback = c.execute(
        """
        SELECT COALESCE(SUM(CASE WHEN solved=1 THEN 1 ELSE 0 END),0), COUNT(*)
          FROM search_feedback
         WHERE ts >= datetime('now', '-30 days')
        """
    ).fetchone()
    success_rate = _pct(solved, total_feedback)

    rows = c.execute(
        """
        SELECT seconds_to_open
          FROM retrieval_metrics
         WHERE ts >= datetime('now', '-30 days')
           AND seconds_to_open IS NOT NULL
         ORDER BY seconds_to_open
        """
    ).fetchall()
    retrieval_values = [r[0] for r in rows if _to_float(r[0]) is not None]
    median_retrieval_seconds = median(retrieval_values) if retrieval_values else None

    by_type_rows = c.execute(
        """
        SELECT COALESCE(NULLIF(asset_type, ''), 'Process') AS asset_type, seconds_to_open
          FROM retrieval_metrics
         WHERE ts >= datetime('now', '-30 days')
           AND seconds_to_open IS NOT NULL
        """
    ).fetchall()
    values_by_type = {}
    for asset_type, seconds in by_type_rows:
        v = _to_float(seconds)
        if v is None:
            continue
        at = str(asset_type).upper()
        key = 'ADR' if at == 'ADR' else ('KA' if at == 'KA' else 'Process')
        values_by_type.setdefault(key, []).append(v)
    median_retrieval_by_asset_type = {
        'Process': median(values_by_type['Process']) if values_by_type.get('Process') else None,
        'ADR': median(values_by_type['ADR']) if values_by_type.get('ADR') else None,
        'KA': median(values_by_type['KA']) if values_by_type.get('KA') else None,
    }

    ka_helpful, ka_total = c.execute(
        """
        SELECT COALESCE(SUM(CASE WHEN helpful=1 THEN 1 ELSE 0 END),0), COUNT(*)
          FROM ka_feedback
         WHERE ts >= datetime('now', '-30 days')
        """
    ).fetchone()
    ka_helpful_rate = _pct(ka_helpful, ka_total)

    pub_rows = c.execute(
        """
        SELECT next_review_date
          FROM processes
         WHERE status='Published'
        """
    ).fetchall()
    published_total = len(pub_rows)
    fresh = 0
    today = utc_now().date()
    for (next_review_date,) in pub_rows:
        due = _to_iso_day(next_review_date)
        if due is None or today <= due:
            fresh += 1
    freshness_rate = _pct(fresh, published_total)

    throughput_rows = c.execute(
        """
        SELECT p.id, NULL as created_at, p.approved_at,
               MIN(CASE WHEN a.action IN ('CREATE','STATUS_CHANGE') THEN a.ts END) AS start_ts,
               MIN(CASE
                    WHEN a.action='PUBLISH' THEN a.ts
                    WHEN a.action='STATUS_CHANGE' AND a.notes LIKE '%->Published%' THEN a.ts
                   END) AS published_ts
          FROM processes p
          LEFT JOIN audit_log a ON a.entity_type='process' AND a.entity_id=p.id
         GROUP BY p.id
        """
    ).fetchall()

    deltas = []
    cutoff = utc_now() - timedelta(days=90)
    for _pid, created_at, approved_at, start_ts, published_ts in throughput_rows:
        end_raw = published_ts or approved_at
        if not end_raw:
            continue
        end_dt = None
        for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S'):
            try:
                end_dt = datetime.strptime(end_raw, fmt)
                break
            except (TypeError, ValueError):
                continue
        if end_dt is None:
            try:
                end_dt = datetime.fromisoformat(end_raw)
            except Exception:
                continue
        if end_dt < cutoff:
            continue

        start_raw = start_ts or created_at
        if not start_raw:
            continue
        start_dt = None
        for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%dT%H:%M:%S'):
            try:
                start_dt = datetime.strptime(start_raw, fmt)
                break
            except (TypeError, ValueError):
                continue
        if start_dt is None:
            try:
                start_dt = datetime.fromisoformat(start_raw)
            except Exception:
                continue

        delta_days = (end_dt - start_dt).total_seconds() / 86400.0
        if delta_days >= 0:
            deltas.append(delta_days)

    avg_validation_days = (sum(deltas) / len(deltas)) if deltas else None

    status_rows = c.execute(
        """
        SELECT status, COUNT(*)
          FROM processes
         GROUP BY status
        """
    ).fetchall()
    counts = {'Published': 0, 'Draft': 0, 'Under Review': 0, 'Retired': 0}
    for status, cnt in status_rows:
        if status in counts:
            counts[status] = cnt

    return {
        'search_success_rate': success_rate,
        'median_retrieval_seconds': median_retrieval_seconds,
        'freshness_rate': freshness_rate,
        'freshness_rule': 'Fresh = next_review_date is NULL or today <= next_review_date',
        'avg_validation_throughput_days': avg_validation_days,
        'feedback_count_30d': total_feedback,
        'retrieval_samples_30d': len(retrieval_values),
        'median_retrieval_by_asset_type': median_retrieval_by_asset_type,
        'ka_helpful_rate_30d': ka_helpful_rate,
        'ka_feedback_count_30d': int(ka_total or 0),
        'ka_retrieval_median_30d': median_retrieval_by_asset_type.get('KA'),
        'published_fresh_count': fresh,
        'published_total': published_total,
        'counts': counts,
    }
