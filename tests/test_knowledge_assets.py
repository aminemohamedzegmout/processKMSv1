import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import database
import governance


def _reset_db(tmp_path, monkeypatch):
    db_path = tmp_path / 'test_assets.db'
    monkeypatch.setattr(database, 'DB_NAME', str(db_path))
    if database._conn is not None:
        database._conn.close()
    database._conn = None
    database.init_db()
    return database.get_connection()


def test_adr_lifecycle_search_and_audit(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Admin User','Admin')")
    admin_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer User','Reviewer')")
    reviewer_id = c.lastrowid
    c.execute("INSERT INTO processes(name, description) VALUES(?,?)", ('Claims', 'Claims flow'))
    process_id = c.lastrowid
    conn.commit()

    asset_id = database.insert_knowledge_asset('ADR-001 Claims Decision', actor_id=admin_id, process_id=process_id)
    database.update_adr_content(asset_id, {
        'context': 'Claims backlog',
        'decision': 'Implement triage queue',
        'rationale': 'Reduce wait times significantly',
        'options_considered': 'Do nothing',
        'consequences': 'Needs staffing',
        'references': 'ref-1',
    }, actor_id=admin_id)

    hits = database.search_knowledge_assets('wait times')
    assert hits and hits[0]['asset_id'] == asset_id

    database.update_knowledge_asset(asset_id, actor_id=admin_id, owner_actor_id=admin_id, validator_actor_id=reviewer_id, effective_date='2026-01-01')
    database.update_knowledge_asset_status(asset_id, 'Under Review', actor_id=admin_id)
    database.update_knowledge_asset_status(asset_id, 'Published', actor_id=reviewer_id)

    cloned = database.clone_adr_asset_version(asset_id, actor_id=admin_id)
    assert cloned is not None
    cloned_asset = database.get_knowledge_asset(cloned)
    assert cloned_asset['status'] == 'Draft'
    assert cloned_asset['version'] == 'v1.1'

    actions = [
        row[0]
        for row in c.execute(
            "SELECT action FROM audit_log WHERE entity_type IN ('knowledge_asset','adr_content') ORDER BY id"
        ).fetchall()
    ]
    assert 'CREATE' in actions
    assert 'UPDATE' in actions
    assert 'STATUS_CHANGE' in actions
    assert 'PUBLISH' in actions
    assert 'CLONE_VERSION' in actions


def test_governance_asset_permissions(monkeypatch):
    monkeypatch.setattr(governance, 'get_access_groups_for_actor', lambda actor_id: {10} if actor_id == 5 else set())
    monkeypatch.setattr(governance, 'get_access_groups', lambda: [(10, 'Security')])

    restricted = {'classification': 'Restricted', 'access_group_id': 10, 'status': 'Draft'}
    confidential = {'classification': 'Confidential', 'access_group_id': 10, 'status': 'Draft'}
    review_ready = {'status': 'Under Review', 'owner_actor_id': 1, 'validator_actor_id': 2, 'effective_date': '2026-03-01'}

    assert governance.can_view_asset({'classification': 'Internal'}, 99, 'Viewer')[0]
    assert governance.can_view_asset(confidential, 1, 'Admin')[0]
    assert governance.can_view_asset(confidential, 5, 'Viewer')[0]
    assert not governance.can_view_asset(confidential, 7, 'Viewer')[0]
    assert governance.can_view_asset(restricted, 1, 'Admin')[0]
    assert governance.can_view_asset(restricted, 5, 'Reviewer')[0]
    assert governance.can_view_asset(restricted, 5, 'Editor')[0]

    assert governance.can_edit_asset({'classification': 'Internal', 'status': 'Draft'}, 2, 'Editor')[0]
    assert not governance.can_edit_asset({'classification': 'Internal', 'status': 'Published'}, 2, 'Editor')[0]
    assert governance.can_submit_asset_for_review({'status': 'Draft'}, 2, 'Editor')[0]
    assert governance.can_publish_asset(review_ready, 2, 'Reviewer')[0]
    assert governance.can_create_new_asset_version({'status': 'Published'}, 2, 'Editor')[0]


def test_get_knowledge_assets_by_ids_returns_metadata_rows(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Admin User','Admin')")
    admin_id = c.lastrowid
    c.execute("INSERT INTO processes(name, description) VALUES(?,?)", ('Claims', 'Claims flow'))
    process_id = c.lastrowid
    conn.commit()

    aid1 = database.insert_knowledge_asset(
        'ADR-100 Intake Routing',
        actor_id=admin_id,
        process_id=process_id,
        classification='Restricted',
        access_group_id=3,
    )
    aid2 = database.insert_knowledge_asset(
        'ADR-101 Triage Thresholds',
        actor_id=admin_id,
        process_id=process_id,
        classification='Confidential',
        access_group_id=4,
    )

    rows = database.get_knowledge_assets_by_ids([aid1, aid1, 'bad', aid2, 99999])
    by_id = {row['id']: row for row in rows}

    assert set(by_id) == {aid1, aid2}
    assert by_id[aid1]['process_id'] == process_id
    assert by_id[aid1]['classification'] == 'Restricted'
    assert by_id[aid1]['access_group_id'] == 3
    assert by_id[aid2]['classification'] == 'Confidential'
    assert by_id[aid2]['access_group_id'] == 4


def test_ka_lifecycle_search_feedback_and_clone(tmp_path, monkeypatch):
    conn = _reset_db(tmp_path, monkeypatch)
    c = conn.cursor()
    c.execute("INSERT INTO actors(name, role) VALUES('Editor User','Editor')")
    editor_id = c.lastrowid
    c.execute("INSERT INTO actors(name, role) VALUES('Reviewer User','Reviewer')")
    reviewer_id = c.lastrowid
    conn.commit()

    aid = database.insert_knowledge_asset('KA-001 VPN Troubleshooting', actor_id=editor_id, asset_type='KA')
    database.update_ka_content(aid, {
        'problem': 'VPN fails to connect',
        'symptoms': 'Timeout and auth loop',
        'environment': 'Windows laptop',
        'root_cause': 'Expired profile cert',
        'resolution_steps': 'Renew cert then reconnect',
        'workarounds': 'Use web portal',
        'verification': 'Ping internal host',
        'references': 'KB-123',
    }, actor_id=editor_id)
    database.update_knowledge_asset(aid, actor_id=editor_id, owner_actor_id=editor_id, validator_actor_id=reviewer_id, effective_date='2026-01-01')
    database.update_knowledge_asset_status(aid, 'Under Review', actor_id=editor_id)
    database.update_knowledge_asset_status(aid, 'Published', actor_id=reviewer_id)

    hits = database.search_knowledge_assets('Renew cert')
    assert any(h['asset_id'] == aid and h['asset_type'] == 'KA' for h in hits)

    database.insert_ka_feedback(editor_id, aid, 'vpn issue', 1)
    database.insert_ka_feedback(editor_id, aid, 'vpn issue', 0)
    summary = database.get_ka_feedback_summary(aid)
    assert summary == {'helpful': 1, 'not_helpful': 1, 'total': 2}

    cloned = database.clone_adr_asset_version(aid, actor_id=editor_id)
    cloned_asset = database.get_knowledge_asset(cloned)
    assert cloned_asset['asset_type'] == 'KA'
    assert cloned_asset['resolution_steps'] == 'Renew cert then reconnect'
