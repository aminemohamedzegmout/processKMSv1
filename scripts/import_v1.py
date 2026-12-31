"""Copy a trusted v1.0.0 or v1.1.0 database to a NEW profile. Close the old app first.

Run before launching v1.1.1, using python -m scripts.import_v1 /path/to/processkms.db.
Opening the new app will migrate only the copy. The old database is read-only.
"""
import argparse
from contextlib import closing
from pathlib import Path
import sqlite3
import tempfile
import os

from data.paths import profile_dir


def copy_profile(source: Path, destination: Path):
    source = source.expanduser().resolve(strict=True)
    destination = destination.expanduser().absolute()
    if destination.exists():
        raise FileExistsError(f'Profile already exists at {destination}')
    with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True)) as old:
        old.execute('PRAGMA query_only=ON')
        tables = {r[0] for r in old.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        required = {'actors', 'processes', 'knowledge_assets', 'tasks', 'review_comments', 'audit_log'}
        if not required.issubset(tables):
            raise ValueError('Expected a ProcessKMS v1.0.0 or v1.1.0 database')
        if 'actor_credentials' in tables:
            impacts = {r[1] for r in old.execute('PRAGMA table_info(process_impact_reviews)')}
            if 'target_process_id' not in impacts or 'submitted_at' in {
                    r[1] for r in old.execute('PRAGMA table_info(knowledge_assets)')}:
                raise ValueError('Expected a ProcessKMS v1.1.0 database')
        if not old.execute("SELECT 1 FROM actors WHERE upper(role)='ADMIN'").fetchone():
            raise ValueError('No administrator found in the source database')
        destination.parent.mkdir(parents=True,mode=0o700,exist_ok=True)
        with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
            stage = Path(folder) / 'import.db'
            with closing(sqlite3.connect(stage)) as new:
                old.backup(new)
                if new.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
                    raise ValueError('The copy did not pass the SQLite integrity check')
                counts = {name:new.execute(f'SELECT count(*) FROM {name}').fetchone()[0]
                          for name in sorted(required)}
            stage.chmod(0o600)
            # Create a new destination atomically. An existing profile always wins.
            os.link(stage, destination)
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    args = parser.parse_args()
    destination = profile_dir() / 'processkms.db'
    try:
        counts = copy_profile(args.source, destination)
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.error(str(exc))
    print('Copied to', destination)
    print('Copied records', counts)
    print('Start the new application as the trusted administrator to complete setup.')


if __name__ == '__main__':
    main()
