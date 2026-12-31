"""The desktop must authenticate on launch and when selecting a different account."""
from types import SimpleNamespace
import pytest
import database as db
from data import identity
from ui_infra import sign_in
from ui_infra.localization import Localizer


@pytest.fixture
def accounts(tmp_path, monkeypatch):
    monkeypatch.setattr(db, 'DB_NAME', str(tmp_path / 'people.sqlite'))
    db.init_db()
    conn = db.get_connection()
    admin, _ = identity.admin_for_setup(conn)
    viewer = db.insert_employee('Reader','Office','Public','Team','Viewer')
    return conn, admin, viewer


def test_initial_admin_only_and_no_plaintext(accounts):
    conn, admin, viewer = accounts
    secret = 'synthetic-test-secret'
    with pytest.raises(PermissionError):
        identity.set_password(conn, viewer, secret)
    identity.set_password(conn, admin, secret)
    assert identity.admin_for_setup(conn) is None
    with pytest.raises(PermissionError):
        identity.set_password(conn, admin, secret)
    assert identity.authenticate(conn, admin, secret)
    assert not identity.authenticate(conn, viewer, secret)
    assert all(secret not in line for line in conn.iterdump())


def test_salts_reset_and_local_permissions(accounts):
    conn, admin, user = accounts
    pwd = 'passphrase-for-tests'
    identity.set_password(conn, admin, pwd)
    identity.set_password(conn, user, pwd, requester=admin)
    assert conn.execute('SELECT count(DISTINCT verifier) FROM actor_credentials').fetchone()[0] == 2
    with pytest.raises(PermissionError):
        identity.set_password(conn, admin, pwd, requester=user)
    with pytest.raises(ValueError):
        identity.set_password(conn, user, 'abc', requester=admin)
    identity.set_password(conn, user, pwd+'!', requester=user)
    assert not identity.authenticate(conn, user, pwd)
    assert identity.authenticate(conn, user, pwd+'!')
    db.delete_employee(user)
    assert not identity.authenticate(conn, user, pwd+'!')
    assert not conn.execute('SELECT 1 FROM actor_credentials WHERE actor_id=?', (user,)).fetchone()


def test_throttle_is_persistent_and_expiring(accounts, monkeypatch):
    conn, admin, _ = accounts
    pwd = 'synthetic-only-pass'
    identity.set_password(conn, admin, pwd)
    monkeypatch.setattr(identity.time, 'time', lambda: 1000)
    for _ in range(5):
        assert not identity.authenticate(conn, admin, 'incorrect')
    assert not identity.authenticate(conn, admin, pwd)
    monkeypatch.setattr(identity.time, 'time', lambda: 1061)
    assert identity.authenticate(conn, admin, pwd)
    assert conn.execute("SELECT count(*) FROM audit_log WHERE action='SIGN_IN_DENIED' AND actor_id IS NULL").fetchone()[0] == 6


def test_startup_cancellation_and_restart_require_verification(accounts, monkeypatch):
    conn, admin, reader = accounts
    tr = Localizer('en').tr
    app = SimpleNamespace(tr=tr)
    monkeypatch.setattr(sign_in.simpledialog, 'askstring', lambda *a, **kw: None)
    assert sign_in.sign_in(app) is None and not identity.enrolled(conn)
    monkeypatch.setattr(sign_in.simpledialog, 'askstring', lambda *a, **kw: 'synthetic-test-pass')
    assert sign_in.sign_in(app) == admin
    monkeypatch.setattr(sign_in,'AccountPicker',lambda *a: SimpleNamespace(result=admin))
    assert sign_in.sign_in(app) == admin
    monkeypatch.setattr(sign_in.simpledialog, 'askstring', lambda *a, **kw: None)
    assert not sign_in.challenge(app,admin)
    monkeypatch.setattr(sign_in,'AccountPicker',lambda *a: SimpleNamespace(result=None))
    assert sign_in.sign_in(app) is None


def test_demo_seed_never_replaces_existing_file(accounts, tmp_path):
    from scripts.scenario_seed import seed_framework_scenarios
    existing = tmp_path / 'preserve.db'
    existing.write_bytes(b'sentinel')
    with pytest.raises(FileExistsError):
        seed_framework_scenarios(str(existing))
    assert existing.read_bytes() == b'sentinel'


def test_demo_links_and_returned_assets(tmp_path):
    from scripts.scenario_seed import seed_framework_scenarios, run_framework_validation
    seed = seed_framework_scenarios(str(tmp_path / 'case.db'))
    assert len(run_framework_validation(seed)) == 10
    assert all(ok for ok, _ in run_framework_validation(seed).values())
    rows = db.get_connection().execute(
        'SELECT count(*) FROM knowledge_assets a JOIN processes p ON p.id=a.process_id').fetchone()
    assert rows == (8,)
    for aid in [seed['adrs']['a4_returned'], seed['kas']['k4_returned']]:
        events = [e['event_type'] for e in db.get_item_timeline('knowledge_asset',aid)]
        assert 'Changes Requested' in events and 'Submitted for Review' in events


def test_copy_refuses_invalid_or_preexisting_destinations(tmp_path):
    from scripts.import_v1 import copy_profile
    import sqlite3
    src = tmp_path / 'not_processkms.db'
    dst = tmp_path / 'destination.db'
    sqlite3.connect(src).close()
    with pytest.raises(ValueError):
        copy_profile(src,dst)
    assert not dst.exists()
    dst.write_bytes(b'unchanged')
    with pytest.raises(FileExistsError):
        copy_profile(src,dst)
    assert dst.read_bytes()==b'unchanged'
