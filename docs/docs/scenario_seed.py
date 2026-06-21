"""Nested compatibility entrypoint for accidental docs/docs invocation.

Supports commands executed from either repository root or docs directory, e.g.
- python docs/scenario_seed.py --validate      (from repo root)
- python docs\\scenario_seed.py --validate      (from docs working dir on Windows)
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scripts.scenario_seed import main


if __name__ == '__main__':
    main()
