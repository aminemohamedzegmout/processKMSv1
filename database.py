from data.clock import utc_now
import sqlite3
import csv
import json
from datetime import datetime, date, timedelta
from pathlib import Path


DB_NAME = 'processes.db'
_conn = None
_db_path = None
_db_source = None
_conn_path = None


ROLES = {'ADMIN': 'Admin', 'EDITOR': 'Editor', 'REVIEWER': 'Reviewer', 'VIEWER': 'Viewer'}

STATUSES = {
    'DRAFT': 'Draft',
    'UNDER REVIEW': 'Under Review',
    'PUBLISHED': 'Published',
    'SUPERSEDED': 'Superseded',
    'RETIRED': 'Retired',
}

AUDIT_INPUT_DISPOSITIONS = (
    'Pending Review',
    'Accepted into Audit Backlog',
    'Merged with Existing Issue',
    'Rejected / Not Applicable',
    'Closed',
)

STRATEGY_CANDIDATE_DISPOSITIONS = (
    'Pending Strategy Review',
    'Incorporated',
    'Rejected',
    'Superseded/Obsolete',
)

IMPROVEMENT_CLOSURE_CATEGORIES = (
    'resolved',
    'merged',
    'cancelled',
    'deferred',
)


def normalize_role(role_str):
    if role_str is None:
        return ROLES['VIEWER']
    normalized_key = str(role_str).strip().upper()
    return ROLES.get(normalized_key, ROLES['VIEWER'])


def normalize_status(status_str):
    if status_str is None:
        return STATUSES['DRAFT']
    normalized_key = ' '.join(str(status_str).strip().split()).upper()
    return STATUSES.get(normalized_key, STATUSES['DRAFT'])


def get_db_path():
    """Return the single canonical database path used by the app."""
    global _db_path, _db_source
    current_source = DB_NAME
    if _db_path is not None and _db_source == current_source:
        return _db_path

    if DB_NAME != 'processes.db':
        custom_path = Path(DB_NAME).expanduser().resolve()
        custom_path.parent.mkdir(parents=True, exist_ok=True)
        _db_path = str(custom_path)
        _db_source = current_source
        return _db_path

    from data.paths import profile_dir
    target = profile_dir() / 'processkms.db'
    target.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    _db_path = str(target.resolve())
    _db_source = current_source
    return _db_path


def get_connection():
    global _conn, _conn_path
    db_path = get_db_path()
    if _conn is not None and _conn_path != db_path:
        try:
            _conn.close()
        except Exception:
            pass
        _conn = None
        _conn_path = None
    if _conn is None:
        print(f"[db] using database path={db_path}")
        _conn = sqlite3.connect(db_path, check_same_thread=False)
        _conn_path = db_path
    return _conn

def init_db():
    """Create database tables if they do not already exist."""
    c = get_connection().cursor()
    # Create the core tables used by the application if they haven't been
    # created already.  These tables store employees (actors), the business
    # processes and the individual tasks that link them together.
    c.executescript(
        """
        CREATE TABLE IF NOT EXISTS actors(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            position TEXT,
            department TEXT,
            institution TEXT
        );

        CREATE TABLE IF NOT EXISTS processes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            description TEXT
        );

        CREATE TABLE IF NOT EXISTS tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            process_id INTEGER,
            actor_id INTEGER,
            category TEXT,
            subtype TEXT,
            label TEXT,
            FOREIGN KEY(process_id) REFERENCES processes(id),
            FOREIGN KEY(actor_id) REFERENCES actors(id)
        );
        """
    )

    get_connection().commit()
    _migrate_actors_schema()
    _migrate_processes_schema()
    _migrate_tasks_schema()
    _migrate_access_control_schema()
    _migrate_audit_schema()
    _migrate_kpi_schema()
    _migrate_knowledge_assets_schema()
    _migrate_review_feedback_schema()
    _migrate_retention_disposal_schema()
    _migrate_strategy_schema()
    _migrate_sharing_culture_schema()
    _migrate_search_indexes_schema()
    _migrate_my_work_schema()
    _migrate_governance_decisions_schema()
    _migrate_km_audit_toolkit_schema()
    _migrate_km_raci_matrix_schema()
    _migrate_kpi_annex_f_schema()
    _migrate_annex_e_schema()
    _migrate_deployment_schema()
    from data import identity
    from data.process_impact import migrate_process_impact
    from data import review_activity
    review_activity.migrate(get_connection())
    identity.migrate(get_connection())
    migrate_process_impact(get_connection())
    cleanup_abandoned_untitled_drafts(days=7)
    _ensure_initial_admin()


def _is_fts_available():
    c = get_connection().cursor()
    try:
        c.execute('CREATE VIRTUAL TABLE IF NOT EXISTS __fts_probe USING fts5(content)')
        c.execute('DROP TABLE IF EXISTS __fts_probe')
        get_connection().commit()
        return True
    except sqlite3.OperationalError:
        return False


def _migrate_search_indexes_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE INDEX IF NOT EXISTS idx_tasks_process_id ON tasks(process_id);
        CREATE INDEX IF NOT EXISTS idx_tasks_actor_id ON tasks(actor_id);
        CREATE INDEX IF NOT EXISTS idx_processes_status ON processes(status);
        CREATE INDEX IF NOT EXISTS idx_processes_name ON processes(name);
        CREATE INDEX IF NOT EXISTS idx_audit_log_ts ON audit_log(ts);
        CREATE INDEX IF NOT EXISTS idx_audit_log_actor_id ON audit_log(actor_id);
        CREATE INDEX IF NOT EXISTS idx_audit_log_entity_type ON audit_log(entity_type);
        '''
    )

    if not _is_fts_available():
        conn.commit()
        return

    c.executescript(
        '''
        DROP TABLE IF EXISTS knowledge_assets_search_fts;

        CREATE VIRTUAL TABLE IF NOT EXISTS process_search_fts USING fts5(
            process_id UNINDEXED,
            name,
            description
        );

        CREATE VIRTUAL TABLE IF NOT EXISTS knowledge_assets_search_fts USING fts5(
            asset_id UNINDEXED,
            title,
            tags,
            synonyms,
            acronyms,
            preferred_term_ar,
            preferred_term_fr,
            context,
            decision,
            rationale,
            options_considered,
            consequences,
            adr_references,
            problem,
            symptoms,
            environment,
            root_cause,
            resolution_steps,
            workarounds,
            verification,
            ka_references,
            purpose,
            scope,
            responsibilities,
            procedure_steps,
            sop_references,
            question,
            answer,
            category,
            related_assets,
            checklist_title,
            checklist_items,
            checklist_context,
            checklist_references,
            event_description,
            what_was_planned,
            what_happened,
            lessons_learned,
            recommendations,
            aar_references
        );
        '''
    )

    c.execute('DELETE FROM process_search_fts')
    c.execute(
        '''
        INSERT INTO process_search_fts(process_id, name, description)
        SELECT id, COALESCE(name, ''), COALESCE(description, '')
          FROM processes
        '''
    )

    c.execute('DELETE FROM knowledge_assets_search_fts')
    c.execute(
        '''
        INSERT INTO knowledge_assets_search_fts(
            asset_id, title, tags, synonyms, acronyms,
            preferred_term_ar, preferred_term_fr,
            context, decision, rationale, options_considered,
            consequences, adr_references,
            problem, symptoms, environment, root_cause,
            resolution_steps, workarounds, verification, ka_references,
            purpose, scope, responsibilities, procedure_steps, sop_references,
            question, answer, category, related_assets,
            checklist_title, checklist_items, checklist_context, checklist_references,
            event_description, what_was_planned, what_happened,
            lessons_learned, recommendations, aar_references
        )
        SELECT
            ka.id,
            COALESCE(ka.title, ''),
            COALESCE(ka.tags, ''),
            COALESCE(ka.synonyms, ''),
            COALESCE(ka.acronyms, ''),
            COALESCE(ka.preferred_term_ar, ''),
            COALESCE(ka.preferred_term_fr, ''),
            COALESCE(ac.context, ''),
            COALESCE(ac.decision, ''),
            COALESCE(ac.rationale, ''),
            COALESCE(ac.options_considered, ''),
            COALESCE(ac.consequences, ''),
            COALESCE(ac."references", ''),
            COALESCE(kc.problem, ''),
            COALESCE(kc.symptoms, ''),
            COALESCE(kc.environment, ''),
            COALESCE(kc.root_cause, ''),
            COALESCE(kc.resolution_steps, ''),
            COALESCE(kc.workarounds, ''),
            COALESCE(kc.verification, ''),
            COALESCE(kc."references", ''),
            COALESCE(sc.purpose, ''),
            COALESCE(sc.scope, ''),
            COALESCE(sc.responsibilities, ''),
            COALESCE(sc.procedure_steps, ''),
            COALESCE(sc."references", ''),
            COALESCE(fc.question, ''),
            COALESCE(fc.answer, ''),
            COALESCE(fc.category, ''),
            COALESCE(fc.related_assets, ''),
            COALESCE(cc.checklist_title, ''),
            COALESCE(cc.checklist_items, ''),
            COALESCE(cc.checklist_context, ''),
            COALESCE(cc."references", ''),
            COALESCE(aarc.event_description, ''),
            COALESCE(aarc.what_was_planned, ''),
            COALESCE(aarc.what_happened, ''),
            COALESCE(aarc.lessons_learned, ''),
            COALESCE(aarc.recommendations, ''),
            COALESCE(aarc."references", '')
          FROM knowledge_assets ka
          LEFT JOIN adr_content ac ON ac.asset_id = ka.id
          LEFT JOIN ka_content kc ON kc.asset_id = ka.id
          LEFT JOIN sop_content sc ON sc.asset_id = ka.id
          LEFT JOIN faq_content fc ON fc.asset_id = ka.id
          LEFT JOIN checklist_content cc ON cc.asset_id = ka.id
          LEFT JOIN aar_content aarc ON aarc.asset_id = ka.id
        '''
    )
    conn.commit()


def _get_table_columns(table_name):
    c = get_connection().cursor()
    rows = c.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {r[1] for r in rows}


def _migrate_processes_schema():
    """Add lifecycle/governance columns without destroying existing process data."""
    conn = get_connection()
    c = conn.cursor()
    cols = _get_table_columns('processes')
    additions = [
        ('status', "TEXT DEFAULT 'Draft'"),
        ('version', "TEXT DEFAULT 'v1.0'"),
        ('effective_date', 'TEXT NULL'),
        ('review_frequency_months', 'INTEGER NULL'),
        ('next_review_date', 'TEXT NULL'),
        ('owner_actor_id', 'INTEGER NULL'),
        ('validator_actor_id', 'INTEGER NULL'),
        ('approved_at', 'TEXT NULL'),
        ('supersedes_process_id', 'INTEGER NULL'),
        ('retired_at', 'TEXT NULL'),
        ('classification', "TEXT DEFAULT 'Internal'"),
        ('access_group_id', 'INTEGER NULL'),
        ('last_reviewed_at', 'TEXT NULL'),
        ('institution', 'TEXT NULL'),
        ('department', 'TEXT NULL'),
        ('last_feedback_at', 'TEXT NULL'),
        ('last_feedback_by', 'INTEGER NULL'),
        ('last_feedback_message', 'TEXT NULL'),
        ('has_pending_feedback', 'INTEGER NOT NULL DEFAULT 0'),
    ]
    for name, ddl in additions:
        if name not in cols:
            c.execute(f'ALTER TABLE processes ADD COLUMN {name} {ddl}')

    c.execute("UPDATE processes SET status='Draft' WHERE status IS NULL OR status=''")
    c.execute("UPDATE processes SET version='v1.0' WHERE version IS NULL OR version=''")
    conn.commit()


def _migrate_actors_schema():
    conn = get_connection()
    c = conn.cursor()
    cols = _get_table_columns('actors')
    if 'role' not in cols:
        c.execute("ALTER TABLE actors ADD COLUMN role TEXT DEFAULT 'Viewer'")
    rows = c.execute('SELECT id, role FROM actors').fetchall()
    for actor_id, role in rows:
        c.execute('UPDATE actors SET role=? WHERE id=?', (normalize_role(role), actor_id))
    conn.commit()


def _migrate_tasks_schema():
    conn = get_connection()
    c = conn.cursor()
    cols = _get_table_columns('tasks')
    additions = [
        ('classification', "TEXT DEFAULT 'Internal'"),
        ('access_group_id', 'INTEGER NULL'),
    ]
    for name, ddl in additions:
        if name not in cols:
            c.execute(f'ALTER TABLE tasks ADD COLUMN {name} {ddl}')
    c.execute("UPDATE tasks SET classification='Internal' WHERE classification IS NULL OR classification=''")
    conn.commit()


def _migrate_access_control_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS access_groups(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        );

        CREATE TABLE IF NOT EXISTS actor_access(
            actor_id INTEGER,
            group_id INTEGER,
            PRIMARY KEY(actor_id, group_id)
        );
        '''
    )
    conn.commit()


def _ensure_initial_admin():
    """Guarantee an initial admin user exists for first-run bootstrap."""
    conn = get_connection()
    c = conn.cursor()
    actor_count = c.execute("SELECT COUNT(*) FROM actors").fetchone()[0]
    if actor_count > 0:
        return

    base_name = 'Initial Admin'
    name = base_name
    suffix = 2
    while c.execute('SELECT 1 FROM actors WHERE name=?', (name,)).fetchone():
        name = f'{base_name} {suffix}'
        suffix += 1

    c.execute(
        '''
        INSERT INTO actors(name, position, department, institution, role)
        VALUES(?,?,?,?,?)
        ''',
        (name, 'System Bootstrap', 'IT', 'ProcessKMS', ROLES['ADMIN'])
    )
    conn.commit()


def _migrate_audit_schema():
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        '''
        CREATE TABLE IF NOT EXISTS audit_log(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            actor_id INTEGER,
            actor_name TEXT,
            action TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            entity_id INTEGER,
            context TEXT,
            before_json TEXT,
            after_json TEXT,
            notes TEXT
        )
        '''
    )
    conn.commit()


def _migrate_kpi_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS search_feedback(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            actor_id INTEGER,
            query TEXT,
            solved INTEGER,
            process_id INTEGER,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS retrieval_metrics(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            actor_id INTEGER,
            query TEXT,
            seconds_to_open REAL,
            process_id INTEGER,
            asset_type TEXT,
            notes TEXT
        );
        '''
    )
    conn.commit()


def _migrate_my_work_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS recent_activity(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            opened_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS bookmarks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_id INTEGER NOT NULL,
            item_type TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(actor_id, item_type, item_id)
        );

        CREATE INDEX IF NOT EXISTS idx_recent_activity_actor_time
            ON recent_activity(actor_id, opened_at DESC);
        CREATE INDEX IF NOT EXISTS idx_bookmarks_actor
            ON bookmarks(actor_id, created_at DESC);
        '''
    )
    conn.commit()


