"""Per-record clocks for the age of a draft and the current review cycle."""


def migrate(conn):
    # Existing database copies retain all prior column values. Derive missing
    # procedure dates only from dated evidence, never from the upgrade time.
    columns = {r[1] for r in conn.execute("PRAGMA table_info(processes)")}
    if 'created_at' not in columns:
        conn.execute('ALTER TABLE processes ADD COLUMN created_at TEXT')
        conn.execute("""
            UPDATE processes SET created_at=(
                SELECT ts FROM audit_log
                 WHERE entity_type='process' AND entity_id=processes.id AND action='CREATE'
                 ORDER BY id LIMIT 1)
        """)
    if 'updated_at' not in columns:
        conn.execute('ALTER TABLE processes ADD COLUMN updated_at TEXT')
        conn.execute("""
            UPDATE processes SET updated_at=(
                SELECT ts FROM audit_log
                 WHERE entity_type='process' AND entity_id=processes.id
                   AND action IN ('CREATE','UPDATE','ACCESS_CHANGE','STATUS_CHANGE')
                 ORDER BY id DESC LIMIT 1)
        """)
    for table, entity in [('knowledge_assets','knowledge_asset'), ('processes','process')]:
        if 'submitted_at' not in {r[1] for r in conn.execute(f'PRAGMA table_info({table})')}:
            conn.execute(f'ALTER TABLE {table} ADD COLUMN submitted_at TEXT')
            conn.execute(f"""
                UPDATE {table} SET submitted_at=(
                    SELECT ts FROM audit_log
                     WHERE entity_type=? AND entity_id={table}.id AND action='STATUS_CHANGE'
                     ORDER BY id DESC LIMIT 1)
                 WHERE status='Under Review'
            """, (entity,))
    # Edits to the steps of a draft are edits to the procedure itself.
    for event, source in [('INSERT', 'NEW'), ('UPDATE', 'NEW'), ('DELETE', 'OLD')]:
        conn.execute(f"""
            CREATE TRIGGER IF NOT EXISTS process_activity_on_task_{event}
            AFTER {event} ON tasks
            BEGIN
                UPDATE processes SET updated_at=CURRENT_TIMESTAMP
                WHERE id={source}.process_id AND status='Draft';
            END
        """)
