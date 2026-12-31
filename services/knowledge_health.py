"""Read-only health diagnostics for a single snapshot of ProcessKMS data.

The reference day controls date comparisons, not historical reconstruction.
Each finding is a count. The fixed penalties are uncalibrated design choices.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta


@dataclass(frozen=True)
class AuditFilters:
    scope: str = 'Global'
    institution: str = 'All'
    department: str = 'All'
    item_type: str = 'All'
    status: str = 'All'

    def includes(self, process):
        if self.scope == 'Global':
            return True
        if self.institution != 'All' and process['institution'] != self.institution:
            return False
        return (self.scope != 'Department' or self.department == 'All'
                or process['department'] == self.department)

    def matches(self, item):
        return (self.status == 'All' or item['status'] == self.status) and (
            self.item_type == 'All' or item['kind'] == self.item_type
        )

    @property
    def global_unfiltered(self):
        return self.scope == 'Global' and self.item_type == self.status == 'All'


@dataclass(frozen=True)
class HealthScore:
    published_processes: int
    coverage: int
    overdue: int
    governance: int
    missing_schedule: int = 0

    def points(self, weights=(5, 5, 3)):
        """Do not imply complete coverage when there is no process to assess."""
        if not self.published_processes:
            return None
        c, o, g = weights
        # Removing an overdue date must never improve the score.
        unscheduled_or_late = self.overdue + self.missing_schedule
        return max(0, 100 - self.coverage * c - unscheduled_or_late * o - self.governance * g)


@dataclass
class HealthSnapshot:
    day: date
    filters: AuditFilters
    processes: list
    assets: list
    coverage: list
    review: list
    governance: list

    @property
    def score(self):
        return HealthScore(
            len(self.coverage),
            sum(not (ka and adr) for _, ka, adr in self.coverage),
            sum(reason == 'overdue_review' for _, reason in self.review),
            # Keep the full finding list. Charge each affected record once
            # within G, even if several governance checks found a problem.
            len({(row['kind'], row['id']) for row, *_ in self.governance}),
            sum(reason == 'missing_schedule' for _, reason in self.review),
        )

    @property
    def review_counts(self):
        return Counter(reason for _, reason in self.review)


def _as_day(value):
    try:
        return date.fromisoformat(str(value).strip()[:10])
    except ValueError:
        return None


def _items(conn, table, title, kind):
    # Read only the metadata required for visibility, filtering and scoring.
    query = conn.execute(f"""
        SELECT id, {title} AS title, {kind} AS kind, status, classification,
               access_group_id, owner_actor_id, validator_actor_id, effective_date,
               next_review_date, created_at AS created, updated_at, submitted_at,
               {"department, institution, NULL AS process_id" if table == "processes" else "process_id"}
          FROM {table} ORDER BY id
    """)
    names = [column[0] for column in query.description]
    for row in query:
        yield dict(zip(names, row))


def evaluate_health(conn, *, reference_day, filters=AuditFilters(), visible=None):
    """Evaluate one selection and keep each drill-down row used by the score.

    The process-only view still consults published supporting assets. Historical
    versions stay in their own scope. Departmental attribution for an asset
    requires a real link to a process in that department.
    """
    from database import normalize_status

    actors = {row[0] for row in conn.execute('SELECT id FROM actors')}
    all_processes = list(_items(conn, 'processes', 'name', "'Process'"))
    known_process_ids = {p['id'] for p in all_processes}
    scoped = [p for p in all_processes if filters.includes(p) and (visible is None or visible(p))]
    scoped_ids = {p['id'] for p in scoped}
    for p in scoped:
        p['status'] = normalize_status(p['status'])
    processes = [p for p in scoped if filters.matches(p)]
    assets = []
    support = defaultdict(set)
    for a in _items(conn, 'knowledge_assets', 'title', 'asset_type'):
        a['kind'] = a['kind'].upper()
        a['status'] = normalize_status(a['status'])
        if filters.scope != 'Global' and a['process_id'] not in scoped_ids:
            continue
        if visible is not None and not visible(a):
            continue
        if a['status'] == 'Published' and a['process_id'] in scoped_ids:
            support[a['process_id']].add(a['kind'])
        if filters.matches(a):
            assets.append(a)

    coverage = [(p, 'KA' in support[p['id']], 'ADR' in support[p['id']])
                for p in processes if p['status'] == 'Published']
    repeats = {(kind, ident): count for kind, ident, count in conn.execute("""
        SELECT item_type, item_id, COUNT(*) FROM review_comments
         WHERE lower(to_status)='draft' GROUP BY item_type, item_id HAVING COUNT(*) >= 2
    """)}
    review, governance = [], []
    horizon = reference_day + timedelta(days=30)
    for row in processes + assets:
        status = row['status']
        validator_missing = row['validator_actor_id'] not in actors
        is_process = row['kind'] == 'Process'
        # A return starts a new draft period. A resubmission starts a new
        # review period. Never infer a review start from an unrelated edit.
        activity = row['updated_at'] or row['created']
        if status == 'Under Review':
            activity = row['submitted_at']
        since = _as_day(activity)
        age = (reference_day - since).days if since and since <= reference_day else None
        if status == 'Published':
            due = _as_day(row['next_review_date'])
            if not due:
                review.append((row, 'missing_schedule'))
            elif due < reference_day:
                review.append((row, 'overdue_review'))
            elif due <= horizon:
                review.append((row, 'due_soon'))
            # Keep two separate rows if both the date and validator need attention.
            if validator_missing:
                review.append((row, 'missing_validator'))
            if not row['effective_date']:
                governance.append((row, 'missing_effective_date', age, 0))
        if status == 'Draft' and age is not None and age > 30:
            governance.append((row, 'stale_draft', age, 0))
        if status == 'Under Review' and age is not None and age > 14:
            governance.append((row, 'stuck_review', age, 0))
        if row['owner_actor_id'] not in actors or validator_missing:
            governance.append((row, 'orphan_metadata', age, 0))
        if not is_process and row['process_id'] is not None and row['process_id'] not in known_process_ids:
            governance.append((row, 'invalid_link', age, 0))
        count = repeats.get(('process' if is_process else 'asset', row['id']))
        if count and status in ('Draft', 'Under Review'):
            governance.append((row, 'repeat_changes', age, count))
    return HealthSnapshot(reference_day, filters, processes, assets, coverage, review, governance)
