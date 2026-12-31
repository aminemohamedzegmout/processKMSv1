"""Reproduce the full synthetic knowledge health example in a disposable profile.

Run with python -m scripts.health_example. No existing database is used.
"""
import argparse
from contextlib import redirect_stdout
from dataclasses import asdict
from datetime import date
import json
import os
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch

from services.knowledge_health import evaluate_health


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seed-day', type=date.fromisoformat, default=date(2026, 6, 30))
    parser.add_argument('--reference-day', type=date.fromisoformat, default=date(2026, 6, 30))
    args = parser.parse_args()
    if args.seed_day > args.reference_day:
        parser.error('The seed day cannot be after the reference day.')
    # database.py opens a connection at import. Never reset an existing profile.
    if 'database' in sys.modules:
        parser.error('Run this command in a fresh interpreter.')
    root = Path.cwd()
    with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {
        'HOME': folder, 'APPDATA': folder, 'LOCALAPPDATA': folder,
    }):
        # A legacy processes.db in the working directory must not be imported.
        os.chdir(folder)
        try:
            with redirect_stdout(sys.stderr):
                import database
                from scripts import seed_demo_data_full as seed
                if not Path(database.get_db_path()).is_relative_to(Path(folder).resolve()):
                    raise RuntimeError('Expected an isolated demonstration database.')
                with patch.object(sys, 'argv', ['seed_demo_data_full.py', '--all']):
                    if seed.main() != 0:
                        raise RuntimeError('Could not initialise the demonstration data.')
            conn = database.get_connection()
            try:
                # Make the fixture's age input independent of the wall clock.
                stamp = args.seed_day.isoformat() + 'T12:00:00'
                for table in ('knowledge_assets', 'processes'):
                    conn.execute(f"""UPDATE {table} SET created_at=?, updated_at=?,
                                 submitted_at=CASE WHEN status='Under Review' THEN ? END""",
                                 (stamp, stamp, stamp))
                snapshot = evaluate_health(conn, reference_day=args.reference_day)
            finally:
                conn.close()
        finally:
            os.chdir(root)
    score = snapshot.score
    output = {
        'creation_day': str(args.seed_day),
        'reference_day': str(snapshot.day),
        'processes': len(snapshot.processes),
        'assets': len(snapshot.assets),
        'counts': asdict(score),
        'points': score.points(),
        'governance_findings': len(snapshot.governance),
        'coverage': [{'process': p['id'], 'ka': ka, 'adr': adr} for p, ka, adr in snapshot.coverage],
        'review': [{'type': r['kind'], 'id': r['id'], 'reason': code} for r, code in snapshot.review],
        'governance': [{'type': r['kind'], 'id': r['id'], 'reason': code}
                       for r, code, _, _ in snapshot.governance],
        'sensitivity': [{'weights': list(w), 'points': score.points(w)}
                        for w in [(4, 5, 3), (6, 5, 3), (5, 4, 3), (5, 6, 3), (5, 5, 2), (5, 5, 4)]],
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