def _migrate_knowledge_assets_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS knowledge_assets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_type TEXT NOT NULL,
            title TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Draft',
            version TEXT NOT NULL DEFAULT 'v1.0',
            process_id INTEGER NULL,
            owner_actor_id INTEGER NULL,
            validator_actor_id INTEGER NULL,
            effective_date TEXT NULL,
            review_frequency_months INTEGER NULL,
            next_review_date TEXT NULL,
            last_reviewed_at TEXT NULL,
            classification TEXT NOT NULL DEFAULT 'Internal',
            access_group_id INTEGER NULL,
            tags TEXT NULL,
            preferred_term_ar TEXT NULL,
            preferred_term_fr TEXT NULL,
            synonyms TEXT NULL,
            acronyms TEXT NULL,
            last_feedback_at TEXT NULL,
            last_feedback_by INTEGER NULL,
            last_feedback_message TEXT NULL,
            has_pending_feedback INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS adr_content(
            asset_id INTEGER PRIMARY KEY,
            context TEXT,
            decision TEXT,
            rationale TEXT,
            options_considered TEXT,
            consequences TEXT,
            "references" TEXT,
            FOREIGN KEY(asset_id) REFERENCES knowledge_assets(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS ka_content(
            asset_id INTEGER PRIMARY KEY,
            problem TEXT,
            symptoms TEXT,
            environment TEXT,
            root_cause TEXT,
            resolution_steps TEXT,
            workarounds TEXT,
            verification TEXT,
            "references" TEXT,
            FOREIGN KEY(asset_id) REFERENCES knowledge_assets(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS ka_feedback(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ts TEXT NOT NULL,
            actor_id INTEGER,
            asset_id INTEGER,
            query_text TEXT,
            helpful INTEGER,
            notes TEXT,
            FOREIGN KEY(asset_id) REFERENCES knowledge_assets(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS sop_content(
            asset_id INTEGER PRIMARY KEY,
            purpose TEXT,
            scope TEXT,
            responsibilities TEXT,
            procedure_steps TEXT,
            "references" TEXT,
            FOREIGN KEY(asset_id) REFERENCES knowledge_assets(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS faq_content(
            asset_id INTEGER PRIMARY KEY,
            question TEXT,
            answer TEXT,
            category TEXT,
            related_assets TEXT,
            FOREIGN KEY(asset_id) REFERENCES knowledge_assets(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS checklist_content(
            asset_id INTEGER PRIMARY KEY,
            checklist_title TEXT,
            checklist_items TEXT,
            checklist_context TEXT,
            "references" TEXT,
            FOREIGN KEY(asset_id) REFERENCES knowledge_assets(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS aar_content(
            asset_id INTEGER PRIMARY KEY,
            event_description TEXT,
            what_was_planned TEXT,
            what_happened TEXT,
            lessons_learned TEXT,
            recommendations TEXT,
            "references" TEXT,
            FOREIGN KEY(asset_id) REFERENCES knowledge_assets(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_knowledge_assets_title ON knowledge_assets(title);
        CREATE INDEX IF NOT EXISTS idx_knowledge_assets_process_id ON knowledge_assets(process_id);
        CREATE INDEX IF NOT EXISTS idx_knowledge_assets_status ON knowledge_assets(status);
        CREATE INDEX IF NOT EXISTS idx_knowledge_assets_classification ON knowledge_assets(classification);
        CREATE INDEX IF NOT EXISTS idx_knowledge_assets_tags ON knowledge_assets(tags);
        CREATE INDEX IF NOT EXISTS idx_knowledge_assets_type ON knowledge_assets(asset_type);
        CREATE INDEX IF NOT EXISTS idx_ka_content_asset ON ka_content(asset_id);
        CREATE INDEX IF NOT EXISTS idx_ka_feedback_asset ON ka_feedback(asset_id);
        CREATE INDEX IF NOT EXISTS idx_sop_content_asset ON sop_content(asset_id);
        CREATE INDEX IF NOT EXISTS idx_faq_content_asset ON faq_content(asset_id);
        CREATE INDEX IF NOT EXISTS idx_checklist_content_asset ON checklist_content(asset_id);
        CREATE INDEX IF NOT EXISTS idx_aar_content_asset ON aar_content(asset_id);
        '''
    )
    # Older releases recorded the predecessor only in CLONE_VERSION audit rows.
    # Recover those links once, without inferring relationships from shared titles
    # or rewriting any historical publication decisions.
    columns = _get_table_columns('knowledge_assets')
    if 'supersedes_asset_id' not in columns:
        c.execute('ALTER TABLE knowledge_assets ADD COLUMN supersedes_asset_id INTEGER REFERENCES knowledge_assets(id)')
        legacy_clones = c.execute(
            "SELECT entity_id, after_json FROM audit_log "
            "WHERE entity_type='knowledge_asset' AND action='CLONE_VERSION' ORDER BY id"
        ).fetchall()
        for parent_id, payload in legacy_clones:
            try:
                child_id = int(json.loads(payload)['new_asset_id'])
            except (TypeError, KeyError, ValueError):
                continue
            c.execute(
                'UPDATE knowledge_assets SET supersedes_asset_id=? WHERE id=? AND id>? '
                'AND supersedes_asset_id IS NULL AND asset_type=(SELECT asset_type FROM knowledge_assets WHERE id=?)',
                (parent_id, child_id, parent_id, parent_id),
            )
    if 'approved_at' not in columns:
        c.execute('ALTER TABLE knowledge_assets ADD COLUMN approved_at TEXT')
    c.execute('CREATE INDEX IF NOT EXISTS idx_asset_predecessor ON knowledge_assets(supersedes_asset_id)')
    conn.commit()


def _migrate_review_feedback_schema():
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        '''
        CREATE TABLE IF NOT EXISTS review_comments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_type TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            from_status TEXT,
            to_status TEXT,
            author_actor_id INTEGER,
            created_at TEXT NOT NULL,
            message TEXT NOT NULL
        )
        '''
    )
    c.execute('CREATE INDEX IF NOT EXISTS idx_review_comments_item ON review_comments(item_type, item_id, created_at DESC)')

    process_cols = _get_table_columns('processes')
    for name, ddl in [
        ('last_feedback_at', 'TEXT NULL'),
        ('last_feedback_by', 'INTEGER NULL'),
        ('last_feedback_message', 'TEXT NULL'),
        ('has_pending_feedback', 'INTEGER NOT NULL DEFAULT 0'),
    ]:
        if name not in process_cols:
            c.execute(f'ALTER TABLE processes ADD COLUMN {name} {ddl}')

    asset_cols = _get_table_columns('knowledge_assets')
    for name, ddl in [
        ('last_feedback_at', 'TEXT NULL'),
        ('last_feedback_by', 'INTEGER NULL'),
        ('last_feedback_message', 'TEXT NULL'),
        ('has_pending_feedback', 'INTEGER NOT NULL DEFAULT 0'),
    ]:
        if name not in asset_cols:
            c.execute(f'ALTER TABLE knowledge_assets ADD COLUMN {name} {ddl}')
    conn.commit()


def _migrate_retention_disposal_schema():
    """Add retention/disposal columns to knowledge_assets and create disposal_register."""
    conn = get_connection()
    c = conn.cursor()
    asset_cols = _get_table_columns('knowledge_assets')
    for name, ddl in [
        ('retention_category', 'TEXT NULL'),
        ('retention_period_years', 'INTEGER NULL'),
        ('disposal_approved_by', 'INTEGER NULL'),
        ('disposal_date', 'TEXT NULL'),
        ('disposal_reason', 'TEXT NULL'),
    ]:
        if name not in asset_cols:
            c.execute(f'ALTER TABLE knowledge_assets ADD COLUMN {name} {ddl}')
    c.execute(
        '''
        CREATE TABLE IF NOT EXISTS disposal_register(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id INTEGER,
            asset_title TEXT,
            version TEXT,
            reason TEXT,
            disposal_date TEXT,
            approver_actor_id INTEGER,
            evidence_notes TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        '''
    )
    conn.commit()


def insert_disposal_record(asset_id, asset_title, version, reason, disposal_date,
                           approver_actor_id, evidence_notes, actor_id=None):
    """Write a disposal record and update the knowledge asset disposal fields."""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        '''
        INSERT INTO disposal_register(asset_id, asset_title, version, reason,
            disposal_date, approver_actor_id, evidence_notes, created_at)
        VALUES(?,?,?,?,?,?,?,?)
        ''',
        (asset_id, asset_title, version, reason, disposal_date,
         approver_actor_id, evidence_notes,
         utc_now().isoformat(timespec='seconds'))
    )
    c.execute(
        '''
        UPDATE knowledge_assets
           SET disposal_approved_by=?, disposal_date=?, disposal_reason=?, updated_at=?
         WHERE id=?
        ''',
        (approver_actor_id, disposal_date, reason,
         utc_now().isoformat(timespec='seconds'), asset_id)
    )
    conn.commit()
    log_audit(actor_id, 'DISPOSE', 'knowledge_asset', asset_id,
              None, {'disposal_date': disposal_date, 'reason': reason,
                     'approver_actor_id': approver_actor_id},
              context='Disposal', notes=f'Disposed: {reason}')


def get_disposal_register():
    """Return all disposal register rows with approver name."""
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT dr.id, dr.asset_id, dr.asset_title, dr.version, dr.reason,
               dr.disposal_date, dr.approver_actor_id,
               COALESCE(a.name, '') AS approver_name,
               dr.evidence_notes, dr.created_at
          FROM disposal_register dr
          LEFT JOIN actors a ON a.id = dr.approver_actor_id
         ORDER BY dr.created_at DESC
        '''
    ).fetchall()
    cols = [d[0] for d in c.description]
    return [dict(zip(cols, r)) for r in rows]


def get_disposal_record(disposal_id):
    """Return a single disposal record (with approver name) by id, or None."""
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT dr.id, dr.asset_id, dr.asset_title, dr.version, dr.reason,
               dr.disposal_date, dr.approver_actor_id,
               COALESCE(a.name, '') AS approver_name,
               dr.evidence_notes, dr.created_at
          FROM disposal_register dr
          LEFT JOIN actors a ON a.id = dr.approver_actor_id
         WHERE dr.id=?
        ''',
        (disposal_id,),
    ).fetchone()
    if not row:
        return None
    cols = [d[0] for d in c.description]
    return dict(zip(cols, row))


def update_disposal_record(disposal_id, asset_id, asset_title, version, reason,
                           disposal_date, approver_actor_id, evidence_notes,
                           actor_id=None):
    """Update an existing disposal record. Logs to audit."""
    conn = get_connection()
    c = conn.cursor()
    before_row = c.execute(
        'SELECT * FROM disposal_register WHERE id=?', (disposal_id,)
    ).fetchone()
    before = _row_to_dict(c, before_row) if before_row else None
    c.execute(
        '''
        UPDATE disposal_register
           SET asset_id=?, asset_title=?, version=?, reason=?,
               disposal_date=?, approver_actor_id=?, evidence_notes=?
         WHERE id=?
        ''',
        (asset_id, asset_title, version, reason, disposal_date,
         approver_actor_id, evidence_notes, disposal_id),
    )
    conn.commit()
    after_row = c.execute(
        'SELECT * FROM disposal_register WHERE id=?', (disposal_id,)
    ).fetchone()
    after = _row_to_dict(c, after_row) if after_row else None
    log_audit(actor_id, 'UPDATE', 'disposal_record', disposal_id, before, after,
              context='Disposal', notes=f'Updated: {reason}')


def update_knowledge_asset_retention(asset_id, retention_category, retention_period_years,
                                     actor_id=None):
    """Update only the retention fields on a knowledge asset."""
    before = _get_asset_row(asset_id)
    if not before:
        return
    c = get_connection().cursor()
    c.execute(
        'UPDATE knowledge_assets SET retention_category=?, retention_period_years=?, updated_at=? WHERE id=?',
        (retention_category or None,
         int(retention_period_years) if str(retention_period_years).strip().isdigit() else None,
         utc_now().isoformat(timespec='seconds'),
         asset_id)
    )
    get_connection().commit()
    after = _get_asset_row(asset_id)
    if before != after:
        log_audit(actor_id, 'UPDATE', 'knowledge_asset', asset_id, before, after,
                  context='Retention', notes='Retention fields updated.')


def _migrate_strategy_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_strategies(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            summary TEXT,
            context_problem_statement TEXT,
            scope_description TEXT,
            status TEXT NOT NULL DEFAULT 'Draft',
            version TEXT NOT NULL DEFAULT 'v1.0',
            owner_actor_id INTEGER,
            reviewer_actor_id INTEGER,
            effective_date TEXT,
            review_frequency TEXT,
            next_review_date TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            approved_at TEXT,
            archived_at TEXT,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS km_strategy_objectives(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_id INTEGER NOT NULL,
            objective_title TEXT NOT NULL,
            objective_description TEXT,
            baseline_value REAL,
            target_value REAL,
            target_metric_name TEXT,
            due_date TEXT,
            priority TEXT,
            owner_actor_id INTEGER,
            status TEXT NOT NULL DEFAULT 'Not Started',
            notes TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(strategy_id) REFERENCES km_strategies(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_strategy_domains(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_id INTEGER NOT NULL,
            domain_or_process_name TEXT NOT NULL,
            rationale TEXT,
            priority TEXT,
            process_id INTEGER,
            owner_actor_id INTEGER,
            status TEXT NOT NULL DEFAULT 'Planned',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(strategy_id) REFERENCES km_strategies(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_strategy_roadmap_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_id INTEGER NOT NULL,
            phase TEXT,
            title TEXT NOT NULL,
            description TEXT,
            planned_start TEXT,
            planned_end TEXT,
            owner_actor_id INTEGER,
            status TEXT NOT NULL DEFAULT 'Planned',
            dependency_notes TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(strategy_id) REFERENCES km_strategies(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_strategy_kpi_targets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_id INTEGER NOT NULL,
            metric_name TEXT NOT NULL,
            target_value REAL,
            cadence TEXT,
            rationale TEXT,
            owner_actor_id INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(strategy_id) REFERENCES km_strategies(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_strategy_review_log(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            strategy_id INTEGER NOT NULL,
            review_date TEXT NOT NULL,
            actor_id INTEGER,
            action TEXT NOT NULL,
            comments TEXT,
            resulting_status TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY(strategy_id) REFERENCES km_strategies(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_km_strategies_status ON km_strategies(status);
        CREATE INDEX IF NOT EXISTS idx_km_strategy_objectives_strategy ON km_strategy_objectives(strategy_id);
        CREATE INDEX IF NOT EXISTS idx_km_strategy_domains_strategy ON km_strategy_domains(strategy_id);
        CREATE INDEX IF NOT EXISTS idx_km_strategy_roadmap_strategy ON km_strategy_roadmap_items(strategy_id);
        CREATE INDEX IF NOT EXISTS idx_km_strategy_kpi_strategy ON km_strategy_kpi_targets(strategy_id);
        CREATE INDEX IF NOT EXISTS idx_km_strategy_reviews_strategy ON km_strategy_review_log(strategy_id);
        '''
    )
    conn.commit()


def _migrate_sharing_culture_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_onboarding_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            linked_target TEXT,
            target_roles TEXT,
            is_active INTEGER NOT NULL DEFAULT 1,
            display_order INTEGER NOT NULL DEFAULT 100,
            created_by_actor_id INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS km_actor_onboarding_progress(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_id INTEGER NOT NULL,
            onboarding_item_id INTEGER NOT NULL,
            completed_at TEXT NOT NULL,
            UNIQUE(actor_id, onboarding_item_id),
            FOREIGN KEY(onboarding_item_id) REFERENCES km_onboarding_items(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_contribution_routines(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            scope_type TEXT NOT NULL DEFAULT 'All',
            scope_value TEXT,
            start_date TEXT,
            due_date TEXT,
            status TEXT NOT NULL DEFAULT 'Active',
            owner_actor_id INTEGER,
            linked_strategy_domain_id INTEGER,
            linked_process_id INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS km_routine_participants(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            routine_id INTEGER NOT NULL,
            actor_id INTEGER NOT NULL,
            joined_at TEXT NOT NULL,
            UNIQUE(routine_id, actor_id),
            FOREIGN KEY(routine_id) REFERENCES km_contribution_routines(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_community_groups(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            domain_theme TEXT,
            purpose TEXT,
            facilitator_actor_id INTEGER,
            is_active INTEGER NOT NULL DEFAULT 1,
            linked_process_id INTEGER,
            linked_strategy_domain_id INTEGER,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS km_community_members(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            community_id INTEGER NOT NULL,
            actor_id INTEGER NOT NULL,
            role_label TEXT,
            joined_at TEXT NOT NULL,
            UNIQUE(community_id, actor_id),
            FOREIGN KEY(community_id) REFERENCES km_community_groups(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_community_highlights(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            community_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            summary TEXT,
            highlight_date TEXT,
            created_by_actor_id INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(community_id) REFERENCES km_community_groups(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_feedback_entries(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            category TEXT NOT NULL DEFAULT 'other',
            linked_item_type TEXT,
            linked_item_id INTEGER,
            submitted_by_actor_id INTEGER NOT NULL,
            assigned_to_actor_id INTEGER,
            status TEXT NOT NULL DEFAULT 'Open',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            resolution_notes TEXT
        );

        CREATE TABLE IF NOT EXISTS km_recognition_entries(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            reason TEXT,
            award_date TEXT,
            created_by_actor_id INTEGER,
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS km_feedback_promotions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback_entry_id INTEGER NOT NULL,
            promotion_type TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Proposed',
            created_by_actor_id INTEGER NOT NULL,
            reviewed_by_actor_id INTEGER,
            assigned_to_actor_id INTEGER,
            rationale TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            decided_at TEXT,
            closed_at TEXT,
            linked_entity_type TEXT,
            linked_entity_id INTEGER,
            notes TEXT,
            FOREIGN KEY(feedback_entry_id) REFERENCES km_feedback_entries(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_improvement_actions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            promotion_id INTEGER NOT NULL,
            feedback_entry_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            owner_actor_id INTEGER,
            due_date TEXT,
            status TEXT NOT NULL DEFAULT 'Open',
            linked_process_id INTEGER,
            linked_asset_id INTEGER,
            linked_strategy_id INTEGER,
            closure_notes TEXT,
            closure_category TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            closed_at TEXT,
            FOREIGN KEY(promotion_id) REFERENCES km_feedback_promotions(id) ON DELETE CASCADE,
            FOREIGN KEY(feedback_entry_id) REFERENCES km_feedback_entries(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS km_strategy_candidates(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            promotion_id INTEGER NOT NULL,
            feedback_entry_id INTEGER NOT NULL,
            strategy_id INTEGER,
            objective_id INTEGER,
            domain_id INTEGER,
            title TEXT NOT NULL,
            summary TEXT,
            disposition TEXT NOT NULL DEFAULT 'Pending Strategy Review',
            disposition_rationale TEXT,
            reviewed_at TEXT,
            incorporated_at TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(promotion_id) REFERENCES km_feedback_promotions(id) ON DELETE CASCADE,
            FOREIGN KEY(feedback_entry_id) REFERENCES km_feedback_entries(id) ON DELETE CASCADE,
            FOREIGN KEY(strategy_id) REFERENCES km_strategies(id) ON DELETE SET NULL
        );

        CREATE INDEX IF NOT EXISTS idx_km_onboarding_active ON km_onboarding_items(is_active, display_order);
        CREATE INDEX IF NOT EXISTS idx_km_onboarding_progress_actor ON km_actor_onboarding_progress(actor_id);
        CREATE INDEX IF NOT EXISTS idx_km_routines_status ON km_contribution_routines(status);
        CREATE INDEX IF NOT EXISTS idx_km_routine_participants_actor ON km_routine_participants(actor_id);
        CREATE INDEX IF NOT EXISTS idx_km_communities_active ON km_community_groups(is_active);
        CREATE INDEX IF NOT EXISTS idx_km_feedback_status ON km_feedback_entries(status, category);
        CREATE INDEX IF NOT EXISTS idx_km_recognition_actor ON km_recognition_entries(actor_id, award_date);
        CREATE INDEX IF NOT EXISTS idx_km_feedback_promotions_feedback ON km_feedback_promotions(feedback_entry_id, promotion_type, status);
        CREATE INDEX IF NOT EXISTS idx_km_feedback_promotions_status ON km_feedback_promotions(status, promotion_type);
        CREATE INDEX IF NOT EXISTS idx_km_improvement_actions_status ON km_improvement_actions(status, due_date);
        CREATE INDEX IF NOT EXISTS idx_km_strategy_candidates_disposition ON km_strategy_candidates(disposition);
        '''
    )
    promotion_cols = _get_table_columns('km_feedback_promotions')
    if 'decision_history_json' not in promotion_cols:
        c.execute("ALTER TABLE km_feedback_promotions ADD COLUMN decision_history_json TEXT")
    action_cols = _get_table_columns('km_improvement_actions')
    if 'closure_category' not in action_cols:
        c.execute("ALTER TABLE km_improvement_actions ADD COLUMN closure_category TEXT")
    candidate_cols = _get_table_columns('km_strategy_candidates')
    if 'disposition_rationale' not in candidate_cols:
        c.execute("ALTER TABLE km_strategy_candidates ADD COLUMN disposition_rationale TEXT")
    if 'reviewed_at' not in candidate_cols:
        c.execute("ALTER TABLE km_strategy_candidates ADD COLUMN reviewed_at TEXT")
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_audit_inputs(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            promotion_id INTEGER NOT NULL UNIQUE,
            feedback_entry_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            signal_summary TEXT,
            status TEXT NOT NULL DEFAULT 'Open Signal',
            disposition TEXT NOT NULL DEFAULT 'Pending Review',
            disposition_rationale TEXT,
            owner_actor_id INTEGER,
            merged_into_audit_input_id INTEGER,
            reviewed_at TEXT,
            closed_at TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY(promotion_id) REFERENCES km_feedback_promotions(id) ON DELETE CASCADE,
            FOREIGN KEY(feedback_entry_id) REFERENCES km_feedback_entries(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_km_audit_inputs_disposition ON km_audit_inputs(disposition, status);

        CREATE TABLE IF NOT EXISTS feedback_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            submitter_actor_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            type TEXT NOT NULL CHECK(type IN ('Bug','Suggestion','Question','Compliment')),
            status TEXT NOT NULL DEFAULT 'Open' CHECK(status IN ('Open','In Progress','Resolved','Rejected')),
            owner_actor_id INTEGER,
            resolution_text TEXT,
            created_at TEXT NOT NULL,
            resolved_at TEXT,
            FOREIGN KEY(submitter_actor_id) REFERENCES actors(id),
            FOREIGN KEY(owner_actor_id) REFERENCES actors(id)
        );
        CREATE INDEX IF NOT EXISTS idx_feedback_items_status ON feedback_items(status, type);
        CREATE INDEX IF NOT EXISTS idx_feedback_items_created ON feedback_items(created_at);
        '''
    )
    feedback_items_cols = _get_table_columns('feedback_items')
    expected_feedback_items_cols = [
        ('submitter_actor_id', 'INTEGER NOT NULL DEFAULT 0'),
        ('subject', "TEXT NOT NULL DEFAULT ''"),
        ('description', "TEXT NOT NULL DEFAULT ''"),
        ('type', "TEXT NOT NULL DEFAULT 'Suggestion'"),
        ('status', "TEXT NOT NULL DEFAULT 'Open'"),
        ('owner_actor_id', 'INTEGER'),
        ('resolution_text', 'TEXT'),
        ('created_at', "TEXT NOT NULL DEFAULT ''"),
        ('resolved_at', 'TEXT'),
    ]
    for col_name, col_ddl in expected_feedback_items_cols:
        if col_name not in feedback_items_cols:
            c.execute(f"ALTER TABLE feedback_items ADD COLUMN {col_name} {col_ddl}")
    conn.commit()


def _fts_table_exists(table_name):
    c = get_connection().cursor()
    row = c.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table_name,)).fetchone()
    return bool(row)


def _sync_process_fts(process_id):
    if not _fts_table_exists('process_search_fts'):
        return
    c = get_connection().cursor()
    c.execute('DELETE FROM process_search_fts WHERE process_id=?', (process_id,))
    c.execute(
        '''
        INSERT INTO process_search_fts(process_id, name, description)
        SELECT id, COALESCE(name, ''), COALESCE(description, '')
          FROM processes
         WHERE id=?
        ''',
        (process_id,)
    )


def _sync_knowledge_asset_fts(asset_id):
    if not _fts_table_exists('knowledge_assets_search_fts'):
        return
    c = get_connection().cursor()
    c.execute('DELETE FROM knowledge_assets_search_fts WHERE asset_id=?', (asset_id,))
    c.execute(
        '''
        INSERT INTO knowledge_assets_search_fts(
            asset_id, title, tags, synonyms, acronyms,
            preferred_term_ar, preferred_term_fr,
            context, decision, rationale, options_considered,
            consequences, adr_references,
            problem, symptoms, environment, root_cause,
            resolution_steps, workarounds, verification, ka_references,
            purpose, scope, responsibilities, procedure_steps, sop_references,
            question, answer, category, related_assets,
            checklist_title, checklist_items, checklist_context, checklist_references,
            event_description, what_was_planned, what_happened,
            lessons_learned, recommendations, aar_references
        )
        SELECT
            ka.id,
            COALESCE(ka.title, ''),
            COALESCE(ka.tags, ''),
            COALESCE(ka.synonyms, ''),
            COALESCE(ka.acronyms, ''),
            COALESCE(ka.preferred_term_ar, ''),
            COALESCE(ka.preferred_term_fr, ''),
            COALESCE(ac.context, ''),
            COALESCE(ac.decision, ''),
            COALESCE(ac.rationale, ''),
            COALESCE(ac.options_considered, ''),
            COALESCE(ac.consequences, ''),
            COALESCE(ac."references", ''),
            COALESCE(kc.problem, ''),
            COALESCE(kc.symptoms, ''),
            COALESCE(kc.environment, ''),
            COALESCE(kc.root_cause, ''),
            COALESCE(kc.resolution_steps, ''),
            COALESCE(kc.workarounds, ''),
            COALESCE(kc.verification, ''),
            COALESCE(kc."references", ''),
            COALESCE(sc.purpose, ''),
            COALESCE(sc.scope, ''),
            COALESCE(sc.responsibilities, ''),
            COALESCE(sc.procedure_steps, ''),
            COALESCE(sc."references", ''),
            COALESCE(fc.question, ''),
            COALESCE(fc.answer, ''),
            COALESCE(fc.category, ''),
            COALESCE(fc.related_assets, ''),
            COALESCE(cc.checklist_title, ''),
            COALESCE(cc.checklist_items, ''),
            COALESCE(cc.checklist_context, ''),
            COALESCE(cc."references", ''),
            COALESCE(aarc.event_description, ''),
            COALESCE(aarc.what_was_planned, ''),
            COALESCE(aarc.what_happened, ''),
            COALESCE(aarc.lessons_learned, ''),
            COALESCE(aarc.recommendations, ''),
            COALESCE(aarc."references", '')
          FROM knowledge_assets ka
          LEFT JOIN adr_content ac ON ac.asset_id = ka.id
          LEFT JOIN ka_content kc ON kc.asset_id = ka.id
          LEFT JOIN sop_content sc ON sc.asset_id = ka.id
          LEFT JOIN faq_content fc ON fc.asset_id = ka.id
          LEFT JOIN checklist_content cc ON cc.asset_id = ka.id
          LEFT JOIN aar_content aarc ON aarc.asset_id = ka.id
         WHERE ka.id=?
        ''',
        (asset_id,)
    )


def _row_to_dict(cursor, row):
    if not row:
        return None
    return {d[0]: row[idx] for idx, d in enumerate(cursor.description)}


def _fetch_actor_name(actor_id):
    if actor_id is None:
        return None
    c = get_connection().cursor()
    row = c.execute('SELECT name FROM actors WHERE id=?', (actor_id,)).fetchone()
    return row[0] if row else None


def log_audit(actor_id, action, entity_type, entity_id, before_dict, after_dict, context='', notes='', *, commit=True):
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO audit_log(
            ts, actor_id, actor_name, action, entity_type, entity_id,
            context, before_json, after_json, notes
        ) VALUES(?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            utc_now().isoformat(timespec='seconds'),
            actor_id,
            _fetch_actor_name(actor_id),
            action,
            entity_type,
            entity_id,
            context,
            json.dumps(before_dict, ensure_ascii=False) if before_dict is not None else None,
            json.dumps(after_dict, ensure_ascii=False) if after_dict is not None else None,
            notes,
        )
    )
    if commit:
        get_connection().commit()


def record_item_event(
    entity_type,
    entity_id,
    actor_id,
    event_type,
    from_status=None,
    to_status=None,
    summary='',
    details='',
    version=None,
    context='Governance',
    timestamp=None,
    *,
    commit=True,
):
    """Write a normalized item-level event into audit_log."""
    payload = {
        'event_type': event_type,
        'from_status': from_status,
        'to_status': to_status,
        'summary': (summary or '').strip(),
        'details': (details or '').strip(),
        'version': version,
        'timestamp': timestamp or utc_now().isoformat(timespec='seconds'),
    }
    log_audit(
        actor_id,
        'ITEM_EVENT',
        entity_type,
        entity_id,
        None,
        None,
        context=context,
        notes=json.dumps(payload, ensure_ascii=False),
        commit=commit,
    )


def log_governance_event(entity_type, entity_id, actor_id, event_type, **kwargs):
    """Alias helper for governance/workflow actions."""
    record_item_event(entity_type, entity_id, actor_id, event_type, **kwargs)


def _get_process_row(pid):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM processes WHERE id=?', (pid,)).fetchone()
    return _row_to_dict(c, row)


def _get_actor_row(eid):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM actors WHERE id=?', (eid,)).fetchone()
    return _row_to_dict(c, row)


def _get_task_row(tid):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM tasks WHERE id=?', (tid,)).fetchone()
    return _row_to_dict(c, row)


def _get_asset_row(asset_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM knowledge_assets WHERE id=?', (asset_id,)).fetchone()
    return _row_to_dict(c, row)


def _get_adr_row(asset_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM adr_content WHERE asset_id=?', (asset_id,)).fetchone()
    return _row_to_dict(c, row)


def _get_ka_row(asset_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM ka_content WHERE asset_id=?', (asset_id,)).fetchone()
    return _row_to_dict(c, row)


def _get_sop_row(asset_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM sop_content WHERE asset_id=?', (asset_id,)).fetchone()
    return _row_to_dict(c, row)


def _get_faq_row(asset_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM faq_content WHERE asset_id=?', (asset_id,)).fetchone()
    return _row_to_dict(c, row)


def _get_checklist_row(asset_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM checklist_content WHERE asset_id=?', (asset_id,)).fetchone()
    return _row_to_dict(c, row)


def _get_aar_row(asset_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM aar_content WHERE asset_id=?', (asset_id,)).fetchone()
    return _row_to_dict(c, row)


def get_process_tasks_raw(pid):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT id, process_id, actor_id, category, subtype, label, classification, access_group_id
          FROM tasks
         WHERE process_id=?
         ORDER BY id
        ''',
        (pid,)
    ).fetchall()
    return [
        {
            'id': r[0], 'process_id': r[1], 'actor_id': r[2], 'category': r[3],
            'subtype': r[4], 'label': r[5], 'classification': r[6], 'access_group_id': r[7]
        }
        for r in rows
    ]

# Employee CRUD operations
def insert_employee(name, position, department, institution, role='Viewer', actor_id=None, context='Employees'):
    c = get_connection().cursor()
    c.execute('INSERT OR IGNORE INTO actors(name) VALUES(?)', (name,))
    c.execute('UPDATE actors SET position=?, department=?, institution=?, role=? WHERE name=?',
              (position, department, institution, normalize_role(role), name))
    get_connection().commit()
    c.execute('SELECT id FROM actors WHERE name=?', (name,))
    eid = c.fetchone()[0]
    log_audit(actor_id, 'CREATE', 'actor', eid, None, _get_actor_row(eid), context=context, notes='Actor created or upserted')
    return eid

def get_all_employees():
    c = get_connection().cursor()
    rows = c.execute('''
      SELECT id, name, position, department, institution, role FROM actors ORDER BY name
    ''').fetchall()
    return [(eid, name, pos, dept, inst, normalize_role(role)) for eid, name, pos, dept, inst, role in rows]


def get_employee_role(actor_id):
    c = get_connection().cursor()
    row = c.execute('SELECT role FROM actors WHERE id=?', (actor_id,)).fetchone()
    if not row:
        return ROLES['VIEWER']
    role = normalize_role(row[0])
    return role

def update_employee(eid, name, position, department, institution, role='Viewer', actor_id=None, context='Employees'):
    before = _get_actor_row(eid)
    c = get_connection().cursor()
    c.execute('''
      UPDATE actors
      SET name=?, position=?, department=?, institution=?, role=?
      WHERE id=?
    ''', (name, position, department, institution, normalize_role(role), eid))
    get_connection().commit()
    after = _get_actor_row(eid)
    if before != after:
        log_audit(actor_id, 'UPDATE', 'actor', eid, before, after, context=context)
        if before and after and before.get('role') != after.get('role'):
            log_audit(actor_id, 'ROLE_CHANGE', 'actor', eid, {'role': before.get('role')}, {'role': after.get('role')}, context=context)

def delete_employee(eid):
    c = get_connection().cursor()
    c.execute('DELETE FROM actors WHERE id=?', (eid,))
    get_connection().commit()

# Process CRUD operations
def insert_process(name, description, actor_id=None, context='Process Form', *, commit=True, **metadata):
    """Insert a new process row and return its primary key."""
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO processes(
            name, description, status, version, effective_date,
            review_frequency_months, next_review_date, owner_actor_id,
            validator_actor_id, approved_at, supersedes_process_id, retired_at,
            classification, access_group_id, institution, department,
            last_feedback_at, last_feedback_by, last_feedback_message, has_pending_feedback
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            name,
            description,
            metadata.get('status', 'Draft'),
            metadata.get('version', 'v1.0'),
            metadata.get('effective_date'),
            metadata.get('review_frequency_months'),
            metadata.get('next_review_date'),
            metadata.get('owner_actor_id'),
            metadata.get('validator_actor_id'),
            metadata.get('approved_at'),
            metadata.get('supersedes_process_id'),
            metadata.get('retired_at'),
            metadata.get('classification', 'Internal'),
            metadata.get('access_group_id'),
            metadata.get('institution'),
            metadata.get('department'),
            metadata.get('last_feedback_at'),
            metadata.get('last_feedback_by'),
            metadata.get('last_feedback_message'),
            int(bool(metadata.get('has_pending_feedback', 0))),
        )
    )
    pid = c.lastrowid
    stamp = utc_now().isoformat(timespec='seconds')
    c.execute('UPDATE processes SET created_at=?, updated_at=?, submitted_at=? WHERE id=?',
              (stamp, stamp, stamp if metadata.get('status') == 'Under Review' else None, pid))
    _sync_process_fts(pid)
    log_audit(actor_id, 'CREATE', 'process', pid, None, _get_process_row(pid), context=context, commit=False)
    record_item_event(
        'process', pid, actor_id, 'Created',
        to_status=metadata.get('status', 'Draft'),
        summary='Created process item.',
        version=metadata.get('version', 'v1.0'),
        context=context, commit=False,
    )
    if commit:
        get_connection().commit()
    return pid


def cleanup_abandoned_untitled_drafts(days=7):
    """Remove empty abandoned drafts only when no current records depend on them."""
    from data.process_impact import process_is_referenced
    conn = get_connection()
    with conn:
        rows = conn.execute(
            """
            SELECT id FROM processes
             WHERE status='Draft' AND name='Untitled process'
               AND COALESCE(description,'')='' AND supersedes_process_id IS NULL
               AND NOT EXISTS (SELECT 1 FROM tasks WHERE process_id=processes.id)
               AND NOT EXISTS (SELECT 1 FROM review_comments
                                WHERE item_type='process' AND item_id=processes.id)
               AND EXISTS (
                   SELECT 1 FROM audit_log a
                    WHERE a.entity_type='process' AND a.entity_id=processes.id
                      AND a.action='CREATE' AND datetime(a.ts) <= datetime('now', ?)
               )
            """,
            (f'-{int(days)} days',),
        ).fetchall()
        for (pid,) in rows:
            if process_is_referenced(pid):
                continue
            before = _get_process_row(pid)
            conn.execute("DELETE FROM processes WHERE id=? AND status='Draft'", (pid,))
            _sync_process_fts(pid)
            log_audit(None, 'DELETE', 'process', pid, before, None,
                      context='Abandoned draft cleanup', commit=False)


def update_process(pid, name, description, actor_id=None, context='Process Form', **metadata):
    """Patch only editable draft fields, preserving links, dates and feedback."""
    from governance import can_edit_process
    with get_connection() as conn:
        if not conn.in_transaction:
            conn.execute('BEGIN IMMEDIATE')
        before = _get_process_row(pid)
        if not before or not can_edit_process(before, actor_id, get_employee_role(actor_id)):
            raise PermissionError('Editing requires a current, accessible draft')
        for key in ('status', 'version', 'supersedes_process_id', 'approved_at', 'retired_at'):
            if key in metadata and metadata[key] != before[key]:
                raise ValueError('Use process workflow controls to change version or status')
        supplied = dict(metadata, name=name, description=description)
        fields = ('name', 'description', 'effective_date', 'review_frequency_months',
                  'next_review_date', 'owner_actor_id', 'validator_actor_id',
                  'classification', 'access_group_id', 'institution', 'department')
        changes = {k: supplied[k] for k in fields if k in supplied and supplied[k] != before[k]}
        if not changes:
            return
        changes['updated_at'] = utc_now().isoformat(timespec='seconds')
        assignments = ', '.join(f'{key}=?' for key in changes)
        conn.execute(f'UPDATE processes SET {assignments} WHERE id=?', (*changes.values(), pid))
        _sync_process_fts(pid)
        after = _get_process_row(pid)
        access_changed = 'classification' in changes or 'access_group_id' in changes
        log_audit(actor_id, 'ACCESS_CHANGE' if access_changed else 'UPDATE',
                  'process', pid, before, after, context=context, commit=False)
        record_item_event('process', pid, actor_id, 'Edited',
                          from_status=before['status'], to_status=after['status'],
                          summary='Edited process details.', version=after['version'],
                          context=context, commit=False)


def update_process_name(pid, name, actor_id=None, context='Process Form Autosave'):
    """The same edit policy applies to delayed name saves."""
    current = _get_process_row(pid)
    if current:
        update_process(pid, name, current['description'], actor_id=actor_id, context=context)


def get_all_processes():
    c = get_connection().cursor()
    rows = c.execute('SELECT id, name, description, status, classification, access_group_id FROM processes ORDER BY id').fetchall()
    return [(pid, name, desc, normalize_status(status), classification, access_group_id) for pid, name, desc, status, classification, access_group_id in rows]


def count_tasks():
    c = get_connection().cursor()
    row = c.execute('SELECT COUNT(*) FROM tasks').fetchone()
    return int(row[0]) if row else 0


def get_process_catalog():
    """Return process listing with task counts via one query for fast UI loading."""
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT
            p.id,
            p.name,
            p.description,
            p.status,
            p.version,
            p.owner_actor_id,
            p.validator_actor_id,
            p.effective_date,
            p.classification,
            p.access_group_id,
            COALESCE(tc.cnt, 0) AS task_count
        FROM processes p
        LEFT JOIN (
            SELECT process_id, COUNT(*) AS cnt
            FROM tasks
            GROUP BY process_id
        ) tc ON tc.process_id = p.id
        ORDER BY p.id DESC
        '''
    ).fetchall()
    keys = [
        'id', 'name', 'description', 'status', 'version', 'owner_actor_id',
        'validator_actor_id', 'effective_date', 'classification', 'access_group_id', 'task_count'
    ]
    items = []
    for row in rows:
        item = dict(zip(keys, row))
        item['status'] = normalize_status(item.get('status'))
        item['task_count'] = int(item.get('task_count') or 0)
        items.append(item)
    return items


def get_governance_process_rows(status=None, overdue_only=False, limit=500):
    c = get_connection().cursor()
    where = []
    params = []
    if status:
        where.append('COALESCE(p.status,\'Draft\') = ?')
        params.append(status)
    if overdue_only:
        where.append("COALESCE(p.status,'Draft') = 'Published'")
        where.append("COALESCE(p.next_review_date, '') <> ''")
        where.append('date(p.next_review_date) < date(\'now\')')
    where_sql = ('WHERE ' + ' AND '.join(where)) if where else ''
    rows = c.execute(
        f'''
        SELECT
            p.id,
            p.name,
            COALESCE(p.status, 'Draft') AS status,
            COALESCE(p.classification, 'Internal') AS classification,
            p.access_group_id,
            p.owner_actor_id,
            p.validator_actor_id,
            p.effective_date,
            p.next_review_date,
            p.approved_at
        FROM processes p
        {where_sql}
        ORDER BY p.id DESC
        LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [
        {
            'id': r[0],
            'name': r[1] or '',
            'status': normalize_status(r[2]),
            'classification': r[3] or 'Internal',
            'access_group_id': r[4],
            'owner_actor_id': r[5],
            'validator_actor_id': r[6],
            'effective_date': r[7],
            'next_review_date': r[8],
            'approved_at': r[9],
        }
        for r in rows
    ]


def search_processes(query_text, limit=100):
    from data.repositories.search_repo import search_processes as _impl
    return _impl(query_text, limit=limit)


def get_process_by_id(pid):
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT id, name, description, status, version, effective_date,
               review_frequency_months, next_review_date, owner_actor_id,
               validator_actor_id, approved_at, supersedes_process_id, retired_at,
               classification, access_group_id, last_reviewed_at, institution, department,
               last_feedback_at, last_feedback_by, last_feedback_message, has_pending_feedback
          FROM processes
         WHERE id=?
        ''',
        (pid,)
    ).fetchone()
    if not row:
        return None
    keys = [
        'id', 'name', 'description', 'status', 'version', 'effective_date',
        'review_frequency_months', 'next_review_date', 'owner_actor_id',
        'validator_actor_id', 'approved_at', 'supersedes_process_id', 'retired_at',
        'classification', 'access_group_id', 'last_reviewed_at', 'institution', 'department',
        'last_feedback_at', 'last_feedback_by', 'last_feedback_message', 'has_pending_feedback'
    ]
    item = dict(zip(keys, row))
    item['status'] = normalize_status(item.get('status'))
    return item


def get_process(pid):
    """Return a normalized process record by id."""
    return get_process_by_id(pid)


def insert_knowledge_asset(title, actor_id=None, context='Knowledge Assets', initialize_content=True, **metadata):
    c = get_connection().cursor()
    now = utc_now().isoformat(timespec='seconds')
    c.execute(
        '''
        INSERT INTO knowledge_assets(
            asset_type, title, status, version, process_id, owner_actor_id,
            validator_actor_id, effective_date, review_frequency_months,
            next_review_date, last_reviewed_at, classification, access_group_id,
            tags, preferred_term_ar, preferred_term_fr, synonyms, acronyms,
            last_feedback_at, last_feedback_by, last_feedback_message, has_pending_feedback,
            created_at, updated_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            metadata.get('asset_type', 'ADR'),
            title,
            metadata.get('status', 'Draft'),
            metadata.get('version', 'v1.0'),
            metadata.get('process_id'),
            metadata.get('owner_actor_id'),
            metadata.get('validator_actor_id'),
            metadata.get('effective_date'),
            metadata.get('review_frequency_months'),
            metadata.get('next_review_date'),
            metadata.get('last_reviewed_at'),
            metadata.get('classification', 'Internal'),
            metadata.get('access_group_id'),
            metadata.get('tags'),
            metadata.get('preferred_term_ar'),
            metadata.get('preferred_term_fr'),
            metadata.get('synonyms'),
            metadata.get('acronyms'),
            metadata.get('last_feedback_at'),
            metadata.get('last_feedback_by'),
            metadata.get('last_feedback_message'),
            int(bool(metadata.get('has_pending_feedback', 0))),
            now,
            now,
        )
    )
    aid = c.lastrowid
    if metadata.get('status') == 'Under Review':
        c.execute('UPDATE knowledge_assets SET submitted_at=created_at WHERE id=?', (aid,))
    asset_type = (metadata.get('asset_type') or 'ADR').upper()
    if initialize_content:
        if asset_type == 'KA':
            c.execute('INSERT INTO ka_content(asset_id, problem, symptoms, environment, root_cause, resolution_steps, workarounds, verification, "references") VALUES(?,?,?,?,?,?,?,?,?)',
                      (aid, '', '', '', '', '', '', '', ''))
        elif asset_type == 'SOP':
            c.execute('INSERT INTO sop_content(asset_id, purpose, scope, responsibilities, procedure_steps, "references") VALUES(?,?,?,?,?,?)',
                      (aid, '', '', '', '', ''))
        elif asset_type == 'FAQ':
            c.execute('INSERT INTO faq_content(asset_id, question, answer, category, related_assets) VALUES(?,?,?,?,?)',
                      (aid, '', '', '', ''))
        elif asset_type == 'CHECKLIST':
            c.execute('INSERT INTO checklist_content(asset_id, checklist_title, checklist_items, checklist_context, "references") VALUES(?,?,?,?,?)',
                      (aid, '', '', '', ''))
        elif asset_type == 'AAR':
            c.execute('INSERT INTO aar_content(asset_id, event_description, what_was_planned, what_happened, lessons_learned, recommendations, "references") VALUES(?,?,?,?,?,?,?)',
                      (aid, '', '', '', '', '', ''))
        else:
            c.execute('INSERT INTO adr_content(asset_id, context, decision, rationale, options_considered, consequences, "references") VALUES(?,?,?,?,?,?,?)',
                      (aid, '', '', '', '', '', ''))
    _sync_knowledge_asset_fts(aid)
    get_connection().commit()
    log_audit(actor_id, 'CREATE', 'knowledge_asset', aid, None, _get_asset_row(aid), context=context)
    record_item_event('knowledge_asset', aid, actor_id, 'Created', to_status=metadata.get('status', 'Draft'), summary=f'Created {asset_type} item.', version=metadata.get('version', 'v1.0'), context=context)
    return aid


_ASSET_METADATA_FIELDS = (
    'title', 'process_id', 'owner_actor_id', 'validator_actor_id', 'effective_date',
    'review_frequency_months', 'next_review_date', 'last_reviewed_at', 'classification',
    'access_group_id', 'tags', 'preferred_term_ar', 'preferred_term_fr', 'synonyms',
    'acronyms', 'last_feedback_at', 'last_feedback_by', 'last_feedback_message',
    'has_pending_feedback',
)


def update_knowledge_asset(asset_id, actor_id=None, context='Knowledge Assets', **metadata):
    """Patch only supplied fields. Explicit None still clears nullable fields."""
    before = _get_asset_row(asset_id)
    if not before:
        return
    for name in ('status', 'version', 'asset_type', 'supersedes_asset_id'):
        if name in metadata and metadata[name] != before[name]:
            raise ValueError(f'Use the asset lifecycle operation to change {name}.')
    changes = {key: metadata[key] for key in _ASSET_METADATA_FIELDS
               if key in metadata and metadata[key] != before[key]}
    if not changes:
        return
    if 'has_pending_feedback' in changes:
        changes['has_pending_feedback'] = int(bool(changes['has_pending_feedback']))
    changes['updated_at'] = utc_now().isoformat(timespec='seconds')
    assignments = ', '.join(f'{key}=?' for key in changes)
    with get_connection() as conn:
        conn.execute(f'UPDATE knowledge_assets SET {assignments} WHERE id=?', (*changes.values(), asset_id))
        _sync_knowledge_asset_fts(asset_id)
        after = _get_asset_row(asset_id)
        log_audit(actor_id, 'UPDATE', 'knowledge_asset', asset_id, before, after, context=context, commit=False)
        record_item_event('knowledge_asset', asset_id, actor_id, 'Edited',
                          from_status=before['status'], to_status=after['status'],
                          summary='Edited asset details.', version=after['version'], context=context, commit=False)


def _audit_asset_content(actor_id, table, asset_id, before, after, context):
    if before != after:
        version = _get_asset_row(asset_id)['version']
        log_audit(actor_id, 'CREATE' if before is None else 'UPDATE', table, asset_id,
                  before, after, context=context, notes=f'version={version}')


def update_adr_content(asset_id, payload, actor_id=None, context='Knowledge Assets'):
    before = _get_adr_row(asset_id)
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO adr_content(asset_id, context, decision, rationale, options_considered, consequences, "references")
        VALUES(?,?,?,?,?,?,?)
        ON CONFLICT(asset_id) DO UPDATE SET
          context=excluded.context,
          decision=excluded.decision,
          rationale=excluded.rationale,
          options_considered=excluded.options_considered,
          consequences=excluded.consequences,
          "references"=excluded."references"
        ''',
        (
            asset_id,
            payload.get('context'),
            payload.get('decision'),
            payload.get('rationale'),
            payload.get('options_considered'),
            payload.get('consequences'),
            payload.get('references'),
        )
    )
    c.execute('UPDATE knowledge_assets SET updated_at=? WHERE id=?', (utc_now().isoformat(timespec='seconds'), asset_id))
    _sync_knowledge_asset_fts(asset_id)
    get_connection().commit()
    after = _get_adr_row(asset_id)
    _audit_asset_content(actor_id, 'adr_content', asset_id, before, after, context)


def update_ka_content(asset_id, payload, actor_id=None, context='Knowledge Assets'):
    before = _get_ka_row(asset_id)
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO ka_content(asset_id, problem, symptoms, environment, root_cause, resolution_steps, workarounds, verification, "references")
        VALUES(?,?,?,?,?,?,?,?,?)
        ON CONFLICT(asset_id) DO UPDATE SET
          problem=excluded.problem,
          symptoms=excluded.symptoms,
          environment=excluded.environment,
          root_cause=excluded.root_cause,
          resolution_steps=excluded.resolution_steps,
          workarounds=excluded.workarounds,
          verification=excluded.verification,
          "references"=excluded."references"
        ''',
        (
            asset_id,
            payload.get('problem'),
            payload.get('symptoms'),
            payload.get('environment'),
            payload.get('root_cause'),
            payload.get('resolution_steps'),
            payload.get('workarounds'),
            payload.get('verification'),
            payload.get('references'),
        )
    )
    c.execute('UPDATE knowledge_assets SET updated_at=? WHERE id=?', (utc_now().isoformat(timespec='seconds'), asset_id))
    _sync_knowledge_asset_fts(asset_id)
    get_connection().commit()
    after = _get_ka_row(asset_id)
    _audit_asset_content(actor_id, 'ka_content', asset_id, before, after, context)


def update_sop_content(asset_id, payload, actor_id=None, context='Knowledge Assets'):
    before = _get_sop_row(asset_id)
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO sop_content(asset_id, purpose, scope, responsibilities, procedure_steps, "references")
        VALUES(?,?,?,?,?,?)
        ON CONFLICT(asset_id) DO UPDATE SET
          purpose=excluded.purpose,
          scope=excluded.scope,
          responsibilities=excluded.responsibilities,
          procedure_steps=excluded.procedure_steps,
          "references"=excluded."references"
        ''',
        (
            asset_id,
            payload.get('purpose'),
            payload.get('scope'),
            payload.get('responsibilities'),
            payload.get('procedure_steps'),
            payload.get('references'),
        )
    )
    c.execute('UPDATE knowledge_assets SET updated_at=? WHERE id=?', (utc_now().isoformat(timespec='seconds'), asset_id))
    _sync_knowledge_asset_fts(asset_id)
    get_connection().commit()
    after = _get_sop_row(asset_id)
    _audit_asset_content(actor_id, 'sop_content', asset_id, before, after, context)


def update_faq_content(asset_id, payload, actor_id=None, context='Knowledge Assets'):
    before = _get_faq_row(asset_id)
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO faq_content(asset_id, question, answer, category, related_assets)
        VALUES(?,?,?,?,?)
        ON CONFLICT(asset_id) DO UPDATE SET
          question=excluded.question,
          answer=excluded.answer,
          category=excluded.category,
          related_assets=excluded.related_assets
        ''',
        (
            asset_id,
            payload.get('question'),
            payload.get('answer'),
            payload.get('category'),
            payload.get('related_assets'),
        )
    )
    c.execute('UPDATE knowledge_assets SET updated_at=? WHERE id=?', (utc_now().isoformat(timespec='seconds'), asset_id))
    _sync_knowledge_asset_fts(asset_id)
    get_connection().commit()
    after = _get_faq_row(asset_id)
    _audit_asset_content(actor_id, 'faq_content', asset_id, before, after, context)


def update_checklist_content(asset_id, payload, actor_id=None, context='Knowledge Assets'):
    before = _get_checklist_row(asset_id)
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO checklist_content(asset_id, checklist_title, checklist_items, checklist_context, "references")
        VALUES(?,?,?,?,?)
        ON CONFLICT(asset_id) DO UPDATE SET
          checklist_title=excluded.checklist_title,
          checklist_items=excluded.checklist_items,
          checklist_context=excluded.checklist_context,
          "references"=excluded."references"
        ''',
        (
            asset_id,
            payload.get('checklist_title'),
            payload.get('checklist_items'),
            payload.get('checklist_context'),
            payload.get('references'),
        )
    )
    c.execute('UPDATE knowledge_assets SET updated_at=? WHERE id=?', (utc_now().isoformat(timespec='seconds'), asset_id))
    _sync_knowledge_asset_fts(asset_id)
    get_connection().commit()
    after = _get_checklist_row(asset_id)
    _audit_asset_content(actor_id, 'checklist_content', asset_id, before, after, context)


def update_aar_content(asset_id, payload, actor_id=None, context='Knowledge Assets'):
    before = _get_aar_row(asset_id)
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO aar_content(asset_id, event_description, what_was_planned, what_happened, lessons_learned, recommendations, "references")
        VALUES(?,?,?,?,?,?,?)
        ON CONFLICT(asset_id) DO UPDATE SET
          event_description=excluded.event_description,
          what_was_planned=excluded.what_was_planned,
          what_happened=excluded.what_happened,
          lessons_learned=excluded.lessons_learned,
          recommendations=excluded.recommendations,
          "references"=excluded."references"
        ''',
        (
            asset_id,
            payload.get('event_description'),
            payload.get('what_was_planned'),
            payload.get('what_happened'),
            payload.get('lessons_learned'),
            payload.get('recommendations'),
            payload.get('references'),
        )
    )
    c.execute('UPDATE knowledge_assets SET updated_at=? WHERE id=?', (utc_now().isoformat(timespec='seconds'), asset_id))
    _sync_knowledge_asset_fts(asset_id)
    get_connection().commit()
    after = _get_aar_row(asset_id)
    _audit_asset_content(actor_id, 'aar_content', asset_id, before, after, context)


def get_knowledge_asset(asset_id):
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT ka.*,
               ac.context, ac.decision, ac.rationale, ac.options_considered, ac.consequences, ac."references",
               kc.problem, kc.symptoms, kc.environment, kc.root_cause, kc.resolution_steps,
               kc.workarounds, kc.verification,
               sc.purpose, sc.scope, sc.responsibilities, sc.procedure_steps,
               fc.question, fc.answer, fc.category, fc.related_assets,
               cc.checklist_title, cc.checklist_items, cc.checklist_context,
               aarc.event_description, aarc.what_was_planned, aarc.what_happened,
               aarc.lessons_learned, aarc.recommendations,
               COALESCE(aarc."references", cc."references", sc."references", kc."references", ac."references") as merged_references
          FROM knowledge_assets ka
          LEFT JOIN adr_content ac ON ac.asset_id = ka.id
          LEFT JOIN ka_content kc ON kc.asset_id = ka.id
          LEFT JOIN sop_content sc ON sc.asset_id = ka.id
          LEFT JOIN faq_content fc ON fc.asset_id = ka.id
          LEFT JOIN checklist_content cc ON cc.asset_id = ka.id
          LEFT JOIN aar_content aarc ON aarc.asset_id = ka.id
         WHERE ka.id=?
        ''',
        (asset_id,)
    ).fetchone()
    payload = _row_to_dict(c, row)
    if payload is not None:
        payload['references'] = payload.get('merged_references')
    return payload


def get_knowledge_assets_by_ids(asset_ids):
    """Fetch lightweight knowledge asset metadata for a set of IDs."""
    unique_ids = []
    seen = set()
    for aid in asset_ids or []:
        try:
            normalized = int(aid)
        except (TypeError, ValueError):
            continue
        if normalized in seen:
            continue
        seen.add(normalized)
        unique_ids.append(normalized)

    if not unique_ids:
        return []

    placeholders = ','.join('?' for _ in unique_ids)
    c = get_connection().cursor()
    rows = c.execute(
        f'''
        SELECT id, asset_type, title, status, version, process_id, classification, access_group_id
          FROM knowledge_assets
         WHERE id IN ({placeholders})
        ''',
        tuple(unique_ids),
    ).fetchall()
    return [
        {
            'id': r[0], 'asset_type': r[1], 'title': r[2], 'status': r[3], 'version': r[4],
            'process_id': r[5], 'classification': r[6], 'access_group_id': r[7]
        }
        for r in rows
    ]


def get_knowledge_assets_catalog():
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT id, asset_type, title, status, version, process_id, classification, access_group_id,
               updated_at, owner_actor_id, validator_actor_id, next_review_date
          FROM knowledge_assets
         ORDER BY id DESC
        '''
    ).fetchall()
    return [
        {
            'id': r[0], 'asset_type': r[1], 'title': r[2], 'status': r[3], 'version': r[4],
            'process_id': r[5], 'classification': r[6], 'access_group_id': r[7],
            'updated_at': r[8], 'owner_actor_id': r[9], 'validator_actor_id': r[10],
            'next_review_date': r[11],
        }
        for r in rows
    ]


def get_governance_asset_rows(status=None, overdue_only=False, limit=500):
    c = get_connection().cursor()
    where = []
    params = []
    if status:
        where.append('COALESCE(ka.status,\'Draft\') = ?')
        params.append(status)
    if overdue_only:
        where.append("COALESCE(ka.status,'Draft') = 'Published'")
        where.append("COALESCE(ka.next_review_date, '') <> ''")
        where.append('date(ka.next_review_date) < date(\'now\')')
    where_sql = ('WHERE ' + ' AND '.join(where)) if where else ''
    rows = c.execute(
        f'''
        SELECT
            ka.id,
            ka.asset_type,
            ka.title,
            COALESCE(ka.status, 'Draft') AS status,
            COALESCE(ka.classification, 'Internal') AS classification,
            ka.access_group_id,
            ka.owner_actor_id,
            ka.validator_actor_id,
            ka.effective_date,
            ka.next_review_date,
            ka.updated_at
        FROM knowledge_assets ka
        {where_sql}
        ORDER BY ka.id DESC
        LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [
        {
            'id': r[0],
            'asset_type': r[1] or 'ADR',
            'title': r[2] or '',
            'status': normalize_status(r[3]),
            'classification': r[4] or 'Internal',
            'access_group_id': r[5],
            'owner_actor_id': r[6],
            'validator_actor_id': r[7],
            'effective_date': r[8],
            'next_review_date': r[9],
            'updated_at': r[10],
        }
        for r in rows
    ]


def get_review_calendar_process_rows(*args, **kwargs):
    from data.queue_repo import get_review_calendar_process_rows as _impl
    return _impl(*args, **kwargs)


def get_review_calendar_asset_rows(*args, **kwargs):
    from data.queue_repo import get_review_calendar_asset_rows as _impl
    return _impl(*args, **kwargs)


def _parse_iso_date(*args, **kwargs):
    from data.queue_repo import _parse_iso_date as _impl
    return _impl(*args, **kwargs)


def _review_due_bucket(*args, **kwargs):
    from data.queue_repo import _review_due_bucket as _impl
    return _impl(*args, **kwargs)


def _review_role_scope(*args, **kwargs):
    from data.queue_repo import _review_role_scope as _impl
    return _impl(*args, **kwargs)


def print_review_calendar_audit_map(*args, **kwargs):
    from data.queue_repo import print_review_calendar_audit_map as _impl
    return _impl(*args, **kwargs)


def build_review_calendar_rows(*args, **kwargs):
    from data.queue_repo import build_review_calendar_rows as _impl
    return _impl(*args, **kwargs)


def get_my_work_rows(*args, **kwargs):
    from data.queue_repo import get_my_work_rows as _impl
    return _impl(*args, **kwargs)


def _my_work_candidates(*args, **kwargs):
    from data.queue_repo import _my_work_candidates as _impl
    return _impl(*args, **kwargs)


def _queue_row(*args, **kwargs):
    from data.queue_repo import _queue_row as _impl
    return _impl(*args, **kwargs)


def _log_my_work_queue(*args, **kwargs):
    from data.queue_repo import _log_my_work_queue as _impl
    return _impl(*args, **kwargs)


def build_editor_work_queues(*args, **kwargs):
    from data.queue_repo import build_editor_work_queues as _impl
    return _impl(*args, **kwargs)


def build_reviewer_work_queues(*args, **kwargs):
    from data.queue_repo import build_reviewer_work_queues as _impl
    return _impl(*args, **kwargs)


def build_admin_work_queues(*args, **kwargs):
    from data.queue_repo import build_admin_work_queues as _impl
    return _impl(*args, **kwargs)


def build_viewer_work_queues(*args, **kwargs):
    from data.queue_repo import build_viewer_work_queues as _impl
    return _impl(*args, **kwargs)




def log_recent_activity(actor_id, item_type, item_id):
    if not actor_id or item_type not in ('process', 'asset'):
        return
    ts = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO recent_activity(actor_id, item_type, item_id, opened_at)
        VALUES(?,?,?,?)
        ''',
        (int(actor_id), item_type, int(item_id), ts),
    )
    get_connection().commit()


def get_recent_activity_rows(actor_id, limit=20):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT ra.item_type, ra.item_id, ra.opened_at,
               COALESCE(p.name, ka.title, '') AS title,
               COALESCE(ka.asset_type, 'Process') AS asset_type,
               COALESCE(p.status, ka.status, 'Draft') AS status,
               COALESCE(p.classification, ka.classification, 'Internal') AS classification,
               COALESCE(p.access_group_id, ka.access_group_id) AS access_group_id,
               COALESCE(p.owner_actor_id, ka.owner_actor_id) AS owner_actor_id,
               COALESCE(p.validator_actor_id, ka.validator_actor_id) AS validator_actor_id,
               COALESCE(p.next_review_date, ka.next_review_date) AS next_review_date,
               COALESCE(p.version, ka.version, 'v1.0') AS version
          FROM recent_activity ra
          LEFT JOIN processes p
            ON ra.item_type='process' AND p.id=ra.item_id
          LEFT JOIN knowledge_assets ka
            ON ra.item_type='asset' AND ka.id=ra.item_id
         WHERE ra.actor_id=?
         ORDER BY datetime(ra.opened_at) DESC, ra.id DESC
         LIMIT ?
        ''',
        (int(actor_id), int(limit)),
    ).fetchall()
    return [
        {
            'item_type': r[0],
            'id': r[1],
            'when': r[2],
            'title': r[3] or '',
            'asset_type': (r[4] or 'ADR') if r[0] == 'asset' else None,
            'status': normalize_status(r[5]),
            'classification': r[6] or 'Internal',
            'access_group_id': r[7],
            'owner_actor_id': r[8],
            'validator_actor_id': r[9],
            'next_review_date': r[10],
            'version': r[11] or 'v1.0',
        }
        for r in rows
        if r[1] is not None
    ]


def get_bookmark_rows(actor_id, limit=200):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT b.item_type, b.item_id, b.created_at,
               COALESCE(p.name, ka.title, '') AS title,
               COALESCE(ka.asset_type, 'Process') AS asset_type,
               COALESCE(p.status, ka.status, 'Draft') AS status,
               COALESCE(p.classification, ka.classification, 'Internal') AS classification,
               COALESCE(p.access_group_id, ka.access_group_id) AS access_group_id,
               COALESCE(p.owner_actor_id, ka.owner_actor_id) AS owner_actor_id,
               COALESCE(p.validator_actor_id, ka.validator_actor_id) AS validator_actor_id,
               COALESCE(p.next_review_date, ka.next_review_date) AS next_review_date,
               COALESCE(p.version, ka.version, 'v1.0') AS version
          FROM bookmarks b
          LEFT JOIN processes p
            ON b.item_type='process' AND p.id=b.item_id
          LEFT JOIN knowledge_assets ka
            ON b.item_type='asset' AND ka.id=b.item_id
         WHERE b.actor_id=?
         ORDER BY datetime(b.created_at) DESC, b.id DESC
         LIMIT ?
        ''',
        (int(actor_id), int(limit)),
    ).fetchall()
    return [
        {
            'item_type': r[0],
            'id': r[1],
            'created_at': r[2],
            'title': r[3] or '',
            'asset_type': (r[4] or 'ADR') if r[0] == 'asset' else None,
            'status': normalize_status(r[5]),
            'classification': r[6] or 'Internal',
            'access_group_id': r[7],
            'owner_actor_id': r[8],
            'validator_actor_id': r[9],
            'next_review_date': r[10],
            'version': r[11] or 'v1.0',
        }
        for r in rows
        if r[1] is not None
    ]


def add_bookmark(actor_id, item_type, item_id):
    if not actor_id or item_type not in ('process', 'asset'):
        return
    ts = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT OR IGNORE INTO bookmarks(actor_id, item_type, item_id, created_at)
        VALUES(?,?,?,?)
        ''',
        (int(actor_id), item_type, int(item_id), ts),
    )
    get_connection().commit()


def remove_bookmark(actor_id, item_type, item_id):
    if not actor_id or item_type not in ('process', 'asset'):
        return
    c = get_connection().cursor()
    c.execute('DELETE FROM bookmarks WHERE actor_id=? AND item_type=? AND item_id=?', (int(actor_id), item_type, int(item_id)))
    get_connection().commit()


def has_bookmark(actor_id, item_type, item_id):
    if not actor_id or item_type not in ('process', 'asset') or item_id is None:
        return False
    c = get_connection().cursor()
    row = c.execute(
        'SELECT 1 FROM bookmarks WHERE actor_id=? AND item_type=? AND item_id=? LIMIT 1',
        (int(actor_id), item_type, int(item_id)),
    ).fetchone()
    return bool(row)


def bookmark_feature_enabled():
    c = get_connection().cursor()
    row = c.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='bookmarks' LIMIT 1"
    ).fetchone()
    return bool(row)


def get_recent_search_rows(actor_id, limit=20):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT ts, query, asset_type, process_id, seconds_to_open, notes
          FROM retrieval_metrics
         WHERE actor_id=?
         ORDER BY datetime(ts) DESC, id DESC
         LIMIT ?
        ''',
        (int(actor_id), int(limit)),
    ).fetchall()
    return [
        {
            'when': r[0],
            'query': r[1] or '',
            'asset_type': r[2] or 'Process',
            'process_id': r[3],
            'seconds': r[4],
            'notes': r[5] or '',
        }
        for r in rows
    ]


def get_recently_reviewed_rows(actor_id, limit=20):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT al.ts, al.entity_type, al.entity_id,
               COALESCE(p.name, ka.title, '') AS title,
               COALESCE(ka.asset_type, 'Process') AS asset_type
          FROM audit_log al
          LEFT JOIN processes p ON al.entity_type='process' AND p.id=al.entity_id
          LEFT JOIN knowledge_assets ka ON al.entity_type='knowledge_asset' AND ka.id=al.entity_id
         WHERE al.actor_id=?
           AND al.action IN ('MARK_REVIEWED', 'PUBLISH')
           AND al.entity_type IN ('process', 'knowledge_asset')
         ORDER BY datetime(al.ts) DESC, al.id DESC
         LIMIT ?
        ''',
        (int(actor_id), int(limit)),
    ).fetchall()
    out=[]
    for r in rows:
        item_type = 'asset' if r[1] == 'knowledge_asset' else 'process'
        out.append({
            'when': r[0],
            'item_type': item_type,
            'id': r[2],
            'title': r[3] or '',
            'asset_type': (r[4] or 'ADR') if item_type == 'asset' else None,
        })
    return out

class AssetVersionConflict(ValueError):
    """The chosen revision no longer has an unambiguous published predecessor."""


def _require_asset_action(asset, actor_id, action):
    from policy.governance_policy import get_allowed_actions, normalize_actor, normalize_entity

    row = _get_actor_row(actor_id)
    if not row:
        raise PermissionError('An active actor is required.')
    actor = normalize_actor(actor_id, row['role'], get_access_groups_for_actor(actor_id))
    allowed, reason = get_allowed_actions(actor, normalize_entity(asset['asset_type'], asset))[action]
    if not allowed:
        raise PermissionError(reason)


def _write_asset_transition(before, status, actor_id, context, ts):
    asset_id = before['id']
    submitted = status == 'Under Review'
    event_map = {
        'Under Review': 'Resubmitted' if before['has_pending_feedback'] else 'Submitted for Review',
        'Published': 'Approved / Published', 'Retired': 'Retired',
        'Draft': 'Changes Requested', 'Superseded': 'Superseded',
    }
    action = {'Published': 'PUBLISH', 'Retired': 'RETIRE', 'Superseded': 'SUPERSEDE'}.get(status, 'STATUS_CHANGE')
    result = get_connection().execute(
        'UPDATE knowledge_assets SET status=?, updated_at=?, submitted_at=?, '
        'has_pending_feedback=CASE WHEN ? THEN 0 ELSE has_pending_feedback END, '
        'approved_at=CASE WHEN ? THEN ? ELSE approved_at END WHERE id=? AND status=?',
        (status, ts, ts if submitted else None, submitted, status == 'Published', ts, asset_id, before['status']),
    )
    if result.rowcount != 1:
        raise AssetVersionConflict('The current asset state changed.')
    after = _get_asset_row(asset_id)
    summary = f"{before['status']} -> {status}"
    log_audit(actor_id, action, 'knowledge_asset', asset_id, before, after,
              context=context, notes=summary, commit=False)
    record_item_event('knowledge_asset', asset_id, actor_id, event_map[status],
                      from_status=before['status'], to_status=status, summary=summary,
                      version=after['version'], context=context, commit=False)


def _pending_return_comment(conn, kind, row, actor_id):
    """Support v1 callers that recorded this reviewer's feedback immediately before the return."""
    if not row.get('has_pending_feedback') or row.get('last_feedback_by') != actor_id:
        return False
    latest = conn.execute(
        "SELECT author_actor_id,from_status,to_status,message,created_at FROM review_comments "
        "WHERE item_type=? AND item_id=? ORDER BY id DESC LIMIT 1",
        (kind, row['id']),
    ).fetchone()
    return bool(latest and latest == (actor_id, 'Under Review', 'Draft',
                                      row.get('last_feedback_message'), row.get('last_feedback_at'))
                and len((latest[3] or '').strip()) >= 5)


def update_knowledge_asset_status(asset_id, status, actor_id=None, context='Knowledge Assets', *, feedback=None):
    """Review feedback and predecessor supersession commit with the status and its evidence."""
    action = {'Published': 'approve_publish', 'Under Review': 'submit_for_review',
              'Draft': 'request_changes', 'Retired': 'retire'}.get(status)
    if not action or (feedback is not None and status != 'Draft'):
        raise ValueError('Unsupported asset transition.')
    ts = utc_now().isoformat(timespec='seconds')
    with get_connection() as conn:
        if not conn.in_transaction:
            conn.execute('BEGIN IMMEDIATE')
        before = _get_asset_row(asset_id)
        if not before:
            raise ValueError('Asset does not exist.')
        _require_asset_action(before, actor_id, action)
        if status == 'Draft' and feedback is None and not _pending_return_comment(
                conn, 'asset', before, actor_id):
            raise ValueError('Requesting changes requires feedback')
        if feedback is not None:
            add_review_comment('asset', asset_id, before['status'], 'Draft', actor_id, feedback,
                               context=context, commit=False)
        if status == 'Published' and before['supersedes_asset_id'] is not None:
            # A stale or parallel successor must never silently replace the latest approval.
            parent = _get_asset_row(before['supersedes_asset_id'])
            if not parent or parent['status'] != 'Published':
                raise AssetVersionConflict('The predecessor is no longer published.')
            while parent:
                if conn.execute(
                    "SELECT 1 FROM knowledge_assets WHERE supersedes_asset_id=? AND id<>? AND status='Published'",
                    (parent['id'], asset_id),
                ).fetchone():
                    raise AssetVersionConflict('Conflicting published branches require explicit resolution.')
                if parent['status'] == 'Published':
                    _write_asset_transition(parent, 'Superseded', actor_id, context, ts)
                parent = _get_asset_row(parent['supersedes_asset_id']) if parent['supersedes_asset_id'] else None
        _write_asset_transition(before, status, actor_id, context, ts)


def add_review_comment(item_type, item_id, from_status, to_status, author_actor_id, message, *, context='Governance Queue', commit=True):
    msg = (message or '').strip()
    if len(msg) < 5:
        raise ValueError('Review feedback must be at least 5 characters.')
    if item_type not in ('process', 'asset'):
        raise ValueError('item_type must be "process" or "asset"')
    ts = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO review_comments(item_type, item_id, from_status, to_status, author_actor_id, created_at, message)
        VALUES(?,?,?,?,?,?,?)
        ''',
        (item_type, int(item_id), from_status, to_status, author_actor_id, ts, msg),
    )
    if item_type == 'process':
        c.execute(
            '''
            UPDATE processes
               SET has_pending_feedback=1,
                   last_feedback_at=?,
                   last_feedback_by=?,
                   last_feedback_message=?
             WHERE id=?
            ''',
            (ts, author_actor_id, msg, int(item_id)),
        )
    else:
        c.execute(
            '''
            UPDATE knowledge_assets
               SET has_pending_feedback=1,
                   last_feedback_at=?,
                   last_feedback_by=?,
                   last_feedback_message=?,
                   updated_at=?
             WHERE id=?
            ''',
            (ts, author_actor_id, msg, ts, int(item_id)),
        )
    entity_type = 'process' if item_type == 'process' else 'knowledge_asset'
    item = _get_process_row(item_id) if item_type == 'process' else _get_asset_row(item_id)
    record_item_event(entity_type, int(item_id), author_actor_id, 'Feedback Added',
                      from_status=from_status, to_status=to_status, summary='Review feedback added.',
                      details=msg, version=(item or {}).get('version'), context=context, commit=commit)
    return ts


def clear_pending_feedback(item_type, item_id):
    c = get_connection().cursor()
    if item_type == 'process':
        c.execute('UPDATE processes SET has_pending_feedback=0 WHERE id=?', (int(item_id),))
    elif item_type == 'asset':
        c.execute('UPDATE knowledge_assets SET has_pending_feedback=0, updated_at=? WHERE id=?', (utc_now().isoformat(timespec='seconds'), int(item_id)))
    else:
        return
    get_connection().commit()


def get_review_comments(item_type, item_id, limit=25):
    if item_type not in ('process', 'asset'):
        return []
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT rc.id, rc.item_type, rc.item_id, rc.from_status, rc.to_status, rc.author_actor_id,
               rc.created_at, rc.message, COALESCE(a.name, '')
          FROM review_comments rc
          LEFT JOIN actors a ON a.id = rc.author_actor_id
         WHERE rc.item_type=? AND rc.item_id=?
         ORDER BY rc.created_at DESC, rc.id DESC
         LIMIT ?
        ''',
        (item_type, int(item_id), int(limit)),
    ).fetchall()
    return [
        {
            'id': r[0],
            'item_type': r[1],
            'item_id': r[2],
            'from_status': r[3],
            'to_status': r[4],
            'author_actor_id': r[5],
            'created_at': r[6],
            'message': r[7] or '',
            'author_name': r[8] or '',
        }
        for r in rows
    ]


def mark_knowledge_asset_reviewed(asset_id, actor_id=None, context='Knowledge Assets'):
    ts = utc_now().strftime('%Y-%m-%d %H:%M:%S')
    before = _get_asset_row(asset_id)
    if not before:
        raise ValueError('Asset does not exist.')
    _require_asset_action(before, actor_id, 'mark_reviewed')
    next_review = before['next_review_date']
    try:
        months = int(before['review_frequency_months'] or 0)
    except (TypeError, ValueError):
        months = 0
    if months > 0:
        next_review = compute_next_review_date(date.today().isoformat(), months)
    with get_connection() as conn:
        conn.execute(
            'UPDATE knowledge_assets SET last_reviewed_at=?, next_review_date=?, updated_at=? WHERE id=?',
            (ts, next_review, utc_now().isoformat(timespec='seconds'), asset_id),
        )
        log_audit(actor_id, 'MARK_REVIEWED', 'knowledge_asset', asset_id, before,
                  _get_asset_row(asset_id), context=context, commit=False)
        record_item_event('knowledge_asset', asset_id, actor_id, 'Marked Reviewed',
                          from_status=before['status'], to_status=before['status'],
                          summary='Marked reviewed for periodic review.', version=before['version'],
                          context=context, commit=False)
    return ts


_ASSET_CONTENT_TABLES = {
    'ADR': 'adr_content', 'KA': 'ka_content', 'FAQ': 'faq_content',
    'SOP': 'sop_content', 'AAR': 'aar_content', 'CHECKLIST': 'checklist_content',
}


def delete_knowledge_asset(asset_id, actor_id=None, context='Knowledge Assets'):
    before = _get_asset_row(asset_id)
    if not before:
        return
    _require_asset_action(before, actor_id, 'delete')
    with get_connection() as conn:
        conn.execute('DELETE FROM knowledge_assets WHERE id=?', (asset_id,))
        for table in (*_ASSET_CONTENT_TABLES.values(), 'ka_feedback'):
            conn.execute(f'DELETE FROM {table} WHERE asset_id=?', (asset_id,))
        if _fts_table_exists('knowledge_assets_search_fts'):
            conn.execute('DELETE FROM knowledge_assets_search_fts WHERE asset_id=?', (asset_id,))
        log_audit(actor_id, 'DELETE', 'knowledge_asset', asset_id, before, None, context=context, commit=False)
        record_item_event('knowledge_asset', asset_id, actor_id, 'Deleted', from_status=before['status'],
                          summary='Deleted asset.', version=before['version'], context=context, commit=False)


def clone_adr_asset_version(asset_id, actor_id=None, context='Knowledge Assets', bump_type='minor'):
    """Copy one full set of typed fields. Keep the original current until approval."""
    source = _get_asset_row(asset_id)
    if not source:
        return None
    _require_asset_action(source, actor_id, 'create_new_version')
    version = _next_version(source['version'], bump_type)
    ts = utc_now().isoformat(timespec='seconds')
    table = _ASSET_CONTENT_TABLES[source['asset_type'].upper()]
    with get_connection() as conn:
        result = conn.execute(
            """INSERT INTO knowledge_assets(
                asset_type, title, status, version, process_id, owner_actor_id, validator_actor_id,
                effective_date, review_frequency_months, next_review_date, classification,
                access_group_id, tags, preferred_term_ar, preferred_term_fr, synonyms, acronyms,
                retention_category, retention_period_years, supersedes_asset_id, created_at, updated_at)
               SELECT asset_type, title, 'Draft', ?, process_id, owner_actor_id, validator_actor_id,
                      effective_date, review_frequency_months, next_review_date, classification,
                      access_group_id, tags, preferred_term_ar, preferred_term_fr, synonyms, acronyms,
                      retention_category, retention_period_years, id, ?, ?
               FROM knowledge_assets WHERE id=? AND status='Published'
               AND NOT EXISTS (SELECT 1 FROM knowledge_assets WHERE supersedes_asset_id=?)""",
            (version, ts, ts, asset_id, asset_id),
        )
        if result.rowcount != 1:
            raise AssetVersionConflict('This asset already has a successor.')
        new_id = result.lastrowid
        # Copy all content columns for this type, including extension fields.
        cols = [r[1] for r in conn.execute(f'PRAGMA table_info({table})') if r[1] != 'asset_id']
        names = ', '.join('"' + name.replace('"', '""') + '"' for name in cols)
        result = conn.execute(
            f'INSERT INTO {table} (asset_id, {names}) SELECT ?, {names} FROM {table} WHERE asset_id=?',
            (new_id, asset_id),
        )
        if not result.rowcount:
            conn.execute(f'INSERT INTO {table}(asset_id) VALUES(?)', (new_id,))
        _sync_knowledge_asset_fts(new_id)
        child = _get_asset_row(new_id)
        log_audit(actor_id, 'CREATE', 'knowledge_asset', new_id, None, child, context=context, commit=False)
        content = conn.execute(f'SELECT * FROM {table} WHERE asset_id=?', (new_id,))
        log_audit(actor_id, 'CREATE', table, new_id, None, _row_to_dict(content, content.fetchone()),
                  context=context, notes=f'version={version}', commit=False)
        log_audit(actor_id, 'CLONE_VERSION', 'knowledge_asset', asset_id,
                  {'id': asset_id, 'version': source['version']},
                  {'new_asset_id': new_id, 'version': version}, context=context, commit=False)
        record_item_event('knowledge_asset', new_id, actor_id, 'New Version Created',
                          to_status='Draft', summary=f"New version {version} created from {source['version']}",
                          details=f"source_id={asset_id}", version=version, context=context, commit=False)
    return new_id


def search_knowledge_assets(query_text, limit=100, *, visible=None):
    query = (query_text or '').strip()
    if not query:
        return []
    from data.search_terms import asset_search
    return asset_search(get_connection(), query, limit, _fts_table_exists('knowledge_assets_search_fts'), visible)


def mark_process_reviewed(process_id, actor_id=None, context='Process Form', *, strict=False):
    ts = utc_now().strftime('%Y-%m-%d %H:%M:%S')
    before = _get_process_row(process_id)
    if not before:
        raise ValueError('Process does not exist')
    from governance import can_actor_mark_reviewed
    role = get_employee_role(actor_id)
    allowed, reason = can_actor_mark_reviewed(actor_id, role, 'Process', before)
    # Keep the storage API compatible with the original unscheduled
    # confirmation fixture. Every application route requires a schedule.
    if not allowed and (strict or reason != 'next_review_date_missing'
                        or before['validator_actor_id'] != actor_id):
        raise PermissionError(reason)
    next_review_date = before.get('next_review_date')
    freq = before.get('review_frequency_months')
    try:
        freq_int = int(freq) if freq is not None and str(freq).strip() != '' else 0
    except (TypeError, ValueError):
        freq_int = 0
    if freq_int > 0:
        next_review_date = compute_next_review_date(date.today().strftime('%Y-%m-%d'), freq_int)
    with get_connection() as conn:
        conn.execute('UPDATE processes SET last_reviewed_at=?, next_review_date=? WHERE id=?',
                     (ts, next_review_date, process_id))
        after = _get_process_row(process_id)
        log_audit(actor_id, 'MARK_REVIEWED', 'process', process_id, before, after,
                  context=context, notes='Manual review confirmation', commit=False)
        record_item_event('process', process_id, actor_id, 'Marked Reviewed',
                          from_status=before['status'], to_status=after['status'],
                          summary='Marked reviewed for periodic review.', version=after['version'],
                          context=context, commit=False)
    return ts


def insert_search_feedback(actor_id, query, solved, process_id=None, notes=''):
    from data.repositories.search_repo import insert_search_feedback as _impl
    return _impl(actor_id, query, solved, process_id=process_id, notes=notes)


def insert_retrieval_metric(actor_id, query, seconds, process_id, asset_type='process', notes=''):
    from data.repositories.search_repo import insert_retrieval_metric as _impl
    return _impl(actor_id, query, seconds, process_id, asset_type=asset_type, notes=notes)


def insert_ka_feedback(actor_id, asset_id, query_text, helpful, notes=''):
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO ka_feedback(ts, actor_id, asset_id, query_text, helpful, notes)
        VALUES(?,?,?,?,?,?)
        ''',
        (
            utc_now().isoformat(timespec='seconds'),
            actor_id,
            asset_id,
            query_text,
            int(bool(helpful)),
            notes or None,
        )
    )
    get_connection().commit()


def get_ka_feedback_summary(asset_id):
    c = get_connection().cursor()
    helpful, total = c.execute(
        '''
        SELECT COALESCE(SUM(CASE WHEN helpful=1 THEN 1 ELSE 0 END),0), COUNT(*)
          FROM ka_feedback
         WHERE asset_id=?
        ''',
        (asset_id,)
    ).fetchone()
    return {
        'helpful': int(helpful or 0),
        'not_helpful': int(total or 0) - int(helpful or 0),
        'total': int(total or 0),
    }


def compute_next_review_date(effective_date, freq_months):
    if not effective_date or not freq_months:
        return None
    dt = datetime.strptime(effective_date, '%Y-%m-%d')
    month = dt.month - 1 + int(freq_months)
    year = dt.year + month // 12
    month = month % 12 + 1
    days_in_month = [31, 29 if (year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)) else 28,
                     31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
    day = min(dt.day, days_in_month[month - 1])
    return f'{year:04d}-{month:02d}-{day:02d}'


def update_process_status(process_id, status, actor_id=None, timestamp=None, context='Process Form',
                          *, feedback=None, strict=False):
    """Publish, supersede and enqueue impact reviews in a single transaction.

    Application callers use services.process_service with strict=True. The
    original storage API also supports importing a first approval by its
    assigned validator or an administrator without replaying the UI workflow.
    """
    from data.process_impact import enqueue_impacts
    from governance import (
        can_approve_publish, can_request_changes_entity,
        can_retire_entity, can_submit_for_review,
    )
    if feedback is not None and status != 'Draft':
        raise ValueError('Feedback belongs to a return to Draft')
    ts = timestamp or utc_now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_connection()
    with conn:
        if not conn.in_transaction:
            conn.execute('BEGIN IMMEDIATE')
        before = _get_process_row(process_id)
        if not before or before['status'] == status:
            if strict:
                raise ValueError('No matching process transition')
            return
        role = get_employee_role(actor_id)
        if status == 'Published':
            previous_id = before.get('supersedes_process_id')
            # The legacy storage API cannot approve a revision, a withdrawn
            # record, or a first version on behalf of an unassigned reviewer.
            initial_import = (
                not strict and previous_id is None and before['status'] == 'Draft'
                and (role == 'Admin' or (role == 'Reviewer' and before['validator_actor_id'] == actor_id))
            )
            if not initial_import and not can_approve_publish(before, actor_id, role):
                raise PermissionError('Approval requires a complete, assigned submission')
            if previous_id is not None:
                previous = _get_process_row(previous_id)
                # A v1.0.0 draft may already have marked its parent Superseded.
                # Allow that lineage only if it has no competing published revision.
                if not previous or previous['status'] not in ('Published', 'Superseded') or conn.execute(
                    """SELECT 1 FROM processes WHERE supersedes_process_id=? AND id<>?
                       AND status IN ('Published','Superseded','Retired')""",
                    (previous_id, process_id),
                ).fetchone():
                    raise ValueError('Source procedure is no longer current')
                if previous['status'] == 'Published':
                    conn.execute("UPDATE processes SET status='Superseded' WHERE id=?", (previous_id,))
                    log_audit(actor_id, 'SUPERSEDE', 'process', previous_id, previous,
                              _get_process_row(previous_id), context=context, commit=False)
                    record_item_event(
                        'process', previous_id, actor_id, 'Superseded',
                        from_status='Published', to_status='Superseded',
                        summary='Replaced by an approved procedure revision.',
                        details=f'successor_id={process_id}', version=previous['version'],
                        context=context, timestamp=ts, commit=False,
                    )
                enqueue_impacts(previous_id, process_id, actor_id, ts)
            conn.execute('UPDATE processes SET status=?, approved_at=? WHERE id=?', (status, ts, process_id))
        elif status == 'Retired':
            allowed, reason = can_retire_entity('Process', before, actor_id, role)
            if not allowed:
                raise PermissionError(reason)
            if pending_process_revision(process_id):
                raise ValueError('Complete or discard the pending revision before retirement')
            conn.execute('UPDATE processes SET status=?, retired_at=? WHERE id=?', (status, ts, process_id))
            if before['status'] == 'Published':
                enqueue_impacts(process_id, None, actor_id, ts)
        elif status == 'Under Review':
            if not can_submit_for_review(before, actor_id, role):
                raise PermissionError('Only an authorised editor or administrator can submit a draft')
            conn.execute('UPDATE processes SET status=?, has_pending_feedback=0 WHERE id=?',
                         (status, process_id))
        elif status == 'Draft':
            allowed, reason = can_request_changes_entity('Process', before, actor_id, role)
            if not allowed:
                raise PermissionError(reason)
            if feedback is None and (strict or not _pending_return_comment(conn, 'process', before, actor_id)):
                raise ValueError('Requesting changes requires feedback')
            if feedback is not None:
                add_review_comment('process', process_id, before['status'], status, actor_id,
                                   feedback, context=context, commit=False)
            conn.execute('UPDATE processes SET status=? WHERE id=?', (status, process_id))
        else:
            raise ValueError('Invalid process transition')
        conn.execute('UPDATE processes SET updated_at=?,submitted_at=? WHERE id=?',
                     (ts, ts if status == 'Under Review' else None, process_id))
        after = _get_process_row(process_id)
        action = {'Published': 'PUBLISH', 'Retired': 'RETIRE'}.get(status, 'STATUS_CHANGE')
        summary = f"{before['status']} -> {status}"
        log_audit(actor_id, action, 'process', process_id, before, after,
                  context=context, notes=summary, commit=False)
        event = {'Under Review': 'Submitted for Review', 'Published': 'Approved / Published',
                 'Retired': 'Retired', 'Draft': 'Returned to Draft'}[status]
        if status == 'Draft' and before['status'] == 'Under Review':
            event = 'Changes Requested'
        if status == 'Under Review' and before['last_feedback_at']:
            event = 'Resubmitted'
        record_item_event('process', process_id, actor_id, event,
                          from_status=before['status'], to_status=status, summary=summary,
                          version=after['version'], context=context, timestamp=ts, commit=False)


def pending_process_revision(process_id):
    return bool(get_connection().execute(
        """SELECT 1 FROM processes WHERE supersedes_process_id=?
           AND status IN ('Draft','Under Review') LIMIT 1""", (process_id,),
    ).fetchone())


def _next_version(version_text, bump_type='minor'):
    v = (version_text or 'v1.0').lstrip('v')
    try:
        major, minor = [int(x) for x in v.split('.', 1)]
    except Exception:
        major, minor = 1, 0
    if bump_type == 'major':
        major += 1
        minor = 0
    else:
        minor += 1
    return f'v{major}.{minor}'


def clone_process_with_tasks(process_id, bump_type='minor', actor_id=None, context='Process Form'):
    """Prepare a revision without changing the currently approved procedure."""
    from governance import can_create_new_version, can_view_process
    conn = get_connection()
    with conn:
        if not conn.in_transaction:
            conn.execute('BEGIN IMMEDIATE')
        proc = get_process_by_id(process_id)
        if not proc:
            return None
        role = normalize_role((_get_actor_row(actor_id) or {}).get('role'))
        if not (can_view_process(proc, actor_id, role)[0] and can_create_new_version(proc, actor_id, role)):
            raise PermissionError('Creating a revision requires an authorised editor or administrator')
        if pending_process_revision(process_id):
            raise ValueError('This procedure already has a pending revision')
        version = _next_version(proc['version'], bump_type)
        base_name = f"{proc['name']} ({version})"
        new_name = base_name
        suffix = 2
        while conn.execute('SELECT 1 FROM processes WHERE name=?', (new_name,)).fetchone():
            new_name = f'{base_name}-{suffix}'
            suffix += 1
        copied = {key: proc[key] for key in (
            'owner_actor_id', 'validator_actor_id', 'classification', 'access_group_id',
            'effective_date', 'review_frequency_months', 'next_review_date',
            'institution', 'department',
        )}
        new_id = insert_process(
            new_name, proc.get('description') or '', status='Draft', version=version,
            supersedes_process_id=process_id, actor_id=actor_id, context=context,
            commit=False, **copied,
        )
        for task in get_process_tasks_raw(process_id):
            insert_task(new_id, task['actor_id'], task['category'], task['subtype'], task['label'],
                        classification=task['classification'], access_group_id=task['access_group_id'],
                        actor_id=actor_id, context=context, commit=False)
        log_audit(actor_id, 'CLONE', 'process', process_id, _get_process_row(process_id),
                  _get_process_row(new_id), context=context, commit=False)
        record_item_event(
            'process', new_id, actor_id, 'New Version Created', to_status='Draft',
            summary=f"Draft {version} created from {proc['version']}.",
            details=f'source_id={process_id}', version=version, context=context, commit=False,
        )
        return new_id


def get_process_name(pid):
    c = get_connection().cursor()
    c.execute('SELECT name FROM processes WHERE id=?', (pid,))
    r = c.fetchone()
    return r[0] if r else str(pid)

def insert_task(pid, aid, category, subtype, label, classification='Internal', access_group_id=None, actor_id=None, context='Process Form', *, commit=True):
    c = get_connection().cursor()
    c.execute('''
      INSERT INTO tasks(process_id, actor_id, category, subtype, label, classification, access_group_id)
      VALUES(?,?,?,?,?,?,?)
    ''', (pid, aid, category, subtype, label, classification or 'Internal', access_group_id))
    task_id = c.lastrowid
    compact = _get_task_row(task_id)
    if compact:
        compact.pop('process_id', None)
    log_audit(actor_id, 'CREATE', 'task', task_id, None, compact, context=context, notes=f'process_id={pid}', commit=False)
    if commit:
        get_connection().commit()
    return task_id

def get_tasks_by_process(pid):
    c = get_connection().cursor()
    rows = c.execute('''
      SELECT a.id, a.name, a.position, a.department, a.institution,
             t.category, t.subtype, t.label
             , t.classification, t.access_group_id
        FROM tasks t JOIN actors a ON t.actor_id=a.id
       WHERE t.process_id=?
       ORDER BY t.id
    ''', (pid,)).fetchall()
    return [
        {'actor_id': r[0], 'actor': r[1], 'position': r[2],
         'department': r[3], 'institution': r[4],
         'category': r[5], 'subtype': r[6], 'label': r[7],
         'classification': r[8], 'access_group_id': r[9]}
        for r in rows
    ]


def get_access_groups():
    c = get_connection().cursor()
    return c.execute('SELECT id, name FROM access_groups ORDER BY name').fetchall()


def create_access_group(name, actor_id=None, context='Employees'):
    c = get_connection().cursor()
    clean_name = name.strip()
    before = c.execute('SELECT id, name FROM access_groups WHERE name=?', (clean_name,)).fetchone()
    c.execute('INSERT OR IGNORE INTO access_groups(name) VALUES(?)', (clean_name,))
    get_connection().commit()
    row = c.execute('SELECT id, name FROM access_groups WHERE name=?', (clean_name,)).fetchone()
    if row and not before:
        log_audit(actor_id, 'CREATE', 'access_group', row[0], None, {'id': row[0], 'name': row[1]}, context=context)


def set_actor_access_groups(actor_id, group_ids, changed_by_actor_id=None, context='Employees'):
    conn = get_connection()
    c = conn.cursor()
    before = {r[0] for r in c.execute('SELECT group_id FROM actor_access WHERE actor_id=?', (actor_id,)).fetchall()}
    c.execute('DELETE FROM actor_access WHERE actor_id=?', (actor_id,))
    for gid in group_ids:
        c.execute('INSERT OR IGNORE INTO actor_access(actor_id, group_id) VALUES(?, ?)', (actor_id, gid))
    conn.commit()
    after = {r[0] for r in c.execute('SELECT group_id FROM actor_access WHERE actor_id=?', (actor_id,)).fetchall()}
    if before != after:
        log_audit(changed_by_actor_id, 'ACCESS_CHANGE', 'actor_access', actor_id, {'group_ids': sorted(before)}, {'group_ids': sorted(after)}, context=context)


def get_actor_access_group_ids(actor_id):
    c = get_connection().cursor()
    rows = c.execute('SELECT group_id FROM actor_access WHERE actor_id=?', (actor_id,)).fetchall()
    return {r[0] for r in rows}


def get_access_groups_for_actor(actor_id):
    return get_actor_access_group_ids(actor_id)

def get_all_institutions():
    c = get_connection().cursor()
    rows = c.execute('''
      SELECT DISTINCT institution FROM actors
      WHERE institution<>"" ORDER BY institution
    ''').fetchall()
    return [r[0] for r in rows]


def get_all_departments():
    c = get_connection().cursor()
    rows = c.execute(
        '''
      SELECT DISTINCT department FROM actors
      WHERE department<>"" ORDER BY department
    '''
    ).fetchall()
    return [r[0] for r in rows]


def get_departments_by_institution(institution):
    inst = (institution or '').strip()
    if not inst:
        return get_all_departments()
    c = get_connection().cursor()
    rows = c.execute(
        '''
      SELECT DISTINCT department FROM actors
      WHERE department IS NOT NULL AND department<>'' AND institution=?
      ORDER BY department
    ''',
        (inst,)
    ).fetchall()
    return [r[0] for r in rows]

def get_tasks_by_institution(inst):
    c = get_connection().cursor()
    rows = c.execute('''
      SELECT a.name, t.category, t.subtype, t.label
        FROM tasks t JOIN actors a ON t.actor_id=a.id
       WHERE a.institution=?
       ORDER BY t.id
    ''', (inst,)).fetchall()
    return [
        {'actor': r[0], 'category': r[1], 'subtype': r[2], 'label': r[3]}
        for r in rows
    ]

def get_tasks_by_institution_details(inst):
    c = get_connection().cursor()
    rows = c.execute('''
      SELECT t.process_id, a.name, t.category, t.subtype, t.label
        FROM tasks t JOIN actors a ON t.actor_id=a.id
       WHERE a.institution=?
       ORDER BY t.process_id, t.id
    ''', (inst,)).fetchall()
    d = {}
    for pid, actor, cat, sub, lbl in rows:
        d.setdefault(pid, []).append({
            'actor': actor, 'category': cat, 'subtype': sub, 'label': lbl
        })
    return d

def get_interactions_by_institution(inst):
    byp = get_tasks_by_institution_details(inst)
    cnt = {}
    for tasks in byp.values():
        for a, b in zip(tasks, tasks[1:]):
            key = (a['actor'], b['actor'])
            cnt[key] = cnt.get(key, 0) + 1
    return [{'from': x, 'to': y, 'weight': w} for (x, y), w in cnt.items()]

def get_interactions_by_process(pid):
    ts = get_tasks_by_process(pid)
    actors = [t['actor'] for t in ts]
    cnt = {}
    for a, b in zip(actors, actors[1:]):
        cnt[(a, b)] = cnt.get((a, b), 0) + 1
    return [{'from': x, 'to': y, 'weight': w} for (x, y), w in cnt.items()]

def get_global_interactions():
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT t.process_id, a.name
          FROM tasks t
          JOIN actors a ON t.actor_id = a.id
         ORDER BY t.process_id, t.id
        '''
    ).fetchall()

    cnt = {}
    prev_process_id = None
    prev_actor = None
    for process_id, actor_name in rows:
        if process_id != prev_process_id:
            prev_process_id = process_id
            prev_actor = actor_name
            continue

        cnt[(prev_actor, actor_name)] = cnt.get((prev_actor, actor_name), 0) + 1
        prev_actor = actor_name

    return [{'from': x, 'to': y, 'weight': w} for (x, y), w in cnt.items()]

def get_department_interactions():
    """Return interactions aggregated by department across all processes."""
    cnt = {}
    for row in get_all_processes():
        pid = row[0]
        tasks = get_tasks_by_process(pid)
        for a, b in zip(tasks, tasks[1:]):
            da = a['department'] or ''
            db = b['department'] or ''
            if not da or not db:
                continue
            cnt[(da, db)] = cnt.get((da, db), 0) + 1
    return [{'from': x, 'to': y, 'weight': w} for (x, y), w in cnt.items()]


def get_department_interactions_for(department=None):
    """Return interactions aggregated by department, optionally scoped to one department."""
    interactions = get_department_interactions()
    if not department or department == 'All Departments':
        return interactions
    return [
        item for item in interactions
        if item['from'] == department or item['to'] == department
    ]

def get_tasks_by_employee(eid):
    c = get_connection().cursor()
    return c.execute('''
      SELECT t.process_id, p.name, p.version, p.status, t.category, t.subtype, t.label
        FROM tasks t JOIN processes p ON t.process_id=p.id
       WHERE t.actor_id=?
       ORDER BY t.process_id, t.id
    ''', (eid,)).fetchall()


def rewrite_process_tasks(process_id, task_rows, actor_id=None, context='Process Form'):
    conn = get_connection()
    c = conn.cursor()
    before_tasks = get_process_tasks_raw(process_id)
    c.execute('DELETE FROM tasks WHERE process_id=?', (process_id,))
    for row in task_rows:
        c.execute('INSERT INTO tasks(process_id, actor_id, category, subtype, label, classification, access_group_id) VALUES(?,?,?,?,?,?,?)',
            (process_id, row['actor_id'], row['category'], row['subtype'], row['label'], row.get('classification') or 'Internal', row.get('access_group_id')))
    conn.commit()
    after_tasks = get_process_tasks_raw(process_id)
    log_audit(actor_id, 'TASKS_REWRITE', 'task', process_id,
              {'task_ids': [t['id'] for t in before_tasks], 'count': len(before_tasks)},
              {'task_ids': [t['id'] for t in after_tasks], 'count': len(after_tasks)},
              context=context)


def delete_process_cascade(process_id, actor_id=None, context='Process Form'):
    """Delete only unreferenced drafts, including tasks and FTS in the same transaction."""
    from data.process_impact import process_is_referenced
    from governance import can_delete_process, can_view_process
    conn = get_connection()
    with conn:
        if not conn.in_transaction:
            conn.execute('BEGIN IMMEDIATE')
        before_proc = _get_process_row(process_id)
        if not before_proc:
            return False
        role = normalize_role((_get_actor_row(actor_id) or {}).get('role'))
        if not (can_delete_process(before_proc, actor_id, role)
                and can_view_process(before_proc, actor_id, role)[0]):
            raise PermissionError('Only the owning editor or administrator can delete a draft')
        if process_is_referenced(process_id):
            raise sqlite3.IntegrityError('Process is still referenced')
        count = conn.execute('DELETE FROM tasks WHERE process_id=?', (process_id,)).rowcount
        conn.execute('DELETE FROM processes WHERE id=?', (process_id,))
        _sync_process_fts(process_id)
        log_audit(actor_id, 'DELETE', 'process', process_id, before_proc, None,
                  context=context, notes=f'tasks_deleted={count}', commit=False)
        record_item_event('process', process_id, actor_id, 'Deleted', from_status='Draft',
                          summary='Deleted process.', details=f'tasks_deleted={count}',
                          version=before_proc['version'], context=context, commit=False)
        return True


def get_strategy(strategy_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM km_strategies WHERE id=?', (int(strategy_id),)).fetchone()
    return _row_to_dict(c, row)


def get_active_strategy():
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT * FROM km_strategies
         WHERE status='Active'
         ORDER BY datetime(updated_at) DESC, id DESC
         LIMIT 1
        '''
    ).fetchone()
    return _row_to_dict(c, row)


def list_strategies(limit=100):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT * FROM km_strategies
         ORDER BY datetime(updated_at) DESC, id DESC
         LIMIT ?
        ''',
        (int(limit),),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def create_strategy(data, actor_id=None, context='KM Strategy'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_strategies(
            title, summary, context_problem_statement, scope_description, status, version,
            owner_actor_id, reviewer_actor_id, effective_date, review_frequency, next_review_date,
            created_at, updated_at, approved_at, archived_at, notes
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            (data.get('title') or 'Untitled Strategy').strip(),
            data.get('summary'),
            data.get('context_problem_statement'),
            data.get('scope_description'),
            data.get('status', 'Draft'),
            data.get('version', 'v1.0'),
            data.get('owner_actor_id'),
            data.get('reviewer_actor_id'),
            data.get('effective_date'),
            data.get('review_frequency'),
            data.get('next_review_date'),
            now,
            now,
            data.get('approved_at'),
            data.get('archived_at'),
            data.get('notes'),
        ),
    )
    sid = c.lastrowid
    get_connection().commit()
    after = get_strategy(sid)
    log_audit(actor_id, 'CREATE', 'km_strategy', sid, None, after, context=context)
    record_item_event('km_strategy', sid, actor_id, 'Created', to_status=after.get('status'), summary='Created KM strategy draft.', version=after.get('version'), context=context)
    return sid


def update_strategy(strategy_id, data, actor_id=None, context='KM Strategy'):
    before = get_strategy(strategy_id)
    if not before:
        return False
    now = utc_now().isoformat(timespec='seconds')
    merged = dict(before)
    merged.update(data or {})
    c = get_connection().cursor()
    c.execute(
        '''
        UPDATE km_strategies
           SET title=?, summary=?, context_problem_statement=?, scope_description=?,
               owner_actor_id=?, reviewer_actor_id=?, effective_date=?, review_frequency=?,
               next_review_date=?, notes=?, updated_at=?
         WHERE id=?
        ''',
        (
            (merged.get('title') or '').strip() or before.get('title'),
            merged.get('summary'),
            merged.get('context_problem_statement'),
            merged.get('scope_description'),
            merged.get('owner_actor_id'),
            merged.get('reviewer_actor_id'),
            merged.get('effective_date'),
            merged.get('review_frequency'),
            merged.get('next_review_date'),
            merged.get('notes'),
            now,
            int(strategy_id),
        ),
    )
    get_connection().commit()
    after = get_strategy(strategy_id)
    log_audit(actor_id, 'UPDATE', 'km_strategy', int(strategy_id), before, after, context=context)
    record_item_event('km_strategy', int(strategy_id), actor_id, 'Edited', from_status=before.get('status'), to_status=after.get('status'), summary='Updated strategy details.', version=after.get('version'), context=context)
    return True


def add_strategy_review_log(strategy_id, actor_id, action, comments='', resulting_status=None, context='KM Strategy'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_strategy_review_log(strategy_id, review_date, actor_id, action, comments, resulting_status, created_at)
        VALUES(?,?,?,?,?,?,?)
        ''',
        (int(strategy_id), now, actor_id, action, comments or '', resulting_status, now),
    )
    get_connection().commit()
    log_audit(actor_id, 'STRATEGY_REVIEW', 'km_strategy', int(strategy_id), None, {'action': action, 'comments': comments, 'resulting_status': resulting_status}, context=context)
    record_item_event('km_strategy', int(strategy_id), actor_id, action, to_status=resulting_status, summary=comments or action, context=context)


def transition_strategy_status(strategy_id, new_status, actor_id=None, comments='', context='KM Strategy'):
    before = get_strategy(strategy_id)
    if not before:
        return False
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    if new_status == 'Active':
        c.execute(
            '''
            UPDATE km_strategies
               SET status='Superseded', updated_at=?
             WHERE status='Active' AND id<>?
            ''',
            (now, int(strategy_id)),
        )
    approved_at = before.get('approved_at')
    archived_at = before.get('archived_at')
    if new_status == 'Active':
        approved_at = now
    if new_status == 'Archived':
        archived_at = now
    c.execute(
        '''
        UPDATE km_strategies
           SET status=?, approved_at=?, archived_at=?, updated_at=?
         WHERE id=?
        ''',
        (new_status, approved_at, archived_at, now, int(strategy_id)),
    )
    get_connection().commit()
    after = get_strategy(strategy_id)
    log_audit(actor_id, 'STATUS', 'km_strategy', int(strategy_id), before, after, context=context, notes=f'{before.get("status")} -> {new_status}')
    add_strategy_review_log(strategy_id, actor_id, f'Status: {new_status}', comments=comments, resulting_status=new_status, context=context)
    return True


def _insert_strategy_child(table_name, strategy_id, field_payload, actor_id=None, context='KM Strategy'):
    now = utc_now().isoformat(timespec='seconds')
    payload = dict(field_payload or {})
    payload['strategy_id'] = int(strategy_id)
    payload['created_at'] = now
    payload['updated_at'] = now
    cols = ', '.join(payload.keys())
    placeholders = ', '.join(['?'] * len(payload))
    c = get_connection().cursor()
    c.execute(f'INSERT INTO {table_name}({cols}) VALUES({placeholders})', tuple(payload.values()))
    row_id = c.lastrowid
    get_connection().commit()
    log_audit(actor_id, 'CREATE', table_name, row_id, None, payload, context=context)
    return row_id


def _delete_strategy_child(table_name, row_id, actor_id=None, context='KM Strategy'):
    c = get_connection().cursor()
    row = c.execute(f'SELECT * FROM {table_name} WHERE id=?', (int(row_id),)).fetchone()
    before = _row_to_dict(c, row)
    if not before:
        return False
    c.execute(f'DELETE FROM {table_name} WHERE id=?', (int(row_id),))
    get_connection().commit()
    log_audit(actor_id, 'DELETE', table_name, int(row_id), before, None, context=context)
    return True


_STRATEGY_CHILD_PROTECTED_COLUMNS = {'id', 'strategy_id', 'created_at'}


def _update_strategy_child(table_name, row_id, field_payload, actor_id=None, context='KM Strategy'):
    c = get_connection().cursor()
    row = c.execute(f'SELECT * FROM {table_name} WHERE id=?', (int(row_id),)).fetchone()
    before = _row_to_dict(c, row)
    if not before:
        return False
    payload = {k: v for k, v in (field_payload or {}).items() if k not in _STRATEGY_CHILD_PROTECTED_COLUMNS}
    if not payload:
        return False
    payload['updated_at'] = utc_now().isoformat(timespec='seconds')
    assignments = ', '.join(f'{col}=?' for col in payload.keys())
    c.execute(
        f'UPDATE {table_name} SET {assignments} WHERE id=?',
        tuple(list(payload.values()) + [int(row_id)]),
    )
    get_connection().commit()
    after_row = c.execute(f'SELECT * FROM {table_name} WHERE id=?', (int(row_id),)).fetchone()
    after = _row_to_dict(c, after_row)
    log_audit(actor_id, 'UPDATE', table_name, int(row_id), before, after, context=context)
    return True


def add_strategy_objective(strategy_id, objective_data, actor_id=None, context='KM Strategy'):
    return _insert_strategy_child('km_strategy_objectives', strategy_id, objective_data, actor_id=actor_id, context=context)


def add_strategy_domain(strategy_id, domain_data, actor_id=None, context='KM Strategy'):
    return _insert_strategy_child('km_strategy_domains', strategy_id, domain_data, actor_id=actor_id, context=context)


def add_strategy_roadmap_item(strategy_id, roadmap_data, actor_id=None, context='KM Strategy'):
    return _insert_strategy_child('km_strategy_roadmap_items', strategy_id, roadmap_data, actor_id=actor_id, context=context)


def add_strategy_kpi_target(strategy_id, target_data, actor_id=None, context='KM Strategy'):
    return _insert_strategy_child('km_strategy_kpi_targets', strategy_id, target_data, actor_id=actor_id, context=context)


def update_strategy_objective(row_id, data, actor_id=None, context='KM Strategy'):
    return _update_strategy_child('km_strategy_objectives', row_id, data, actor_id=actor_id, context=context)


def update_strategy_domain(row_id, data, actor_id=None, context='KM Strategy'):
    return _update_strategy_child('km_strategy_domains', row_id, data, actor_id=actor_id, context=context)


def update_strategy_roadmap_item(row_id, data, actor_id=None, context='KM Strategy'):
    return _update_strategy_child('km_strategy_roadmap_items', row_id, data, actor_id=actor_id, context=context)


def update_strategy_kpi_target(row_id, data, actor_id=None, context='KM Strategy'):
    return _update_strategy_child('km_strategy_kpi_targets', row_id, data, actor_id=actor_id, context=context)


def delete_strategy_objective(row_id, actor_id=None, context='KM Strategy'):
    return _delete_strategy_child('km_strategy_objectives', row_id, actor_id=actor_id, context=context)


def delete_strategy_domain(row_id, actor_id=None, context='KM Strategy'):
    return _delete_strategy_child('km_strategy_domains', row_id, actor_id=actor_id, context=context)


def delete_strategy_roadmap_item(row_id, actor_id=None, context='KM Strategy'):
    return _delete_strategy_child('km_strategy_roadmap_items', row_id, actor_id=actor_id, context=context)


def delete_strategy_kpi_target(row_id, actor_id=None, context='KM Strategy'):
    return _delete_strategy_child('km_strategy_kpi_targets', row_id, actor_id=actor_id, context=context)


def list_strategy_objectives(strategy_id):
    c = get_connection().cursor()
    rows = c.execute('SELECT * FROM km_strategy_objectives WHERE strategy_id=? ORDER BY id DESC', (int(strategy_id),)).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def list_strategy_domains(strategy_id):
    c = get_connection().cursor()
    rows = c.execute('SELECT * FROM km_strategy_domains WHERE strategy_id=? ORDER BY priority, id DESC', (int(strategy_id),)).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def list_strategy_roadmap_items(strategy_id):
    c = get_connection().cursor()
    rows = c.execute('SELECT * FROM km_strategy_roadmap_items WHERE strategy_id=? ORDER BY phase, planned_start, id', (int(strategy_id),)).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def list_strategy_kpi_targets(strategy_id):
    c = get_connection().cursor()
    rows = c.execute('SELECT * FROM km_strategy_kpi_targets WHERE strategy_id=? ORDER BY id DESC', (int(strategy_id),)).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def list_strategy_review_log(strategy_id):
    c = get_connection().cursor()
    rows = c.execute('SELECT * FROM km_strategy_review_log WHERE strategy_id=? ORDER BY datetime(created_at) DESC, id DESC', (int(strategy_id),)).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def build_strategy_progress_snapshot(strategy_id):
    c = get_connection().cursor()
    sid = int(strategy_id)
    counts = {}
    counts['objectives_total'] = c.execute('SELECT COUNT(*) FROM km_strategy_objectives WHERE strategy_id=?', (sid,)).fetchone()[0]
    counts['objectives_completed'] = c.execute("SELECT COUNT(*) FROM km_strategy_objectives WHERE strategy_id=? AND status='Completed'", (sid,)).fetchone()[0]
    counts['objectives_in_progress'] = c.execute("SELECT COUNT(*) FROM km_strategy_objectives WHERE strategy_id=? AND status='In Progress'", (sid,)).fetchone()[0]
    counts['objectives_overdue'] = c.execute("SELECT COUNT(*) FROM km_strategy_objectives WHERE strategy_id=? AND COALESCE(due_date,'')<>'' AND date(due_date)<date('now') AND status<>'Completed'", (sid,)).fetchone()[0]
    counts['kpi_targets_defined'] = c.execute('SELECT COUNT(*) FROM km_strategy_kpi_targets WHERE strategy_id=?', (sid,)).fetchone()[0]
    roadmap_rows = c.execute('SELECT phase, status, COUNT(*) FROM km_strategy_roadmap_items WHERE strategy_id=? GROUP BY phase, status', (sid,)).fetchall()
    counts['roadmap_by_phase_status'] = [{'phase': r[0] or 'Unspecified', 'status': r[1] or 'Planned', 'count': r[2]} for r in roadmap_rows]
    strategy = get_strategy(sid) or {}
    counts['next_review_date'] = strategy.get('next_review_date')
    return counts


def _split_roles_csv(role_csv):
    if not role_csv:
        return []
    return [normalize_role(r.strip()) for r in str(role_csv).split(',') if r.strip()]


def create_onboarding_item(data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_onboarding_items(title, description, linked_target, target_roles, is_active, display_order, created_by_actor_id, created_at, updated_at)
        VALUES(?,?,?,?,?,?,?,?,?)
        ''',
        (
            (data.get('title') or 'Untitled').strip(),
            data.get('description'),
            data.get('linked_target'),
            data.get('target_roles'),
            int(data.get('is_active', 1)),
            int(data.get('display_order', 100)),
            data.get('created_by_actor_id') or actor_id,
            now,
            now,
        ),
    )
    row_id = c.lastrowid
    get_connection().commit()
    row = c.execute('SELECT * FROM km_onboarding_items WHERE id=?', (row_id,)).fetchone()
    log_audit(actor_id, 'CREATE', 'km_onboarding_item', row_id, None, _row_to_dict(c, row), context=context)
    return row_id


def list_onboarding_items_for_actor(actor_id=None, role='Viewer'):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT i.*,
               CASE WHEN p.id IS NULL THEN 0 ELSE 1 END AS is_completed
          FROM km_onboarding_items i
          LEFT JOIN km_actor_onboarding_progress p
            ON p.onboarding_item_id = i.id
           AND p.actor_id = ?
         WHERE i.is_active = 1
         ORDER BY i.display_order ASC, i.id ASC
        ''',
        (actor_id or -1,),
    ).fetchall()
    role_norm = normalize_role(role)
    out = []
    for row in rows:
        item = _row_to_dict(c, row)
        target_roles = _split_roles_csv(item.get('target_roles'))
        if target_roles and role_norm not in target_roles:
            continue
        out.append(item)
    return out


def mark_onboarding_complete(actor_id, onboarding_item_id, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_actor_onboarding_progress(actor_id, onboarding_item_id, completed_at)
        VALUES(?,?,?)
        ON CONFLICT(actor_id, onboarding_item_id) DO UPDATE SET completed_at=excluded.completed_at
        ''',
        (int(actor_id), int(onboarding_item_id), now),
    )
    get_connection().commit()
    log_audit(actor_id, 'COMPLETE', 'km_onboarding_item', int(onboarding_item_id), None, {'actor_id': actor_id, 'completed_at': now}, context=context)
    return True


def create_contribution_routine(data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_contribution_routines(
            title, description, scope_type, scope_value, start_date, due_date, status,
            owner_actor_id, linked_strategy_domain_id, linked_process_id, created_at, updated_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            (data.get('title') or 'Routine').strip(),
            data.get('description'),
            data.get('scope_type') or 'All',
            data.get('scope_value'),
            data.get('start_date'),
            data.get('due_date'),
            data.get('status') or 'Active',
            data.get('owner_actor_id') or actor_id,
            data.get('linked_strategy_domain_id'),
            data.get('linked_process_id'),
            now,
            now,
        ),
    )
    row_id = c.lastrowid
    get_connection().commit()
    row = c.execute('SELECT * FROM km_contribution_routines WHERE id=?', (row_id,)).fetchone()
    log_audit(actor_id, 'CREATE', 'km_contribution_routine', row_id, None, _row_to_dict(c, row), context=context)
    return row_id


def add_routine_participant(routine_id, actor_id, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_routine_participants(routine_id, actor_id, joined_at)
        VALUES(?,?,?)
        ON CONFLICT(routine_id, actor_id) DO NOTHING
        ''',
        (int(routine_id), int(actor_id), now),
    )
    get_connection().commit()
    return True


def list_active_routines_for_actor(actor_id=None, role='Viewer'):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT r.*,
               (SELECT COUNT(*) FROM km_routine_participants p WHERE p.routine_id=r.id) AS participants_count
          FROM km_contribution_routines r
         WHERE r.status IN ('Active', 'Planned')
         ORDER BY COALESCE(r.due_date, '9999-12-31') ASC, r.id DESC
        '''
    ).fetchall()
    role_norm = normalize_role(role)
    out = []
    for row in rows:
        item = _row_to_dict(c, row)
        scope = (item.get('scope_type') or 'All').lower()
        if scope == 'role' and (item.get('scope_value') or '').strip():
            if normalize_role(item.get('scope_value')) != role_norm:
                continue
        out.append(item)
    return out


def create_community_group(data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_community_groups(title, domain_theme, purpose, facilitator_actor_id, is_active, linked_process_id, linked_strategy_domain_id, created_at, updated_at)
        VALUES(?,?,?,?,?,?,?,?,?)
        ''',
        (
            (data.get('title') or 'Community').strip(),
            data.get('domain_theme'),
            data.get('purpose'),
            data.get('facilitator_actor_id') or actor_id,
            int(data.get('is_active', 1)),
            data.get('linked_process_id'),
            data.get('linked_strategy_domain_id'),
            now,
            now,
        ),
    )
    cid = c.lastrowid
    get_connection().commit()
    log_audit(actor_id, 'CREATE', 'km_community_group', cid, None, {'title': data.get('title')}, context=context)
    return cid


def add_community_member(community_id, actor_id, role_label='Member', context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_community_members(community_id, actor_id, role_label, joined_at)
        VALUES(?,?,?,?)
        ON CONFLICT(community_id, actor_id) DO UPDATE SET role_label=excluded.role_label
        ''',
        (int(community_id), int(actor_id), role_label, now),
    )
    get_connection().commit()
    return True


def list_communities(active_only=False):
    c = get_connection().cursor()
    where = 'WHERE g.is_active=1' if active_only else ''
    rows = c.execute(
        f'''
        SELECT g.*,
               a.name AS facilitator_name,
               (SELECT COUNT(*) FROM km_community_members m WHERE m.community_id=g.id) AS member_count
          FROM km_community_groups g
          LEFT JOIN actors a ON a.id=g.facilitator_actor_id
          {where}
         ORDER BY g.is_active DESC, g.id DESC
        '''
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def add_community_highlight(community_id, data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_community_highlights(community_id, title, summary, highlight_date, created_by_actor_id, created_at)
        VALUES(?,?,?,?,?,?)
        ''',
        (
            int(community_id),
            (data.get('title') or 'Highlight').strip(),
            data.get('summary'),
            data.get('highlight_date') or now[:10],
            data.get('created_by_actor_id') or actor_id,
            now,
        ),
    )
    row_id = c.lastrowid
    get_connection().commit()
    log_audit(actor_id, 'CREATE', 'km_community_highlight', row_id, None, {'community_id': community_id, 'title': data.get('title')}, context=context)
    return row_id


def list_community_highlights(community_id, limit=20):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT * FROM km_community_highlights
         WHERE community_id=?
         ORDER BY COALESCE(highlight_date,'' ) DESC, id DESC
         LIMIT ?
        ''',
        (int(community_id), int(limit)),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def create_feedback_entry(data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_feedback_entries(
            title, description, category, linked_item_type, linked_item_id,
            submitted_by_actor_id, assigned_to_actor_id, status, created_at, updated_at, resolution_notes
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            (data.get('title') or 'Feedback').strip(),
            data.get('description'),
            data.get('category') or 'other',
            data.get('linked_item_type'),
            data.get('linked_item_id'),
            data.get('submitted_by_actor_id') or actor_id,
            data.get('assigned_to_actor_id'),
            data.get('status') or 'Open',
            now,
            now,
            data.get('resolution_notes'),
        ),
    )
    row_id = c.lastrowid
    get_connection().commit()
    log_audit(actor_id, 'CREATE', 'km_feedback_entry', row_id, None, {'title': data.get('title'), 'category': data.get('category')}, context=context)
    return row_id


def list_feedback_entries(category='', status='', actor_id=None, role='Viewer', limit=200):
    c = get_connection().cursor()
    params = []
    where = []
    if category:
        where.append('f.category=?')
        params.append(category)
    if status:
        where.append('f.status=?')
        params.append(status)
    role_norm = normalize_role(role)
    if role_norm not in (ROLES['ADMIN'], ROLES['REVIEWER']):
        where.append('(f.submitted_by_actor_id=? OR f.assigned_to_actor_id=? OR f.assigned_to_actor_id IS NULL)')
        params.extend([actor_id or -1, actor_id or -1])
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT f.*, sa.name AS submitted_by_name, aa.name AS assigned_to_name
          FROM km_feedback_entries f
          LEFT JOIN actors sa ON sa.id=f.submitted_by_actor_id
          LEFT JOIN actors aa ON aa.id=f.assigned_to_actor_id
          {sql_where}
         ORDER BY datetime(f.updated_at) DESC, f.id DESC
         LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def set_feedback_status(feedback_id, status, assigned_to_actor_id=None, resolution_notes='', actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before = c.execute('SELECT * FROM km_feedback_entries WHERE id=?', (int(feedback_id),)).fetchone()
    if not before:
        return False
    before = _row_to_dict(c, before)
    now = utc_now().isoformat(timespec='seconds')
    c.execute(
        '''
        UPDATE km_feedback_entries
           SET status=?, assigned_to_actor_id=COALESCE(?, assigned_to_actor_id), resolution_notes=?, updated_at=?
         WHERE id=?
        ''',
        (status, assigned_to_actor_id, resolution_notes, now, int(feedback_id)),
    )
    get_connection().commit()
    after = c.execute('SELECT * FROM km_feedback_entries WHERE id=?', (int(feedback_id),)).fetchone()
    log_audit(actor_id, 'STATUS', 'km_feedback_entry', int(feedback_id), before, _row_to_dict(c, after), context=context, notes=f"{before.get('status')} -> {status}")
    return True


def create_feedback_item(data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO feedback_items(
            submitter_actor_id, subject, description, type, status, owner_actor_id,
            resolution_text, created_at, resolved_at
        ) VALUES(?,?,?,?,?,?,?,?,?)
        ''',
        (
            data.get('submitter_actor_id') or actor_id,
            (data.get('subject') or '').strip(),
            data.get('description') or '',
            data.get('type') or 'Suggestion',
            data.get('status') or 'Open',
            data.get('owner_actor_id'),
            data.get('resolution_text'),
            data.get('created_at') or now,
            data.get('resolved_at'),
        ),
    )
    row_id = c.lastrowid
    get_connection().commit()
    log_audit(actor_id, 'CREATE', 'feedback_item', row_id, None, {'subject': data.get('subject'), 'type': data.get('type')}, context=context)
    return row_id


def list_feedback_items(status='All', type_filter='All', limit=500):
    c = get_connection().cursor()
    where = []
    params = []
    if status and status != 'All':
        where.append('f.status=?')
        params.append(status)
    if type_filter and type_filter != 'All':
        where.append('f.type=?')
        params.append(type_filter)
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT f.*, sa.name AS submitter_name, oa.name AS owner_name
          FROM feedback_items f
          LEFT JOIN actors sa ON sa.id=f.submitter_actor_id
          LEFT JOIN actors oa ON oa.id=f.owner_actor_id
          {sql_where}
         ORDER BY datetime(f.created_at) DESC, f.id DESC
         LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def get_feedback_item(feedback_item_id):
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT f.*, sa.name AS submitter_name, oa.name AS owner_name
          FROM feedback_items f
          LEFT JOIN actors sa ON sa.id=f.submitter_actor_id
          LEFT JOIN actors oa ON oa.id=f.owner_actor_id
         WHERE f.id=?
        ''',
        (int(feedback_item_id),),
    ).fetchone()
    return _row_to_dict(c, row) if row else None


def update_feedback_item(feedback_item_id, data, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before = c.execute('SELECT * FROM feedback_items WHERE id=?', (int(feedback_item_id),)).fetchone()
    if not before:
        return False
    before = _row_to_dict(c, before)
    fields = []
    params = []
    for key in ('subject', 'description', 'type', 'status', 'owner_actor_id', 'resolution_text', 'resolved_at'):
        if key in data:
            fields.append(f'{key}=?')
            params.append(data[key])
    if not fields:
        return False
    params.append(int(feedback_item_id))
    c.execute(f"UPDATE feedback_items SET {', '.join(fields)} WHERE id=?", tuple(params))
    get_connection().commit()
    after = c.execute('SELECT * FROM feedback_items WHERE id=?', (int(feedback_item_id),)).fetchone()
    log_audit(actor_id, 'UPDATE', 'feedback_item', int(feedback_item_id), before, _row_to_dict(c, after), context=context)
    return True


def set_feedback_item_status(feedback_item_id, status, resolution_text='', actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before = c.execute('SELECT * FROM feedback_items WHERE id=?', (int(feedback_item_id),)).fetchone()
    if not before:
        return False
    before = _row_to_dict(c, before)
    now = utc_now().isoformat(timespec='seconds')
    resolved_at = now if status in ('Resolved', 'Rejected') else None
    c.execute(
        '''
        UPDATE feedback_items
           SET status=?, resolution_text=COALESCE(?, resolution_text), resolved_at=?
         WHERE id=?
        ''',
        (status, resolution_text or None, resolved_at, int(feedback_item_id)),
    )
    get_connection().commit()
    after = c.execute('SELECT * FROM feedback_items WHERE id=?', (int(feedback_item_id),)).fetchone()
    log_audit(actor_id, 'STATUS', 'feedback_item', int(feedback_item_id), before, _row_to_dict(c, after), context=context, notes=f"{before.get('status')} -> {status}")
    return True


def create_feedback_promotion(data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    feedback_id = int(data.get('feedback_entry_id'))
    c = get_connection().cursor()
    feedback = c.execute('SELECT * FROM km_feedback_entries WHERE id=?', (feedback_id,)).fetchone()
    if not feedback:
        raise ValueError('Feedback entry not found.')
    c.execute(
        '''
        INSERT INTO km_feedback_promotions(
            feedback_entry_id, promotion_type, status, created_by_actor_id, reviewed_by_actor_id,
            assigned_to_actor_id, rationale, created_at, updated_at, decided_at, closed_at,
            linked_entity_type, linked_entity_id, notes
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            feedback_id,
            (data.get('promotion_type') or '').strip(),
            data.get('status') or 'Proposed',
            data.get('created_by_actor_id') or actor_id,
            data.get('reviewed_by_actor_id'),
            data.get('assigned_to_actor_id'),
            data.get('rationale') or '',
            now,
            now,
            data.get('decided_at'),
            data.get('closed_at'),
            data.get('linked_entity_type'),
            data.get('linked_entity_id'),
            data.get('notes') or '',
        ),
    )
    pid = c.lastrowid
    get_connection().commit()
    created = get_feedback_promotion(pid)
    log_audit(actor_id, 'CREATE', 'km_feedback_promotion', pid, None, created, context=context)
    record_item_event('km_feedback_entry', feedback_id, actor_id, 'Promotion Proposed', summary=f"Proposed promotion to {created.get('promotion_type')}.", details=created.get('rationale') or '', context=context)
    return pid


def get_feedback_promotion(promotion_id):
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT p.*, f.title AS feedback_title
          FROM km_feedback_promotions p
          LEFT JOIN km_feedback_entries f ON f.id=p.feedback_entry_id
         WHERE p.id=?
        ''',
        (int(promotion_id),),
    ).fetchone()
    return _row_to_dict(c, row)


def list_feedback_promotions(feedback_entry_id=None, promotion_type='', status='', include_feedback=False, limit=500):
    c = get_connection().cursor()
    where = []
    params = []
    if feedback_entry_id:
        where.append('p.feedback_entry_id=?')
        params.append(int(feedback_entry_id))
    if promotion_type:
        where.append('p.promotion_type=?')
        params.append(promotion_type)
    if status:
        where.append('p.status=?')
        params.append(status)
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    select_feedback = ", f.title AS feedback_title, f.category AS feedback_category, f.created_at AS feedback_created_at" if include_feedback else ''
    rows = c.execute(
        f'''
        SELECT p.*{select_feedback}
          FROM km_feedback_promotions p
          LEFT JOIN km_feedback_entries f ON f.id=p.feedback_entry_id
          {sql_where}
         ORDER BY datetime(p.updated_at) DESC, p.id DESC
         LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def set_feedback_promotion_status(
    promotion_id,
    status,
    actor_id=None,
    reviewed_by_actor_id=None,
    assigned_to_actor_id=None,
    notes='',
    linked_entity_type=None,
    linked_entity_id=None,
    context='Sharing & Culture',
):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_feedback_promotions WHERE id=?', (int(promotion_id),)).fetchone()
    if not before_row:
        return False
    before = _row_to_dict(c, before_row)
    now = utc_now().isoformat(timespec='seconds')
    decided_at = before.get('decided_at')
    closed_at = before.get('closed_at')
    if status in ('Approved', 'Rejected', 'Executed') and not decided_at:
        decided_at = now
    if status in ('Closed',):
        closed_at = now
    c.execute(
        '''
        UPDATE km_feedback_promotions
           SET status=?,
               reviewed_by_actor_id=COALESCE(?, reviewed_by_actor_id),
               assigned_to_actor_id=COALESCE(?, assigned_to_actor_id),
               notes=CASE WHEN COALESCE(?, '')='' THEN notes ELSE ? END,
               linked_entity_type=COALESCE(?, linked_entity_type),
               linked_entity_id=COALESCE(?, linked_entity_id),
               decided_at=?,
               closed_at=?,
               updated_at=?
         WHERE id=?
        ''',
        (
            status,
            reviewed_by_actor_id,
            assigned_to_actor_id,
            notes,
            notes,
            linked_entity_type,
            linked_entity_id,
            decided_at,
            closed_at,
            now,
            int(promotion_id),
        ),
    )
    get_connection().commit()
    after = get_feedback_promotion(promotion_id)
    log_audit(actor_id, 'STATUS', 'km_feedback_promotion', int(promotion_id), before, after, context=context, notes=f"{before.get('status')} -> {status}")
    record_item_event(
        'km_feedback_entry',
        int(before.get('feedback_entry_id')),
        actor_id,
        'Promotion Decision',
        from_status=before.get('status'),
        to_status=status,
        summary=f"{before.get('promotion_type')} marked {status}.",
        details=notes or '',
        context=context,
    )
    return True


def get_audit_input(audit_input_id):
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT ai.*, p.status AS promotion_status, p.rationale AS promotion_rationale,
               f.category AS feedback_category, f.title AS feedback_title
          FROM km_audit_inputs ai
          JOIN km_feedback_promotions p ON p.id=ai.promotion_id
          JOIN km_feedback_entries f ON f.id=ai.feedback_entry_id
         WHERE ai.id=?
        ''',
        (int(audit_input_id),),
    ).fetchone()
    return _row_to_dict(c, row)


def list_audit_inputs(disposition='', status='', limit=300):
    c = get_connection().cursor()
    where = []
    params = []
    if disposition:
        where.append('ai.disposition=?')
        params.append(disposition)
    if status:
        where.append('ai.status=?')
        params.append(status)
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT ai.*, p.status AS promotion_status, f.category AS feedback_category, f.title AS feedback_title
          FROM km_audit_inputs ai
          JOIN km_feedback_promotions p ON p.id=ai.promotion_id
          JOIN km_feedback_entries f ON f.id=ai.feedback_entry_id
          {sql_where}
         ORDER BY datetime(ai.updated_at) DESC, ai.id DESC
         LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def set_audit_input_disposition(
    audit_input_id,
    disposition,
    actor_id=None,
    rationale='',
    owner_actor_id=None,
    merged_into_audit_input_id=None,
    context='Knowledge Audit',
):
    if disposition not in AUDIT_INPUT_DISPOSITIONS:
        raise ValueError(f'Unsupported audit input disposition: {disposition}')
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM km_audit_inputs WHERE id=?', (int(audit_input_id),)).fetchone()
    if not row:
        return False
    before = _row_to_dict(c, row)
    now = utc_now().isoformat(timespec='seconds')
    reviewed_at = before.get('reviewed_at') or now
    status = before.get('status') or 'Open Signal'
    closed_at = before.get('closed_at')
    if disposition == 'Closed':
        status = 'Closed'
        closed_at = now
    elif disposition == 'Accepted into Audit Backlog':
        status = 'Accepted'
    elif disposition == 'Merged with Existing Issue':
        status = 'Merged'
    elif disposition == 'Rejected / Not Applicable':
        status = 'Rejected'
    else:
        status = 'Open Signal'
        closed_at = None
    c.execute(
        '''
        UPDATE km_audit_inputs
           SET disposition=?,
               disposition_rationale=CASE WHEN COALESCE(?, '')='' THEN disposition_rationale ELSE ? END,
               owner_actor_id=COALESCE(?, owner_actor_id),
               merged_into_audit_input_id=COALESCE(?, merged_into_audit_input_id),
               status=?,
               reviewed_at=?,
               closed_at=?,
               updated_at=?
         WHERE id=?
        ''',
        (disposition, rationale, rationale, owner_actor_id, merged_into_audit_input_id, status, reviewed_at, closed_at, now, int(audit_input_id)),
    )
    get_connection().commit()
    after = get_audit_input(audit_input_id)
    log_audit(actor_id, 'STATUS', 'km_audit_input', int(audit_input_id), before, after, context=context, notes=rationale or f"{before.get('disposition')} -> {disposition}")
    return True


def _create_audit_input_from_promotion(promotion_id, payload, actor_id=None, context='Sharing & Culture'):
    promotion = get_feedback_promotion(promotion_id)
    if not promotion:
        raise ValueError('Promotion not found.')
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_audit_inputs(
            promotion_id, feedback_entry_id, title, signal_summary, status, disposition,
            disposition_rationale, owner_actor_id, merged_into_audit_input_id, reviewed_at, closed_at,
            created_at, updated_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            int(promotion_id),
            int(promotion.get('feedback_entry_id')),
            (payload.get('title') or promotion.get('feedback_title') or 'Audit Input Signal').strip(),
            payload.get('signal_summary') or promotion.get('rationale') or '',
            payload.get('status') or 'Open Signal',
            payload.get('disposition') or 'Pending Review',
            payload.get('disposition_rationale') or '',
            payload.get('owner_actor_id'),
            payload.get('merged_into_audit_input_id'),
            payload.get('reviewed_at'),
            payload.get('closed_at'),
            now,
            now,
        ),
    )
    audit_input_id = c.lastrowid
    get_connection().commit()
    set_feedback_promotion_status(
        promotion_id,
        status='Executed',
        actor_id=actor_id,
        reviewed_by_actor_id=payload.get('reviewed_by_actor_id') or actor_id,
        linked_entity_type='km_audit_input',
        linked_entity_id=audit_input_id,
        notes=payload.get('notes') or 'Promotion executed as audit input signal.',
        context=context,
    )
    log_audit(actor_id, 'CREATE', 'km_audit_input', audit_input_id, None, {'promotion_id': promotion_id}, context=context)
    return audit_input_id


def _create_strategy_candidate_from_promotion(promotion_id, payload, actor_id=None, context='Sharing & Culture'):
    promotion = get_feedback_promotion(promotion_id)
    if not promotion:
        raise ValueError('Promotion not found.')
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_strategy_candidates(
            promotion_id, feedback_entry_id, strategy_id, objective_id, domain_id, title, summary,
            disposition, disposition_rationale, reviewed_at, incorporated_at, created_at, updated_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            int(promotion_id),
            int(promotion.get('feedback_entry_id')),
            payload.get('strategy_id'),
            payload.get('objective_id'),
            payload.get('domain_id'),
            (payload.get('title') or promotion.get('feedback_title') or 'Strategy Candidate').strip(),
            payload.get('summary') or promotion.get('rationale') or '',
            payload.get('disposition') if payload.get('disposition') in STRATEGY_CANDIDATE_DISPOSITIONS else 'Pending Strategy Review',
            payload.get('disposition_rationale') or '',
            payload.get('reviewed_at'),
            payload.get('incorporated_at'),
            now,
            now,
        ),
    )
    sid = c.lastrowid
    get_connection().commit()
    set_feedback_promotion_status(
        promotion_id,
        status='Executed',
        actor_id=actor_id,
        reviewed_by_actor_id=payload.get('reviewed_by_actor_id') or actor_id,
        linked_entity_type='km_strategy_candidate',
        linked_entity_id=sid,
        notes=payload.get('notes') or 'Promotion executed as strategy candidate.',
        context=context,
    )
    log_audit(actor_id, 'CREATE', 'km_strategy_candidate', sid, None, {'promotion_id': promotion_id, 'strategy_id': payload.get('strategy_id')}, context='KM Strategy')
    return sid


def _create_improvement_action_from_promotion(promotion_id, payload, actor_id=None, context='Sharing & Culture'):
    promotion = get_feedback_promotion(promotion_id)
    if not promotion:
        raise ValueError('Promotion not found.')
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_improvement_actions(
            promotion_id, feedback_entry_id, title, description, owner_actor_id, due_date, status,
            linked_process_id, linked_asset_id, linked_strategy_id, closure_notes, created_at, updated_at, closed_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            int(promotion_id),
            int(promotion.get('feedback_entry_id')),
            (payload.get('title') or promotion.get('feedback_title') or 'Improvement Action').strip(),
            payload.get('description') or promotion.get('rationale') or '',
            payload.get('owner_actor_id'),
            payload.get('due_date'),
            payload.get('status') or 'Open',
            payload.get('linked_process_id'),
            payload.get('linked_asset_id'),
            payload.get('linked_strategy_id'),
            payload.get('closure_notes') or '',
            now,
            now,
            payload.get('closed_at'),
        ),
    )
    action_id = c.lastrowid
    get_connection().commit()
    set_feedback_promotion_status(
        promotion_id,
        status='Executed',
        actor_id=actor_id,
        reviewed_by_actor_id=payload.get('reviewed_by_actor_id') or actor_id,
        linked_entity_type='km_improvement_action',
        linked_entity_id=action_id,
        notes=payload.get('notes') or 'Promotion executed as improvement action.',
        context=context,
    )
    log_audit(actor_id, 'CREATE', 'km_improvement_action', action_id, None, {'promotion_id': promotion_id, 'owner_actor_id': payload.get('owner_actor_id')}, context=context)
    return action_id


def review_feedback_promotion(promotion_id, decision, actor_id=None, review_notes='', execution_payload=None, context='Sharing & Culture'):
    promotion = get_feedback_promotion(promotion_id)
    if not promotion:
        return False
    decision = (decision or '').strip().lower()
    execution_payload = execution_payload or {}
    if decision == 'approve':
        ptype = promotion.get('promotion_type')
        if ptype == 'AuditInput':
            linked_id = _create_audit_input_from_promotion(
                promotion_id,
                dict(
                    execution_payload,
                    reviewed_by_actor_id=actor_id,
                    notes=review_notes,
                    disposition=execution_payload.get('disposition') or 'Pending Review',
                    disposition_rationale=execution_payload.get('disposition_rationale') or review_notes,
                ),
                actor_id=actor_id,
                context=context,
            )
            return {'promotion_id': int(promotion_id), 'linked_entity_type': 'km_audit_input', 'linked_entity_id': linked_id}
        if ptype == 'StrategyCandidate':
            linked_id = _create_strategy_candidate_from_promotion(promotion_id, dict(execution_payload, reviewed_by_actor_id=actor_id, notes=review_notes), actor_id=actor_id, context=context)
            return {'promotion_id': int(promotion_id), 'linked_entity_type': 'km_strategy_candidate', 'linked_entity_id': linked_id}
        if ptype == 'ImprovementAction':
            linked_id = _create_improvement_action_from_promotion(promotion_id, dict(execution_payload, reviewed_by_actor_id=actor_id, notes=review_notes), actor_id=actor_id, context=context)
            return {'promotion_id': int(promotion_id), 'linked_entity_type': 'km_improvement_action', 'linked_entity_id': linked_id}
        raise ValueError('Unsupported promotion type.')
    if decision == 'reject':
        set_feedback_promotion_status(
            promotion_id,
            status='Rejected',
            actor_id=actor_id,
            reviewed_by_actor_id=actor_id,
            notes=review_notes or 'Rejected by reviewer.',
            context=context,
        )
        return {'promotion_id': int(promotion_id), 'linked_entity_type': None, 'linked_entity_id': None}
    raise ValueError("Decision must be 'approve' or 'reject'.")


def list_strategy_candidates(strategy_id=None, disposition='', limit=300):
    c = get_connection().cursor()
    where = []
    params = []
    if strategy_id:
        where.append('sc.strategy_id=?')
        params.append(int(strategy_id))
    if disposition:
        where.append('sc.disposition=?')
        params.append(disposition)
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT sc.*, p.status AS promotion_status, f.category AS feedback_category, f.title AS feedback_title
          FROM km_strategy_candidates sc
          JOIN km_feedback_promotions p ON p.id=sc.promotion_id
          JOIN km_feedback_entries f ON f.id=sc.feedback_entry_id
          {sql_where}
         ORDER BY datetime(sc.updated_at) DESC, sc.id DESC
         LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def set_strategy_candidate_disposition(candidate_id, disposition, actor_id=None, notes='', strategy_id=None, objective_id=None, domain_id=None, context='KM Strategy'):
    if disposition not in STRATEGY_CANDIDATE_DISPOSITIONS:
        raise ValueError(f'Unsupported strategy candidate disposition: {disposition}')
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM km_strategy_candidates WHERE id=?', (int(candidate_id),)).fetchone()
    if not row:
        return False
    before = _row_to_dict(c, row)
    now = utc_now().isoformat(timespec='seconds')
    incorporated_at = before.get('incorporated_at')
    if disposition == 'Incorporated':
        incorporated_at = now
    reviewed_at = now
    c.execute(
        '''
        UPDATE km_strategy_candidates
           SET disposition=?,
               disposition_rationale=CASE WHEN COALESCE(?, '')='' THEN disposition_rationale ELSE ? END,
               strategy_id=COALESCE(?, strategy_id),
               objective_id=COALESCE(?, objective_id),
               domain_id=COALESCE(?, domain_id),
               reviewed_at=?,
               incorporated_at=?,
               updated_at=?
         WHERE id=?
        ''',
        (disposition, notes, notes, strategy_id, objective_id, domain_id, reviewed_at, incorporated_at, now, int(candidate_id)),
    )
    get_connection().commit()
    after = c.execute('SELECT * FROM km_strategy_candidates WHERE id=?', (int(candidate_id),)).fetchone()
    after_dict = _row_to_dict(c, after)
    log_audit(actor_id, 'STATUS', 'km_strategy_candidate', int(candidate_id), before, after_dict, context=context, notes=notes or f"{before.get('disposition')} -> {disposition}")
    return True


def list_improvement_actions(status='', owner_actor_id=None, include_feedback=False, limit=500):
    c = get_connection().cursor()
    where = []
    params = []
    if status:
        where.append('a.status=?')
        params.append(status)
    if owner_actor_id:
        where.append('a.owner_actor_id=?')
        params.append(int(owner_actor_id))
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    extra = ', f.title AS feedback_title, f.category AS feedback_category' if include_feedback else ''
    rows = c.execute(
        f'''
        SELECT a.*{extra},
               CASE
                   WHEN a.status IN ('Open','In Progress')
                    AND COALESCE(a.due_date, '') <> ''
                    AND date(a.due_date) < date('now')
                   THEN 1 ELSE 0
               END AS is_overdue
          FROM km_improvement_actions a
          LEFT JOIN km_feedback_entries f ON f.id=a.feedback_entry_id
          {sql_where}
         ORDER BY CASE WHEN a.status IN ('Open','In Progress') THEN 0 ELSE 1 END, COALESCE(a.due_date, '9999-12-31') ASC, a.id DESC
         LIMIT ?
        ''',
        tuple(params + [int(limit)]),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def set_improvement_action_status(
    action_id,
    status,
    actor_id=None,
    closure_notes='',
    owner_actor_id=None,
    due_date=None,
    closure_category=None,
    context='Sharing & Culture',
):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM km_improvement_actions WHERE id=?', (int(action_id),)).fetchone()
    if not row:
        return False
    before = _row_to_dict(c, row)
    now = utc_now().isoformat(timespec='seconds')
    closed_at = before.get('closed_at')
    if status in ('Done', 'Closed'):
        closed_at = now
    if status in ('Done', 'Closed') and closure_category is None:
        normalized = (closure_notes or '').strip().lower()
        if normalized in IMPROVEMENT_CLOSURE_CATEGORIES:
            closure_category = normalized
    c.execute(
        '''
        UPDATE km_improvement_actions
           SET status=?,
               owner_actor_id=COALESCE(?, owner_actor_id),
               due_date=COALESCE(?, due_date),
               closure_notes=CASE WHEN COALESCE(?, '')='' THEN closure_notes ELSE ? END,
               closure_category=COALESCE(?, closure_category),
               closed_at=?,
               updated_at=?
         WHERE id=?
        ''',
        (status, owner_actor_id, due_date, closure_notes, closure_notes, closure_category, closed_at, now, int(action_id)),
    )
    get_connection().commit()
    after = c.execute('SELECT * FROM km_improvement_actions WHERE id=?', (int(action_id),)).fetchone()
    after_dict = _row_to_dict(c, after)
    log_audit(actor_id, 'STATUS', 'km_improvement_action', int(action_id), before, after_dict, context=context, notes=f"{before.get('status')} -> {status}")
    return True


def get_feedback_promotion_metrics_snapshot():
    c = get_connection().cursor()
    total_promotions = c.execute('SELECT COUNT(*) FROM km_feedback_promotions').fetchone()[0]
    total_feedback_with_promotions = c.execute('SELECT COUNT(DISTINCT feedback_entry_id) FROM km_feedback_promotions').fetchone()[0]
    by_type_rows = c.execute('SELECT promotion_type, COUNT(*) FROM km_feedback_promotions GROUP BY promotion_type').fetchall()
    approved = c.execute("SELECT COUNT(*) FROM km_feedback_promotions WHERE status IN ('Approved','Executed','Closed')").fetchone()[0]
    decided = c.execute("SELECT COUNT(*) FROM km_feedback_promotions WHERE decided_at IS NOT NULL").fetchone()[0]
    avg_decision_hours = c.execute(
        """
        SELECT AVG((julianday(decided_at) - julianday(created_at)) * 24.0)
          FROM km_feedback_promotions
         WHERE decided_at IS NOT NULL
        """
    ).fetchone()[0]
    actions_open = c.execute("SELECT COUNT(*) FROM km_improvement_actions WHERE status IN ('Open','In Progress')").fetchone()[0]
    actions_closed = c.execute("SELECT COUNT(*) FROM km_improvement_actions WHERE status IN ('Done','Closed')").fetchone()[0]
    actions_overdue = c.execute(
        """
        SELECT COUNT(*) FROM km_improvement_actions
         WHERE status IN ('Open','In Progress')
           AND COALESCE(due_date, '') <> ''
           AND date(due_date) < date('now')
        """
    ).fetchone()[0]
    strategy_incorporated = c.execute("SELECT COUNT(*) FROM km_strategy_candidates WHERE disposition='Incorporated'").fetchone()[0]
    return {
        'feedback_entries_promoted': total_feedback_with_promotions,
        'promotions_total': total_promotions,
        'promotions_by_type': {row[0]: row[1] for row in by_type_rows},
        'approval_rate': (float(approved) / float(decided or 1)),
        'decision_time_hours_avg': float(avg_decision_hours or 0.0),
        'improvement_actions_open': actions_open,
        'improvement_actions_overdue': actions_overdue,
        'improvement_actions_closed': actions_closed,
        'feedback_to_strategy_incorporated': strategy_incorporated,
    }


def create_recognition_entry(data, actor_id=None, context='Sharing & Culture'):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_recognition_entries(actor_id, title, reason, award_date, created_by_actor_id, created_at)
        VALUES(?,?,?,?,?,?)
        ''',
        (
            int(data.get('actor_id')),
            (data.get('title') or 'Recognition').strip(),
            data.get('reason'),
            data.get('award_date') or now[:10],
            data.get('created_by_actor_id') or actor_id,
            now,
        ),
    )
    row_id = c.lastrowid
    get_connection().commit()
    log_audit(actor_id, 'CREATE', 'km_recognition_entry', row_id, None, {'actor_id': data.get('actor_id'), 'title': data.get('title')}, context=context)
    return row_id


def list_recognition_entries(limit=200):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT r.*, a.name AS actor_name, cb.name AS created_by_name
          FROM km_recognition_entries r
          LEFT JOIN actors a ON a.id=r.actor_id
          LEFT JOIN actors cb ON cb.id=r.created_by_actor_id
         ORDER BY COALESCE(r.award_date, '') DESC, r.id DESC
         LIMIT ?
        ''',
        (int(limit),),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def get_sharing_metrics_snapshot(actor_id=None):
    c = get_connection().cursor()
    onboarding_total = c.execute('SELECT COUNT(*) FROM km_onboarding_items WHERE is_active=1').fetchone()[0]
    onboarding_completed = 0
    if actor_id:
        onboarding_completed = c.execute(
            '''
            SELECT COUNT(*)
              FROM km_actor_onboarding_progress p
              JOIN km_onboarding_items i ON i.id=p.onboarding_item_id
             WHERE p.actor_id=? AND i.is_active=1
            ''',
            (int(actor_id),),
        ).fetchone()[0]
    promotion_metrics = get_feedback_promotion_metrics_snapshot()
    return {
        'onboarding_total': onboarding_total,
        'onboarding_completed': onboarding_completed,
        'active_routines': c.execute("SELECT COUNT(*) FROM km_contribution_routines WHERE status IN ('Active','Planned')").fetchone()[0],
        'routine_participants': c.execute('SELECT COUNT(*) FROM km_routine_participants').fetchone()[0],
        'active_communities': c.execute('SELECT COUNT(*) FROM km_community_groups WHERE is_active=1').fetchone()[0],
        'community_memberships': c.execute('SELECT COUNT(*) FROM km_community_members').fetchone()[0],
        'feedback_open': c.execute("SELECT COUNT(*) FROM km_feedback_entries WHERE status IN ('Open','In Progress')").fetchone()[0],
        'feedback_resolved': c.execute("SELECT COUNT(*) FROM km_feedback_entries WHERE status IN ('Resolved','Closed')").fetchone()[0],
        'recognition_entries': c.execute('SELECT COUNT(*) FROM km_recognition_entries').fetchone()[0],
        'feedback_promotions_total': promotion_metrics['promotions_total'],
        'improvement_actions_open': promotion_metrics['improvement_actions_open'],
        'improvement_actions_overdue': promotion_metrics['improvement_actions_overdue'],
    }


# ---------------------------------------------------------------------------
# Sharing & Culture — edit/delete helpers used by the Sharing page (CHUNK 2)
# ---------------------------------------------------------------------------


def get_onboarding_item(item_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM km_onboarding_items WHERE id=?', (int(item_id),)).fetchone()
    return _row_to_dict(c, row) if row else None


def update_onboarding_item(item_id, data, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_onboarding_items WHERE id=?', (int(item_id),)).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    merged = dict(before)
    merged.update(data or {})
    now = utc_now().isoformat(timespec='seconds')
    c.execute(
        '''
        UPDATE km_onboarding_items
           SET title=?, description=?, linked_target=?, target_roles=?,
               is_active=?, display_order=?, updated_at=?
         WHERE id=?
        ''',
        (
            (merged.get('title') or 'Untitled').strip(),
            merged.get('description'),
            merged.get('linked_target'),
            merged.get('target_roles'),
            int(merged.get('is_active', 1)),
            int(merged.get('display_order', 100)),
            now,
            int(item_id),
        ),
    )
    get_connection().commit()
    after_row = c.execute('SELECT * FROM km_onboarding_items WHERE id=?', (int(item_id),)).fetchone()
    after = _row_to_dict(c, after_row)
    log_audit(actor_id, 'UPDATE', 'km_onboarding_item', int(item_id), before, after, context=context)
    return True


def delete_onboarding_item(item_id, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_onboarding_items WHERE id=?', (int(item_id),)).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    c.execute('DELETE FROM km_actor_onboarding_progress WHERE onboarding_item_id=?', (int(item_id),))
    c.execute('DELETE FROM km_onboarding_items WHERE id=?', (int(item_id),))
    get_connection().commit()
    log_audit(actor_id, 'DELETE', 'km_onboarding_item', int(item_id), before, None, context=context)
    return True


def get_contribution_routine(routine_id):
    c = get_connection().cursor()
    row = c.execute('SELECT * FROM km_contribution_routines WHERE id=?', (int(routine_id),)).fetchone()
    return _row_to_dict(c, row) if row else None


def update_contribution_routine(routine_id, data, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_contribution_routines WHERE id=?', (int(routine_id),)).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    merged = dict(before)
    merged.update(data or {})
    now = utc_now().isoformat(timespec='seconds')
    c.execute(
        '''
        UPDATE km_contribution_routines
           SET title=?, description=?, scope_type=?, scope_value=?,
               start_date=?, due_date=?, status=?, updated_at=?
         WHERE id=?
        ''',
        (
            (merged.get('title') or 'Routine').strip(),
            merged.get('description'),
            merged.get('scope_type') or 'All',
            merged.get('scope_value'),
            merged.get('start_date'),
            merged.get('due_date'),
            merged.get('status') or 'Active',
            now,
            int(routine_id),
        ),
    )
    get_connection().commit()
    after_row = c.execute('SELECT * FROM km_contribution_routines WHERE id=?', (int(routine_id),)).fetchone()
    after = _row_to_dict(c, after_row)
    log_audit(actor_id, 'UPDATE', 'km_contribution_routine', int(routine_id), before, after, context=context)
    return True


def delete_contribution_routine(routine_id, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_contribution_routines WHERE id=?', (int(routine_id),)).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    c.execute('DELETE FROM km_routine_participants WHERE routine_id=?', (int(routine_id),))
    c.execute('DELETE FROM km_contribution_routines WHERE id=?', (int(routine_id),))
    get_connection().commit()
    log_audit(actor_id, 'DELETE', 'km_contribution_routine', int(routine_id), before, None, context=context)
    return True


def set_contribution_routine_status(routine_id, status, actor_id=None, context='Sharing & Culture'):
    return update_contribution_routine(routine_id, {'status': status}, actor_id=actor_id, context=context)


def list_routine_participants(routine_id):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT p.*, a.name AS actor_name
          FROM km_routine_participants p
          LEFT JOIN actors a ON a.id=p.actor_id
         WHERE p.routine_id=?
         ORDER BY a.name COLLATE NOCASE ASC
        ''',
        (int(routine_id),),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def get_community_group(community_id):
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT g.*, a.name AS facilitator_name
          FROM km_community_groups g
          LEFT JOIN actors a ON a.id=g.facilitator_actor_id
         WHERE g.id=?
        ''',
        (int(community_id),),
    ).fetchone()
    return _row_to_dict(c, row) if row else None


def update_community_group(community_id, data, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_community_groups WHERE id=?', (int(community_id),)).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    merged = dict(before)
    merged.update(data or {})
    now = utc_now().isoformat(timespec='seconds')
    c.execute(
        '''
        UPDATE km_community_groups
           SET title=?, domain_theme=?, purpose=?, facilitator_actor_id=?,
               is_active=?, updated_at=?
         WHERE id=?
        ''',
        (
            (merged.get('title') or 'Community').strip(),
            merged.get('domain_theme'),
            merged.get('purpose'),
            merged.get('facilitator_actor_id'),
            int(merged.get('is_active', 1)),
            now,
            int(community_id),
        ),
    )
    get_connection().commit()
    after_row = c.execute('SELECT * FROM km_community_groups WHERE id=?', (int(community_id),)).fetchone()
    after = _row_to_dict(c, after_row)
    log_audit(actor_id, 'UPDATE', 'km_community_group', int(community_id), before, after, context=context)
    return True


def list_community_members(community_id):
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT m.*, a.name AS actor_name
          FROM km_community_members m
          LEFT JOIN actors a ON a.id=m.actor_id
         WHERE m.community_id=?
         ORDER BY a.name COLLATE NOCASE ASC
        ''',
        (int(community_id),),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def remove_community_member(community_id, actor_id, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute(
        'SELECT * FROM km_community_members WHERE community_id=? AND actor_id=?',
        (int(community_id), int(actor_id)),
    ).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    c.execute(
        'DELETE FROM km_community_members WHERE community_id=? AND actor_id=?',
        (int(community_id), int(actor_id)),
    )
    get_connection().commit()
    log_audit(actor_id, 'DELETE', 'km_community_member', int(before.get('id') or 0), before, None, context=context)
    return True


def get_recognition_entry(rec_id):
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT r.*, a.name AS actor_name, cb.name AS created_by_name
          FROM km_recognition_entries r
          LEFT JOIN actors a ON a.id=r.actor_id
          LEFT JOIN actors cb ON cb.id=r.created_by_actor_id
         WHERE r.id=?
        ''',
        (int(rec_id),),
    ).fetchone()
    return _row_to_dict(c, row) if row else None


def update_recognition_entry(rec_id, data, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_recognition_entries WHERE id=?', (int(rec_id),)).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    merged = dict(before)
    merged.update(data or {})
    c.execute(
        '''
        UPDATE km_recognition_entries
           SET actor_id=?, title=?, reason=?, award_date=?
         WHERE id=?
        ''',
        (
            int(merged.get('actor_id')),
            (merged.get('title') or 'Recognition').strip(),
            merged.get('reason'),
            merged.get('award_date'),
            int(rec_id),
        ),
    )
    get_connection().commit()
    after_row = c.execute('SELECT * FROM km_recognition_entries WHERE id=?', (int(rec_id),)).fetchone()
    after = _row_to_dict(c, after_row)
    log_audit(actor_id, 'UPDATE', 'km_recognition_entry', int(rec_id), before, after, context=context)
    return True


def delete_recognition_entry(rec_id, actor_id=None, context='Sharing & Culture'):
    c = get_connection().cursor()
    before_row = c.execute('SELECT * FROM km_recognition_entries WHERE id=?', (int(rec_id),)).fetchone()
    before = _row_to_dict(c, before_row)
    if not before:
        return False
    c.execute('DELETE FROM km_recognition_entries WHERE id=?', (int(rec_id),))
    get_connection().commit()
    log_audit(actor_id, 'DELETE', 'km_recognition_entry', int(rec_id), before, None, context=context)
    return True


def get_actors_for_filter():
    from data.repositories.governance_repo import get_actors_for_filter as _impl
    return _impl()


def _normalize_timeline_event_from_audit(*args, **kwargs):
    from data.evidence_repo import _normalize_timeline_event_from_audit as _impl
    return _impl(*args, **kwargs)


def get_item_timeline(*args, **kwargs):
    from data.evidence_repo import get_item_timeline as _impl
    return _impl(*args, **kwargs)


def query_audit_logs(entity_type=None, actor_id=None, days=None, text_query='', limit=500, offset=0):
    from data.repositories.governance_repo import query_audit_logs as _impl
    return _impl(entity_type=entity_type, actor_id=actor_id, days=days, text_query=text_query, limit=limit, offset=offset)


def _normalize_evidence_kind(*args, **kwargs):
    from data.evidence_repo import _normalize_evidence_kind as _impl
    return _impl(*args, **kwargs)


def _actor_display(*args, **kwargs):
    from data.evidence_repo import _actor_display as _impl
    return _impl(*args, **kwargs)


def _access_group_name(*args, **kwargs):
    from data.evidence_repo import _access_group_name as _impl
    return _impl(*args, **kwargs)


def _effective_actor_for_visibility(*args, **kwargs):
    from data.evidence_repo import _effective_actor_for_visibility as _impl
    return _impl(*args, **kwargs)


def _lineage_for_asset(*args, **kwargs):
    from data.evidence_repo import _lineage_for_asset as _impl
    return _impl(*args, **kwargs)


def build_item_evidence(*args, **kwargs):
    from data.evidence_repo import build_item_evidence as _impl
    return _impl(*args, **kwargs)


def export_item_evidence(*args, **kwargs):
    from data.evidence_repo import export_item_evidence as _impl
    return _impl(*args, **kwargs)


def build_queue_evidence_rows(*args, **kwargs):
    from data.evidence_repo import build_queue_evidence_rows as _impl
    return _impl(*args, **kwargs)


def export_queue_evidence(*args, **kwargs):
    from data.evidence_repo import export_queue_evidence as _impl
    return _impl(*args, **kwargs)


def build_governance_compliance_snapshot(*args, **kwargs):
    from data.evidence_repo import build_governance_compliance_snapshot as _impl
    return _impl(*args, **kwargs)


def export_governance_compliance_snapshot(*args, **kwargs):
    from data.evidence_repo import export_governance_compliance_snapshot as _impl
    return _impl(*args, **kwargs)


def _migrate_governance_decisions_schema():
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS governance_decisions(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            decision_summary TEXT,
            rationale TEXT,
            owner_actor_id INTEGER,
            due_date TEXT,
            status TEXT NOT NULL DEFAULT 'Open',
            created_by_actor_id INTEGER,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT
        );

        CREATE TABLE IF NOT EXISTS governance_meetings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meeting_type TEXT,
            scheduled_date TEXT,
            actual_date TEXT,
            attendees TEXT,
            summary TEXT,
            decisions_taken TEXT,
            created_by_actor_id INTEGER,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_gov_decisions_status
            ON governance_decisions(status);
        CREATE INDEX IF NOT EXISTS idx_gov_meetings_type
            ON governance_meetings(meeting_type);
        '''
    )
    conn.commit()


def insert_governance_decision(data):
    """Insert a new governance decision. data is a dict with keys matching table columns."""
    conn = get_connection()
    c = conn.cursor()
    now = utc_now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute(
        '''INSERT INTO governance_decisions
               (date, decision_summary, rationale, owner_actor_id, due_date,
                status, created_by_actor_id, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (
            data.get('date'),
            data.get('decision_summary'),
            data.get('rationale'),
            data.get('owner_actor_id'),
            data.get('due_date'),
            data.get('status', 'Open'),
            data.get('created_by_actor_id'),
            now,
            now,
        ),
    )
    conn.commit()
    return c.lastrowid


def list_governance_decisions(status_filter=None, limit=100):
    """Return governance decisions, optionally filtered by status."""
    c = get_connection().cursor()
    if status_filter and status_filter != 'All':
        rows = c.execute(
            '''SELECT gd.id, gd.date, gd.decision_summary, gd.rationale,
                      gd.owner_actor_id, a.name, gd.due_date, gd.status,
                      gd.created_by_actor_id, gd.created_at, gd.updated_at
                 FROM governance_decisions gd
                 LEFT JOIN actors a ON a.id = gd.owner_actor_id
                WHERE gd.status = ?
                ORDER BY gd.id DESC LIMIT ?''',
            (status_filter, limit),
        ).fetchall()
    else:
        rows = c.execute(
            '''SELECT gd.id, gd.date, gd.decision_summary, gd.rationale,
                      gd.owner_actor_id, a.name, gd.due_date, gd.status,
                      gd.created_by_actor_id, gd.created_at, gd.updated_at
                 FROM governance_decisions gd
                 LEFT JOIN actors a ON a.id = gd.owner_actor_id
                ORDER BY gd.id DESC LIMIT ?''',
            (limit,),
        ).fetchall()
    keys = ('id', 'date', 'decision_summary', 'rationale', 'owner_actor_id',
            'owner_name', 'due_date', 'status', 'created_by_actor_id',
            'created_at', 'updated_at')
    return [dict(zip(keys, r)) for r in rows]


def update_governance_decision(decision_id, data):
    """Update fields of an existing governance decision."""
    conn = get_connection()
    c = conn.cursor()
    now = utc_now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute(
        '''UPDATE governance_decisions
              SET date=?, decision_summary=?, rationale=?, owner_actor_id=?,
                  due_date=?, status=?, updated_at=?
            WHERE id=?''',
        (
            data.get('date'),
            data.get('decision_summary'),
            data.get('rationale'),
            data.get('owner_actor_id'),
            data.get('due_date'),
            data.get('status', 'Open'),
            now,
            decision_id,
        ),
    )
    conn.commit()


def insert_governance_meeting(data):
    """Insert a new governance meeting record."""
    conn = get_connection()
    c = conn.cursor()
    now = utc_now().strftime('%Y-%m-%d %H:%M:%S')
    attendees = data.get('attendees')
    if isinstance(attendees, (list, tuple)):
        attendees = json.dumps(attendees)
    c.execute(
        '''INSERT INTO governance_meetings
               (meeting_type, scheduled_date, actual_date, attendees,
                summary, decisions_taken, created_by_actor_id, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
        (
            data.get('meeting_type'),
            data.get('scheduled_date'),
            data.get('actual_date'),
            attendees,
            data.get('summary'),
            data.get('decisions_taken'),
            data.get('created_by_actor_id'),
            now,
        ),
    )
    conn.commit()
    return c.lastrowid


def list_governance_meetings(type_filter=None, limit=100):
    """Return governance meetings, optionally filtered by meeting_type."""
    c = get_connection().cursor()
    if type_filter and type_filter != 'All':
        rows = c.execute(
            '''SELECT id, meeting_type, scheduled_date, actual_date, attendees,
                      summary, decisions_taken, created_by_actor_id, created_at
                 FROM governance_meetings
                WHERE meeting_type = ?
                ORDER BY id DESC LIMIT ?''',
            (type_filter, limit),
        ).fetchall()
    else:
        rows = c.execute(
            '''SELECT id, meeting_type, scheduled_date, actual_date, attendees,
                      summary, decisions_taken, created_by_actor_id, created_at
                 FROM governance_meetings
                ORDER BY id DESC LIMIT ?''',
            (limit,),
        ).fetchall()
    keys = ('id', 'meeting_type', 'scheduled_date', 'actual_date', 'attendees',
            'summary', 'decisions_taken', 'created_by_actor_id', 'created_at')
    return [dict(zip(keys, r)) for r in rows]


def update_governance_meeting(meeting_id, data):
    """Update an existing governance meeting record. Only writes fields present in `data`."""
    conn = get_connection()
    c = conn.cursor()
    allowed = ('meeting_type', 'scheduled_date', 'actual_date', 'attendees',
               'summary', 'decisions_taken')
    sets = []
    params = []
    for key in allowed:
        if key in data:
            value = data[key]
            if key == 'attendees' and isinstance(value, (list, tuple)):
                value = json.dumps(value)
            sets.append(f'{key} = ?')
            params.append(value)
    if not sets:
        return
    params.append(meeting_id)
    c.execute(
        f'UPDATE governance_meetings SET {", ".join(sets)} WHERE id = ?',
        params,
    )
    conn.commit()


_RACI_BASELINE_ACTIVITIES = (
    ('Define KM scope and priorities',
     'A', 'C', 'R', 'C', 'C', 'I', 'I', 'C', 'C'),
    ('Approve KM policy and objectives',
     'A', 'C', 'R', 'C', 'C', 'I', 'I', 'C', 'C'),
    ('Run knowledge audit',
     'I', 'C', 'A/R', 'R', 'C', 'C', 'I', 'C', 'C'),
    ('Maintain process-knowledge map and backlog',
     'I', 'C', 'A/R', 'R', 'R', 'C', 'I', 'C', 'C'),
    ('Create knowledge assets (draft)',
     'I', 'I', 'C', 'C', 'A/R', 'C', 'I', 'C', 'C'),
    ('Validate knowledge assets (review/approve)',
     'I', 'I', 'C', 'C', 'A', 'R', 'I', 'C', 'C'),
    ('Publish and maintain repository rules',
     'I', 'C', 'A', 'C', 'C', 'C', 'R', 'C', 'C'),
    ('Manage access control and classification',
     'I', 'C', 'C', 'C', 'C', 'C', 'R', 'A/R', 'C'),
    ('Run sharing routines and communities',
     'I', 'C', 'A', 'C', 'C', 'C', 'I', 'I', 'C'),
    ('Review KPIs and decide improvements',
     'I', 'A', 'R', 'C', 'C', 'C', 'C', 'C', 'C'),
    ('Retire obsolete assets and manage lifecycle',
     'I', 'C', 'R', 'C', 'A', 'C', 'C', 'C', 'C'),
)


_RACI_ROLE_COLUMNS = (
    'sponsor', 'gov_committee', 'km_lead', 'process_owner',
    'knowledge_owner', 'validator', 'repo_admin', 'security', 'quality',
)


def _migrate_km_raci_matrix_schema():
    """Create the RACI matrix table and seed baseline activities on first run."""
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_raci_matrix(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            activity TEXT NOT NULL,
            sponsor TEXT NOT NULL DEFAULT '',
            gov_committee TEXT NOT NULL DEFAULT '',
            km_lead TEXT NOT NULL DEFAULT '',
            process_owner TEXT NOT NULL DEFAULT '',
            knowledge_owner TEXT NOT NULL DEFAULT '',
            validator TEXT NOT NULL DEFAULT '',
            repo_admin TEXT NOT NULL DEFAULT '',
            security TEXT NOT NULL DEFAULT '',
            quality TEXT NOT NULL DEFAULT '',
            is_custom INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT
        );
        '''
    )
    existing = c.execute('SELECT COUNT(*) FROM km_raci_matrix').fetchone()[0]
    if existing == 0:
        now = utc_now().strftime('%Y-%m-%d %H:%M:%S')
        for row in _RACI_BASELINE_ACTIVITIES:
            c.execute(
                '''INSERT INTO km_raci_matrix
                       (activity, sponsor, gov_committee, km_lead, process_owner,
                        knowledge_owner, validator, repo_admin, security, quality,
                        is_custom, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)''',
                (*row, now, now),
            )
    conn.commit()


def list_raci_matrix():
    """Return all RACI matrix entries ordered by id."""
    c = get_connection().cursor()
    rows = c.execute(
        '''SELECT id, activity, sponsor, gov_committee, km_lead, process_owner,
                  knowledge_owner, validator, repo_admin, security, quality,
                  is_custom, created_at, updated_at
             FROM km_raci_matrix
            ORDER BY id ASC'''
    ).fetchall()
    keys = ('id', 'activity', 'sponsor', 'gov_committee', 'km_lead',
            'process_owner', 'knowledge_owner', 'validator', 'repo_admin',
            'security', 'quality', 'is_custom', 'created_at', 'updated_at')
    return [dict(zip(keys, r)) for r in rows]


def update_raci_entry(entry_id, data):
    """Update fields (activity and/or role columns) of an existing RACI entry."""
    conn = get_connection()
    c = conn.cursor()
    now = utc_now().strftime('%Y-%m-%d %H:%M:%S')
    allowed = ('activity',) + _RACI_ROLE_COLUMNS
    assignments = []
    values = []
    for key in allowed:
        if key in data:
            assignments.append(f'{key}=?')
            values.append(data.get(key) or '')
    if not assignments:
        return
    assignments.append('updated_at=?')
    values.append(now)
    values.append(entry_id)
    c.execute(
        f'UPDATE km_raci_matrix SET {", ".join(assignments)} WHERE id=?',
        values,
    )
    conn.commit()


def insert_raci_entry(data):
    """Insert a new custom RACI activity row."""
    conn = get_connection()
    c = conn.cursor()
    now = utc_now().strftime('%Y-%m-%d %H:%M:%S')
    c.execute(
        '''INSERT INTO km_raci_matrix
               (activity, sponsor, gov_committee, km_lead, process_owner,
                knowledge_owner, validator, repo_admin, security, quality,
                is_custom, created_at, updated_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
        (
            data.get('activity', ''),
            data.get('sponsor', ''),
            data.get('gov_committee', ''),
            data.get('km_lead', ''),
            data.get('process_owner', ''),
            data.get('knowledge_owner', ''),
            data.get('validator', ''),
            data.get('repo_admin', ''),
            data.get('security', ''),
            data.get('quality', ''),
            1 if data.get('is_custom', 1) else 0,
            now,
            now,
        ),
    )
    conn.commit()
    return c.lastrowid


def delete_raci_entry(entry_id):
    """Delete a RACI matrix entry by ID."""
    conn = get_connection()
    c = conn.cursor()
    c.execute('DELETE FROM km_raci_matrix WHERE id = ?', (entry_id,))
    conn.commit()


def _migrate_km_audit_toolkit_schema():
    """Create the three Knowledge Audit Toolkit tables non-destructively."""
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_audit_knowledge_map(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            process_id INTEGER,
            knowledge_domain TEXT,
            knowledge_holder_actor_id INTEGER,
            criticality TEXT,
            current_state TEXT,
            gap_description TEXT,
            capture_priority TEXT,
            notes TEXT,
            created_by_actor_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT,
            FOREIGN KEY(process_id) REFERENCES processes(id),
            FOREIGN KEY(knowledge_holder_actor_id) REFERENCES actors(id),
            FOREIGN KEY(created_by_actor_id) REFERENCES actors(id)
        );

        CREATE TABLE IF NOT EXISTS km_audit_risk_register(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            knowledge_domain TEXT,
            risk_description TEXT,
            risk_type TEXT,
            likelihood TEXT,
            impact TEXT,
            mitigation TEXT,
            owner_actor_id INTEGER,
            status TEXT NOT NULL DEFAULT 'Open',
            linked_process_id INTEGER,
            created_by_actor_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT,
            FOREIGN KEY(owner_actor_id) REFERENCES actors(id),
            FOREIGN KEY(linked_process_id) REFERENCES processes(id),
            FOREIGN KEY(created_by_actor_id) REFERENCES actors(id)
        );

        CREATE TABLE IF NOT EXISTS km_audit_questionnaire_responses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            respondent_actor_id INTEGER,
            question_key TEXT,
            question_text TEXT,
            response TEXT,
            score INTEGER,
            notes TEXT,
            audit_date TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS km_audit_assessments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assessor_actor_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            average_score REAL NOT NULL,
            responses_json TEXT NOT NULL,
            FOREIGN KEY(assessor_actor_id) REFERENCES actors(id)
        );

        CREATE TABLE IF NOT EXISTS km_audit_risk_status_changes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            risk_id INTEGER NOT NULL,
            from_status TEXT,
            to_status TEXT,
            rationale TEXT,
            changed_by_actor_id INTEGER,
            changed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(risk_id) REFERENCES km_audit_risk_register(id)
        );

        CREATE INDEX IF NOT EXISTS idx_km_audit_km_criticality
            ON km_audit_knowledge_map(criticality);
        CREATE INDEX IF NOT EXISTS idx_km_audit_risk_status
            ON km_audit_risk_register(status);
        CREATE INDEX IF NOT EXISTS idx_km_audit_q_date
            ON km_audit_questionnaire_responses(audit_date);
        CREATE INDEX IF NOT EXISTS idx_km_audit_assessments_created
            ON km_audit_assessments(created_at);
        '''
    )
    conn.commit()


# ---------------------------------------------------------------------------
# Knowledge Audit Toolkit – Knowledge Map CRUD
# ---------------------------------------------------------------------------

def insert_km_knowledge_map_entry(
    process_id, knowledge_domain, knowledge_holder_actor_id,
    criticality, current_state, gap_description, capture_priority,
    notes, created_by_actor_id,
):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_audit_knowledge_map(
            process_id, knowledge_domain, knowledge_holder_actor_id, criticality,
            current_state, gap_description, capture_priority, notes,
            created_by_actor_id, created_at, updated_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            process_id or None,
            knowledge_domain or '',
            knowledge_holder_actor_id or None,
            criticality or '',
            current_state or '',
            gap_description or '',
            capture_priority or '',
            notes or '',
            created_by_actor_id or None,
            now,
            now,
        ),
    )
    entry_id = c.lastrowid
    get_connection().commit()
    return entry_id


def list_km_knowledge_map_entries(criticality='', process_id=None):
    c = get_connection().cursor()
    where = []
    params = []
    if criticality:
        where.append('m.criticality=?')
        params.append(criticality)
    if process_id is not None:
        where.append('m.process_id=?')
        params.append(int(process_id))
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT m.*, p.name AS process_name, a.name AS holder_name
          FROM km_audit_knowledge_map m
          LEFT JOIN processes p ON p.id = m.process_id
          LEFT JOIN actors a ON a.id = m.knowledge_holder_actor_id
          {sql_where}
         ORDER BY m.id DESC
        ''',
        tuple(params),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def update_km_knowledge_map_entry(entry_id, actor_id, **fields):
    now = utc_now().isoformat(timespec='seconds')
    allowed = {
        'process_id', 'knowledge_domain', 'knowledge_holder_actor_id',
        'criticality', 'current_state', 'gap_description', 'capture_priority', 'notes',
    }
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return False
    updates['updated_at'] = now
    set_clause = ', '.join(f'{k}=?' for k in updates)
    values = list(updates.values()) + [int(entry_id)]
    c = get_connection().cursor()
    c.execute(f'UPDATE km_audit_knowledge_map SET {set_clause} WHERE id=?', values)
    get_connection().commit()
    return True


def delete_km_knowledge_map_entry(entry_id):
    c = get_connection().cursor()
    c.execute('DELETE FROM km_audit_knowledge_map WHERE id=?', (int(entry_id),))
    get_connection().commit()
    return True


# ---------------------------------------------------------------------------
# Knowledge Audit Toolkit – Risk Register CRUD
# ---------------------------------------------------------------------------

def insert_km_risk_register_entry(
    knowledge_domain, risk_description, risk_type, likelihood,
    impact, mitigation, owner_actor_id, status, linked_process_id,
    created_by_actor_id,
):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_audit_risk_register(
            knowledge_domain, risk_description, risk_type, likelihood, impact,
            mitigation, owner_actor_id, status, linked_process_id,
            created_by_actor_id, created_at, updated_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            knowledge_domain or '',
            risk_description or '',
            risk_type or '',
            likelihood or '',
            impact or '',
            mitigation or '',
            owner_actor_id or None,
            status or 'Open',
            linked_process_id or None,
            created_by_actor_id or None,
            now,
            now,
        ),
    )
    entry_id = c.lastrowid
    get_connection().commit()
    return entry_id


def list_km_risk_register_entries(status=''):
    c = get_connection().cursor()
    where = []
    params = []
    if status:
        where.append('r.status=?')
        params.append(status)
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT r.*, a.name AS owner_name, p.name AS linked_process_name
          FROM km_audit_risk_register r
          LEFT JOIN actors a ON a.id = r.owner_actor_id
          LEFT JOIN processes p ON p.id = r.linked_process_id
          {sql_where}
         ORDER BY r.id DESC
        ''',
        tuple(params),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def update_km_risk_register_entry(entry_id, actor_id, **fields):
    now = utc_now().isoformat(timespec='seconds')
    allowed = {
        'knowledge_domain', 'risk_description', 'risk_type', 'likelihood',
        'impact', 'mitigation', 'owner_actor_id', 'status', 'linked_process_id',
    }
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return False
    updates['updated_at'] = now
    set_clause = ', '.join(f'{k}=?' for k in updates)
    values = list(updates.values()) + [int(entry_id)]
    c = get_connection().cursor()
    c.execute(f'UPDATE km_audit_risk_register SET {set_clause} WHERE id=?', values)
    get_connection().commit()
    return True


def delete_km_risk_register_entry(entry_id):
    c = get_connection().cursor()
    c.execute('DELETE FROM km_audit_risk_status_changes WHERE risk_id=?', (int(entry_id),))
    c.execute('DELETE FROM km_audit_risk_register WHERE id=?', (int(entry_id),))
    get_connection().commit()
    return True


def insert_km_risk_status_change(risk_id, from_status, to_status, rationale, changed_by_actor_id):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        CREATE TABLE IF NOT EXISTS km_audit_risk_status_changes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            risk_id INTEGER NOT NULL,
            from_status TEXT,
            to_status TEXT,
            rationale TEXT,
            changed_by_actor_id INTEGER,
            changed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(risk_id) REFERENCES km_audit_risk_register(id)
        )
        '''
    )
    c.execute(
        '''
        INSERT INTO km_audit_risk_status_changes(
            risk_id, from_status, to_status, rationale, changed_by_actor_id, changed_at
        ) VALUES(?,?,?,?,?,?)
        ''',
        (
            int(risk_id),
            from_status or '',
            to_status or '',
            rationale or '',
            changed_by_actor_id or None,
            now,
        ),
    )
    get_connection().commit()
    return c.lastrowid


def list_km_risk_status_history(risk_id):
    c = get_connection().cursor()
    c.execute(
        '''
        CREATE TABLE IF NOT EXISTS km_audit_risk_status_changes(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            risk_id INTEGER NOT NULL,
            from_status TEXT,
            to_status TEXT,
            rationale TEXT,
            changed_by_actor_id INTEGER,
            changed_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(risk_id) REFERENCES km_audit_risk_register(id)
        )
        '''
    )
    rows = c.execute(
        '''
        SELECT h.*, a.name AS changed_by_name
          FROM km_audit_risk_status_changes h
          LEFT JOIN actors a ON a.id = h.changed_by_actor_id
         WHERE h.risk_id = ?
         ORDER BY h.changed_at DESC, h.id DESC
        ''',
        (int(risk_id),),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


# ---------------------------------------------------------------------------
# Knowledge Audit Toolkit – Questionnaire Responses CRUD
# ---------------------------------------------------------------------------

def insert_km_questionnaire_response(
    respondent_actor_id, question_key, question_text, response, score, notes, audit_date,
):
    now = utc_now().isoformat(timespec='seconds')
    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_audit_questionnaire_responses(
            respondent_actor_id, question_key, question_text, response,
            score, notes, audit_date, created_at
        ) VALUES(?,?,?,?,?,?,?,?)
        ''',
        (
            respondent_actor_id or None,
            question_key or '',
            question_text or '',
            response or '',
            score,
            notes or '',
            audit_date or '',
            now,
        ),
    )
    entry_id = c.lastrowid
    get_connection().commit()
    return entry_id


def list_km_questionnaire_responses(respondent_actor_id=None, audit_date=''):
    c = get_connection().cursor()
    where = []
    params = []
    if respondent_actor_id is not None:
        where.append('r.respondent_actor_id=?')
        params.append(int(respondent_actor_id))
    if audit_date:
        where.append('r.audit_date=?')
        params.append(audit_date)
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT r.*, a.name AS respondent_name
          FROM km_audit_questionnaire_responses r
          LEFT JOIN actors a ON a.id = r.respondent_actor_id
          {sql_where}
         ORDER BY r.audit_date DESC, r.id DESC
        ''',
        tuple(params),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


# ---------------------------------------------------------------------------
# Knowledge Audit Toolkit – Maturity Assessments (snapshots)
# ---------------------------------------------------------------------------

def insert_km_audit_assessment(assessor_actor_id, responses, created_at=None):
    """Insert a new audit assessment snapshot.

    ``responses`` is a dict ``{question_key: {'score': int, 'notes': str}}``
    that will be JSON-encoded into ``responses_json``. The average score is
    computed across responses with a numeric ``score``.
    """
    if not assessor_actor_id:
        raise ValueError('assessor_actor_id is required')
    if not isinstance(responses, dict) or not responses:
        raise ValueError('responses must be a non-empty dict')

    scores = []
    for entry in responses.values():
        if isinstance(entry, dict) and entry.get('score') is not None:
            try:
                scores.append(float(entry['score']))
            except (TypeError, ValueError):
                continue
    avg = (sum(scores) / len(scores)) if scores else 0.0
    ts = created_at or utc_now().isoformat(timespec='seconds')

    c = get_connection().cursor()
    c.execute(
        '''
        INSERT INTO km_audit_assessments(
            assessor_actor_id, created_at, average_score, responses_json
        ) VALUES(?,?,?,?)
        ''',
        (
            int(assessor_actor_id),
            ts,
            float(avg),
            json.dumps(responses, ensure_ascii=False),
        ),
    )
    entry_id = c.lastrowid
    get_connection().commit()
    return entry_id


def list_km_audit_assessments():
    """Return all assessments newest-first with assessor name resolved."""
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT a.id, a.assessor_actor_id, a.created_at, a.average_score, a.responses_json,
               act.name AS assessor_name
          FROM km_audit_assessments a
          LEFT JOIN actors act ON act.id = a.assessor_actor_id
         ORDER BY a.created_at DESC, a.id DESC
        '''
    ).fetchall()
    out = []
    for row in rows:
        try:
            responses = json.loads(row[4]) if row[4] else {}
        except (TypeError, ValueError):
            responses = {}
        out.append({
            'id': row[0],
            'assessor_actor_id': row[1],
            'created_at': row[2],
            'average_score': row[3],
            'responses': responses,
            'assessor_name': row[5],
        })
    return out


def get_km_audit_assessment(assessment_id):
    for entry in list_km_audit_assessments():
        try:
            if int(entry.get('id') or 0) == int(assessment_id):
                return entry
        except (TypeError, ValueError):
            continue
    return None


def delete_km_audit_assessment(assessment_id):
    c = get_connection().cursor()
    c.execute('DELETE FROM km_audit_assessments WHERE id=?', (int(assessment_id),))
    get_connection().commit()
    return True


# ---------------------------------------------------------------------------
# KPI Annex F – Schema Migration
# ---------------------------------------------------------------------------

_EVIDENCE_PACK_ITEMS = [
    'Approved KM scope and objectives',
    'Governance roles/RACI + meeting minutes',
    'KM strategy with measurable objectives and KPIs',
    'Knowledge inventory / asset register (knowledge map)',
    'At least one documented process (BPMN / SOP)',
    'Knowledge capture in progress (templates, wizards used)',
    'At least one published knowledge asset (KA/ADR/SOP/FAQ/AAR/Checklist)',
    'Review and validation workflow evidence',
    'Search and retrieval evidence (query logs, feedback)',
    'KPI actuals recorded against targets',
    'Monthly review completed and on record',
]


def _migrate_kpi_annex_f_schema():
    """Create KPI actuals, monthly reviews, and evidence pack tables for Annex F."""
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_kpi_actuals(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            period TEXT NOT NULL,
            metric_name TEXT NOT NULL,
            actual_value REAL,
            target_value REAL,
            unit TEXT,
            notes TEXT,
            recorded_by_actor_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS km_monthly_reviews(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            period TEXT NOT NULL,
            scope_covered TEXT,
            top_kpi_results TEXT,
            issues_observed TEXT,
            decisions_taken TEXT,
            improvement_actions TEXT,
            assets_to_create_update_retire TEXT,
            risks_and_escalations TEXT,
            reviewed_by_actor_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS km_evidence_pack_checks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            check_item TEXT NOT NULL UNIQUE,
            is_satisfied INTEGER NOT NULL DEFAULT 0,
            evidence_reference TEXT,
            notes TEXT,
            last_checked_by_actor_id INTEGER,
            last_checked_at TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_km_kpi_actuals_period
            ON km_kpi_actuals(period);
        CREATE INDEX IF NOT EXISTS idx_km_monthly_reviews_period
            ON km_monthly_reviews(period);
        '''
    )
    conn.commit()

    # Seed evidence pack items on first run
    for item in _EVIDENCE_PACK_ITEMS:
        c.execute(
            'INSERT OR IGNORE INTO km_evidence_pack_checks(check_item) VALUES(?)',
            (item,),
        )
    conn.commit()


# ---------------------------------------------------------------------------
# KPI Annex F – KPI Actuals CRUD
# ---------------------------------------------------------------------------

def insert_kpi_actual(data):
    """Insert a new KPI actual reading. data is a dict with keys matching table columns."""
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        '''
        INSERT INTO km_kpi_actuals(
            period, metric_name, actual_value, target_value,
            unit, notes, recorded_by_actor_id, created_at
        ) VALUES(?,?,?,?,?,?,?,?)
        ''',
        (
            data.get('period') or '',
            data.get('metric_name') or '',
            data.get('actual_value'),
            data.get('target_value'),
            data.get('unit') or '',
            data.get('notes') or '',
            data.get('recorded_by_actor_id') or None,
            now,
        ),
    )
    entry_id = c.lastrowid
    conn.commit()
    return entry_id


def list_kpi_actuals(period_filter=None, metric_filter=None, limit=200):
    """Return KPI actuals, optionally filtered by period and/or metric name."""
    c = get_connection().cursor()
    where = []
    params = []
    if period_filter:
        where.append('k.period=?')
        params.append(period_filter)
    if metric_filter:
        where.append('k.metric_name=?')
        params.append(metric_filter)
    sql_where = f"WHERE {' AND '.join(where)}" if where else ''
    rows = c.execute(
        f'''
        SELECT k.*, a.name AS recorder_name
          FROM km_kpi_actuals k
          LEFT JOIN actors a ON a.id = k.recorded_by_actor_id
          {sql_where}
         ORDER BY k.period DESC, k.id DESC
         LIMIT ?
        ''',
        tuple(params) + (limit,),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


# ---------------------------------------------------------------------------
# KPI Annex F – Monthly Reviews CRUD
# ---------------------------------------------------------------------------

def insert_monthly_review(data):
    """Insert a new monthly review record. data is a dict with keys matching table columns."""
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        '''
        INSERT INTO km_monthly_reviews(
            period, scope_covered, top_kpi_results, issues_observed,
            decisions_taken, improvement_actions, assets_to_create_update_retire,
            risks_and_escalations, reviewed_by_actor_id, created_at
        ) VALUES(?,?,?,?,?,?,?,?,?,?)
        ''',
        (
            data.get('period') or '',
            data.get('scope_covered') or '',
            data.get('top_kpi_results') or '',
            data.get('issues_observed') or '',
            data.get('decisions_taken') or '',
            data.get('improvement_actions') or '',
            data.get('assets_to_create_update_retire') or '',
            data.get('risks_and_escalations') or '',
            data.get('reviewed_by_actor_id') or None,
            now,
        ),
    )
    entry_id = c.lastrowid
    conn.commit()
    return entry_id


def list_monthly_reviews(limit=50):
    """Return monthly review records, most recent first."""
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT r.*, a.name AS reviewer_name
          FROM km_monthly_reviews r
          LEFT JOIN actors a ON a.id = r.reviewed_by_actor_id
         ORDER BY r.period DESC, r.id DESC
         LIMIT ?
        ''',
        (limit,),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


# ---------------------------------------------------------------------------
# KPI Annex F – Evidence Pack Checks CRUD
# ---------------------------------------------------------------------------

def list_evidence_pack_checks():
    """Return all 11 evidence pack check items in canonical order."""
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT e.*, a.name AS checker_name
          FROM km_evidence_pack_checks e
          LEFT JOIN actors a ON a.id = e.last_checked_by_actor_id
         ORDER BY e.id ASC
        '''
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def upsert_evidence_pack_check(check_item, is_satisfied, reference, notes, actor_id):
    """Update an evidence pack check item by its check_item text."""
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        '''
        UPDATE km_evidence_pack_checks
           SET is_satisfied=?, evidence_reference=?, notes=?,
               last_checked_by_actor_id=?, last_checked_at=?
         WHERE check_item=?
        ''',
        (
            1 if is_satisfied else 0,
            reference or '',
            notes or '',
            actor_id or None,
            now,
            check_item,
        ),
    )
    conn.commit()
    return c.rowcount > 0


# ---------------------------------------------------------------------------
# Annex E – Sensitive Data Checks, Access Log, Legal Handling
# ---------------------------------------------------------------------------

def _migrate_annex_e_schema():
    """Create Annex E compliance tables for sensitive data checks, access logging, and legal handling."""
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_sensitive_data_checks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id INTEGER NOT NULL,
            contains_personal_data INTEGER DEFAULT 0,
            contains_security_details INTEGER DEFAULT 0,
            contains_procurement_sensitive INTEGER DEFAULT 0,
            classification_correct INTEGER DEFAULT 0,
            access_group_correct INTEGER DEFAULT 0,
            audit_trail_enabled INTEGER DEFAULT 0,
            checked_by_actor_id INTEGER,
            checked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS km_access_log(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actor_id INTEGER,
            asset_type TEXT,
            asset_id INTEGER,
            classification TEXT,
            access_action TEXT,
            ts TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS km_legal_handling_log(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            asset_id INTEGER,
            asset_title TEXT,
            version TEXT,
            decision TEXT,
            legal_basis TEXT,
            redaction_applied INTEGER DEFAULT 0,
            owner_actor_id INTEGER,
            notes TEXT,
            decided_by_actor_id INTEGER,
            decided_at TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_km_access_log_asset
            ON km_access_log(asset_type, asset_id);
        CREATE INDEX IF NOT EXISTS idx_km_access_log_actor
            ON km_access_log(actor_id);
        CREATE INDEX IF NOT EXISTS idx_km_sensitive_data_checks_asset
            ON km_sensitive_data_checks(asset_id);
        '''
    )
    legal_cols = _get_table_columns('km_legal_handling_log')
    for name, ddl in [
        ('status', "TEXT NOT NULL DEFAULT 'Active'"),
        ('status_rationale', 'TEXT NULL'),
        ('status_changed_at', 'TEXT NULL'),
        ('status_changed_by_actor_id', 'INTEGER NULL'),
    ]:
        if name not in legal_cols:
            c.execute(f'ALTER TABLE km_legal_handling_log ADD COLUMN {name} {ddl}')
    conn.commit()


def upsert_sensitive_data_check(asset_id, data):
    """Insert or replace the sensitive data check record for an asset."""
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    c = conn.cursor()
    existing = c.execute(
        'SELECT id FROM km_sensitive_data_checks WHERE asset_id=?', (asset_id,)
    ).fetchone()
    fields = (
        'contains_personal_data',
        'contains_security_details',
        'contains_procurement_sensitive',
        'classification_correct',
        'access_group_correct',
        'audit_trail_enabled',
        'checked_by_actor_id',
        'notes',
    )
    if existing:
        set_clause = ', '.join(f'{f}=?' for f in fields) + ', checked_at=?'
        values = [int(data.get(f, 0)) if f != 'notes' and f != 'checked_by_actor_id'
                  else data.get(f)
                  for f in fields] + [now]
        c.execute(
            f'UPDATE km_sensitive_data_checks SET {set_clause} WHERE asset_id=?',
            values + [asset_id],
        )
    else:
        col_names = ', '.join(['asset_id'] + list(fields) + ['checked_at'])
        placeholders = ', '.join(['?'] * (len(fields) + 2))
        values = [asset_id] + [int(data.get(f, 0)) if f != 'notes' and f != 'checked_by_actor_id'
                                else data.get(f)
                                for f in fields] + [now]
        c.execute(
            f'INSERT INTO km_sensitive_data_checks({col_names}) VALUES({placeholders})',
            values,
        )
    conn.commit()


def get_sensitive_data_check(asset_id):
    """Return the sensitive data check record for an asset, or None."""
    c = get_connection().cursor()
    row = c.execute(
        'SELECT * FROM km_sensitive_data_checks WHERE asset_id=? ORDER BY id DESC LIMIT 1',
        (asset_id,),
    ).fetchone()
    return _row_to_dict(c, row) if row else None


def insert_access_log_entry(actor_id, asset_type, asset_id, classification, access_action):
    """Record an access event for a Confidential or Restricted asset."""
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    conn.execute(
        '''
        INSERT INTO km_access_log(actor_id, asset_type, asset_id, classification, access_action, ts)
        VALUES(?, ?, ?, ?, ?, ?)
        ''',
        (actor_id, asset_type, asset_id, classification, access_action, now),
    )
    conn.commit()


def list_access_log(asset_id=None, actor_id=None, limit=200, offset=0,
                    since_iso=None, until_iso=None, classification=None):
    """Return access log rows, optionally filtered.

    ``since_iso`` / ``until_iso`` are ISO timestamps (UTC, e.g. ``2026-04-01``)
    bracketing the ``ts`` column inclusively. ``classification`` is the raw
    classification string (e.g. ``'Confidential'``) or ``None``/``'All'``.
    """
    c = get_connection().cursor()
    conditions = []
    params = []
    if asset_id is not None:
        conditions.append('l.asset_id=?')
        params.append(asset_id)
    if actor_id is not None:
        conditions.append('l.actor_id=?')
        params.append(actor_id)
    if since_iso:
        conditions.append('l.ts >= ?')
        params.append(since_iso)
    if until_iso:
        conditions.append('l.ts <= ?')
        params.append(until_iso)
    if classification and classification != 'All':
        conditions.append('l.classification = ?')
        params.append(classification)
    where = ('WHERE ' + ' AND '.join(conditions)) if conditions else ''
    params.append(limit)
    params.append(offset)
    rows = c.execute(
        f'''
        SELECT l.*, a.name AS actor_name
          FROM km_access_log l
          LEFT JOIN actors a ON a.id = l.actor_id
         {where}
         ORDER BY l.ts DESC
         LIMIT ? OFFSET ?
        ''',
        params,
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def insert_legal_handling_entry(data):
    """Insert a new legal handling decision log entry."""
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    conn.execute(
        '''
        INSERT INTO km_legal_handling_log(
            asset_id, asset_title, version, decision, legal_basis,
            redaction_applied, owner_actor_id, notes, decided_by_actor_id, decided_at
        ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            data.get('asset_id'),
            data.get('asset_title') or '',
            data.get('version') or '',
            data.get('decision') or '',
            data.get('legal_basis') or '',
            1 if data.get('redaction_applied') else 0,
            data.get('owner_actor_id'),
            data.get('notes') or '',
            data.get('decided_by_actor_id'),
            now,
        ),
    )
    conn.commit()


def list_legal_handling_entries(limit=100):
    """Return legal handling log entries newest first."""
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT l.*, a.name AS decided_by_name
          FROM km_legal_handling_log l
          LEFT JOIN actors a ON a.id = l.decided_by_actor_id
         ORDER BY l.decided_at DESC, l.id DESC
         LIMIT ?
        ''',
        (limit,),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def get_legal_handling_entry(entry_id):
    """Return a single legal handling log entry by id, or None."""
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT l.*, a.name AS decided_by_name
          FROM km_legal_handling_log l
          LEFT JOIN actors a ON a.id = l.decided_by_actor_id
         WHERE l.id=?
        ''',
        (entry_id,),
    ).fetchone()
    return _row_to_dict(c, row) if row else None


def update_legal_handling_entry(entry_id, data, actor_id=None):
    """Update a legal handling log entry. Logs to audit."""
    conn = get_connection()
    c = conn.cursor()
    before_row = c.execute(
        'SELECT * FROM km_legal_handling_log WHERE id=?', (entry_id,)
    ).fetchone()
    before = _row_to_dict(c, before_row) if before_row else None
    c.execute(
        '''
        UPDATE km_legal_handling_log
           SET asset_id=?, asset_title=?, version=?, decision=?,
               legal_basis=?, redaction_applied=?, notes=?
         WHERE id=?
        ''',
        (
            data.get('asset_id'),
            data.get('asset_title') or '',
            data.get('version') or '',
            data.get('decision') or '',
            data.get('legal_basis') or '',
            1 if data.get('redaction_applied') else 0,
            data.get('notes') or '',
            entry_id,
        ),
    )
    conn.commit()
    after_row = c.execute(
        'SELECT * FROM km_legal_handling_log WHERE id=?', (entry_id,)
    ).fetchone()
    after = _row_to_dict(c, after_row) if after_row else None
    log_audit(actor_id, 'UPDATE', 'legal_handling', entry_id, before, after,
              context='Legal Handling',
              notes=f"Updated: {data.get('decision') or ''}")


def update_legal_handling_status(entry_id, status, rationale=None, actor_id=None):
    """Mark a legal handling decision Active / Superseded / Withdrawn.

    Records who changed the status, when, and an optional rationale.
    Logs to audit.
    """
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    c = conn.cursor()
    before_row = c.execute(
        'SELECT * FROM km_legal_handling_log WHERE id=?', (entry_id,)
    ).fetchone()
    before = _row_to_dict(c, before_row) if before_row else None
    c.execute(
        '''
        UPDATE km_legal_handling_log
           SET status=?, status_rationale=?, status_changed_at=?,
               status_changed_by_actor_id=?
         WHERE id=?
        ''',
        (status, rationale or '', now, actor_id, entry_id),
    )
    conn.commit()
    after_row = c.execute(
        'SELECT * FROM km_legal_handling_log WHERE id=?', (entry_id,)
    ).fetchone()
    after = _row_to_dict(c, after_row) if after_row else None
    log_audit(actor_id, 'STATUS', 'legal_handling', entry_id, before, after,
              context='Legal Handling',
              notes=f'Status: {status}')


def _migrate_deployment_schema():
    """Create Annex G deployment checklist and maturity assessment tables."""
    conn = get_connection()
    c = conn.cursor()
    c.executescript(
        '''
        CREATE TABLE IF NOT EXISTS km_deployment_checklist(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phase TEXT NOT NULL,
            check_item TEXT NOT NULL,
            is_completed INTEGER DEFAULT 0,
            completed_by_actor_id INTEGER,
            completed_at TEXT,
            evidence_reference TEXT,
            notes TEXT
        );

        CREATE TABLE IF NOT EXISTS km_maturity_assessments(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            assessment_date TEXT,
            current_level INTEGER,
            level_label TEXT,
            evidence_summary TEXT,
            risks_identified TEXT,
            next_focus TEXT,
            assessed_by_actor_id INTEGER,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        );
        '''
    )
    conn.commit()

    # Seed checklist only once
    existing = c.execute('SELECT COUNT(*) FROM km_deployment_checklist').fetchone()[0]
    if existing == 0:
        items = [
            ('Phase 0 - Preparation', 'Sponsor and KM Lead formally nominated'),
            ('Phase 0 - Preparation', 'Governance committee established'),
            ('Phase 0 - Preparation', 'Pilot scope defined'),
            ('Phase 0 - Preparation', 'Templates approved'),
            ('Phase 0 - Preparation', 'Metadata dictionary and naming rules approved'),
            ('Phase 0 - Preparation', 'Classification scheme and access model approved'),
            ('Phase 0 - Preparation', 'Repository configured'),
            ('Phase 0 - Preparation', 'Baseline measurement method agreed'),
            ('Phase 1 - Pilot', 'Knowledge audit completed for pilot scope'),
            ('Phase 1 - Pilot', 'Prioritized backlog created and owners assigned'),
            ('Phase 1 - Pilot', 'First wave of assets captured validated and published'),
            ('Phase 1 - Pilot', 'Training and onboarding delivered for pilot users'),
            ('Phase 1 - Pilot', 'Feedback loop active'),
            ('Phase 1 - Pilot', 'Monthly KPI dashboard produced and reviewed'),
            ('Phase 1 - Pilot', 'Adjustments applied to templates taxonomy access model'),
            ('Phase 2 - Expansion', 'Scope expanded to new domains based on KPI evidence'),
            ('Phase 2 - Expansion', 'Communities of practice launched'),
            ('Phase 2 - Expansion', 'Standard review cadence enforced for critical assets'),
            ('Phase 2 - Expansion', 'Search and findability enhancements implemented'),
            ('Phase 2 - Expansion', 'Quality and security sampling reviews executed quarterly'),
            ('Phase 2 - Expansion', 'Institution-wide reporting initiated'),
            ('Phase 3 - Institutionalization', 'KM integrated into routine management reviews'),
            ('Phase 3 - Institutionalization', 'Ownership succession plan defined for critical domains'),
            ('Phase 3 - Institutionalization', 'Continuous improvement backlog managed systematically'),
            ('Phase 3 - Institutionalization', 'Audit evidence pack maintained continuously'),
            ('Phase 3 - Institutionalization', 'Maturity assessments performed and roadmap updated'),
            ('Phase 3 - Institutionalization', 'Scaling and tool integration decisions validated through governance'),
        ]
        c.executemany(
            'INSERT INTO km_deployment_checklist(phase, check_item) VALUES(?, ?)',
            items,
        )
        conn.commit()


def list_deployment_checklist(phase_filter=None):
    """Return deployment checklist rows, optionally filtered by phase."""
    c = get_connection().cursor()
    if phase_filter:
        rows = c.execute(
            '''
            SELECT d.*, a.name AS completed_by_name
              FROM km_deployment_checklist d
              LEFT JOIN actors a ON a.id = d.completed_by_actor_id
             WHERE d.phase = ?
             ORDER BY d.id
            ''',
            (phase_filter,),
        ).fetchall()
    else:
        rows = c.execute(
            '''
            SELECT d.*, a.name AS completed_by_name
              FROM km_deployment_checklist d
              LEFT JOIN actors a ON a.id = d.completed_by_actor_id
             ORDER BY d.id
            ''',
        ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def update_deployment_check(check_id, is_completed, actor_id, evidence_reference, notes):
    """Update completion state and metadata for a deployment checklist item."""
    now = utc_now().isoformat(timespec='seconds') if is_completed else None
    conn = get_connection()
    conn.execute(
        '''
        UPDATE km_deployment_checklist
           SET is_completed=?, completed_by_actor_id=?, completed_at=?,
               evidence_reference=?, notes=?
         WHERE id=?
        ''',
        (1 if is_completed else 0,
         actor_id if is_completed else None,
         now,
         evidence_reference or '',
         notes or '',
         check_id),
    )
    conn.commit()


def insert_maturity_assessment(data):
    """Insert a new maturity assessment record."""
    now = utc_now().isoformat(timespec='seconds')
    conn = get_connection()
    conn.execute(
        '''
        INSERT INTO km_maturity_assessments(
            assessment_date, current_level, level_label,
            evidence_summary, risks_identified, next_focus,
            assessed_by_actor_id, created_at
        ) VALUES(?, ?, ?, ?, ?, ?, ?, ?)
        ''',
        (
            data.get('assessment_date') or now[:10],
            data.get('current_level', 0),
            data.get('level_label') or '',
            data.get('evidence_summary') or '',
            data.get('risks_identified') or '',
            data.get('next_focus') or '',
            data.get('assessed_by_actor_id'),
            now,
        ),
    )
    conn.commit()


def list_maturity_assessments(limit=20):
    """Return maturity assessments newest first."""
    c = get_connection().cursor()
    rows = c.execute(
        '''
        SELECT m.*, a.name AS assessed_by_name
          FROM km_maturity_assessments m
          LEFT JOIN actors a ON a.id = m.assessed_by_actor_id
         ORDER BY m.assessment_date DESC, m.id DESC
         LIMIT ?
        ''',
        (limit,),
    ).fetchall()
    return [_row_to_dict(c, row) for row in rows]


def get_maturity_assessment(assessment_id):
    """Return a single maturity assessment row joined with the assessor name."""
    c = get_connection().cursor()
    row = c.execute(
        '''
        SELECT m.*, a.name AS assessed_by_name
          FROM km_maturity_assessments m
          LEFT JOIN actors a ON a.id = m.assessed_by_actor_id
         WHERE m.id = ?
        ''',
        (assessment_id,),
    ).fetchone()
    return _row_to_dict(c, row) if row else None


def update_maturity_assessment(assessment_id, data, actor_id=None):
    """Update an existing maturity assessment. Logs to audit."""
    conn = get_connection()
    c = conn.cursor()
    before_row = c.execute(
        'SELECT * FROM km_maturity_assessments WHERE id=?', (assessment_id,)
    ).fetchone()
    before = _row_to_dict(c, before_row) if before_row else None
    c.execute(
        '''
        UPDATE km_maturity_assessments
           SET assessment_date=?, current_level=?, level_label=?,
               evidence_summary=?, risks_identified=?, next_focus=?
         WHERE id=?
        ''',
        (
            data.get('assessment_date') or '',
            data.get('current_level', 0),
            data.get('level_label') or '',
            data.get('evidence_summary') or '',
            data.get('risks_identified') or '',
            data.get('next_focus') or '',
            assessment_id,
        ),
    )
    conn.commit()
    after_row = c.execute(
        'SELECT * FROM km_maturity_assessments WHERE id=?', (assessment_id,)
    ).fetchone()
    after = _row_to_dict(c, after_row) if after_row else None
    log_audit(
        actor_id, 'UPDATE', 'maturity_assessment', assessment_id, before, after,
        context='Maturity Assessment',
        notes=f"Updated: Level {data.get('current_level', 0)}",
    )


def delete_maturity_assessment(assessment_id, actor_id=None):
    """Delete a maturity assessment by id. Logs to audit."""
    conn = get_connection()
    c = conn.cursor()
    before_row = c.execute(
        'SELECT * FROM km_maturity_assessments WHERE id=?', (assessment_id,)
    ).fetchone()
    before = _row_to_dict(c, before_row) if before_row else None
    c.execute('DELETE FROM km_maturity_assessments WHERE id=?', (assessment_id,))
    conn.commit()
    log_audit(
        actor_id, 'DELETE', 'maturity_assessment', assessment_id, before, None,
        context='Maturity Assessment',
        notes='Deleted',
    )


# Initialize database when module is imported
init_db()
