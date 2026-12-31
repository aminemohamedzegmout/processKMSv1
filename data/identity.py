"""Local workstation identities. Callers must protect the SQLite file with OS permissions."""
import hashlib
import hmac
import secrets
import time

ITERATIONS = 600_000
MIN_LENGTH = 12


def migrate(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS actor_credentials (
            actor_id INTEGER PRIMARY KEY REFERENCES actors(id),
            salt BLOB NOT NULL, verifier BLOB NOT NULL, iterations INTEGER NOT NULL,
            failures INTEGER NOT NULL DEFAULT 0, retry_after INTEGER NOT NULL DEFAULT 0
        );
        CREATE TRIGGER IF NOT EXISTS clear_deleted_identity
            AFTER DELETE ON actors
            BEGIN
                DELETE FROM actor_credentials WHERE actor_id=old.id;
                DELETE FROM actor_access WHERE actor_id=old.id;
            END;
    """)


def _derive(password, salt, iterations):
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations)


def _audit(actor_id, action, target):
    from database import log_audit
    log_audit(actor_id, action, 'actor', target, None, None, context='Local sign-in', commit=False)


def enrolled(conn):
    return conn.execute('SELECT EXISTS(SELECT 1 FROM actor_credentials)').fetchone()[0] == 1


def admin_for_setup(conn):
    if enrolled(conn):
        return None
    row = conn.execute("SELECT id, name FROM actors WHERE role='Admin' ORDER BY id LIMIT 1").fetchone()
    return row


def set_password(conn, target, password, *, requester=None):
    """Enrol the first administrator or reset a credential after UI reauthentication."""
    if not isinstance(password, str) or len(password.strip()) < MIN_LENGTH:
        raise ValueError('Password too short')
    salt = secrets.token_bytes(16)
    verifier = _derive(password, salt, ITERATIONS)
    with conn:
        conn.execute('BEGIN IMMEDIATE')
        if not conn.execute('SELECT 1 FROM actors WHERE id=?', (target,)).fetchone():
            raise PermissionError('Unknown account')
        if requester is None:
            initial = admin_for_setup(conn)
            if initial is None or initial[0] != target:
                raise PermissionError('Initial setup unavailable')
            action = 'INITIAL_ENROLMENT'
        else:
            row = conn.execute('SELECT role FROM actors JOIN actor_credentials ON actors.id=actor_id '
                               'WHERE actors.id=?', (requester,)).fetchone()
            if not row or (target != requester and row[0] != 'Admin'):
                raise PermissionError('Only an administrator can enrol another account')
            action = 'PASSWORD_CHANGED' if target == requester else 'PASSWORD_RESET'
        conn.execute('INSERT OR REPLACE INTO actor_credentials(actor_id,salt,verifier,iterations) '
                     'VALUES(?,?,?,?)', (target, salt, verifier, ITERATIONS))
        _audit(requester if requester is not None else target, action, target)


def authenticate(conn, target, password):
    """Return False on missing credentials or failed verification. Never log the secret."""
    with conn:
        conn.execute('BEGIN IMMEDIATE')
        row = conn.execute('SELECT salt,verifier,iterations,failures,retry_after '
                           'FROM actor_credentials JOIN actors ON actor_id=actors.id '
                           'WHERE actor_id=?', (target,)).fetchone()
        now = int(time.time())
        if not row or row[4] > now:
            _audit(None, 'SIGN_IN_DENIED', target)
            return False
        valid = hmac.compare_digest(_derive(password, row[0], row[2]), row[1])
        attempts = 0 if valid else row[3] + 1
        pause = now + 60 if attempts >= 5 else 0
        conn.execute('UPDATE actor_credentials SET failures=?, retry_after=? WHERE actor_id=?',
                     (attempts if not pause else 0, pause, target))
        _audit(target if valid else None, 'SIGN_IN' if valid else 'SIGN_IN_DENIED', target)
        return valid
