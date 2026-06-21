"""Guards that requirements.txt declares the third-party packages that
production modules import at module load time.

These modules are imported transitively by ui.py at startup, so a missing
declaration means a clean `pip install -r requirements.txt` cannot launch
the app even though the test suite (which uses importorskip guards) may
still pass.
"""

import pathlib
import re

# import name -> backing distribution name as it appears in requirements.txt
REQUIRED_RUNTIME_PACKAGES = {
    "ttkbootstrap": "ttkbootstrap",
    "tkcalendar": "tkcalendar",
    "graphviz": "graphviz",   # rendering/graph.py: from graphviz import Digraph
    "PIL": "pillow",          # rendering/widgets.py: from PIL import Image, ...
    "matplotlib": "matplotlib",  # analytics/metrics.py: import matplotlib.pyplot
}

_DIST_RE = re.compile(r"^\s*([A-Za-z0-9._-]+)")


def _declared_distributions():
    req = pathlib.Path(__file__).resolve().parent.parent / "requirements.txt"
    declared = set()
    for line in req.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        match = _DIST_RE.match(line)
        if match:
            declared.add(match.group(1).lower())
    return declared


def test_hard_runtime_deps_declared_in_requirements():
    declared = _declared_distributions()
    missing = sorted(
        dist for dist in REQUIRED_RUNTIME_PACKAGES.values()
        if dist.lower() not in declared
    )
    assert not missing, f"requirements.txt is missing hard runtime deps: {missing}"
