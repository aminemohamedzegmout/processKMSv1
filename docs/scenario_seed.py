"""Compatibility entrypoint for scenario seeding from the docs folder.

Allows both commands to work:
- python scenario_seed.py --validate
- python docs/scenario_seed.py --validate
"""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.scenario_seed import main


if __name__ == '__main__':
    main()
