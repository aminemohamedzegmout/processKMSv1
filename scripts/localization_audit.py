#!/usr/bin/env python3
"""Lightweight UI localization audit for page modules.

Scans Python files and reports obvious hardcoded user-facing strings
that are likely not routed through the translation layer.
"""

from __future__ import annotations

import pathlib
import re
from collections import defaultdict


ROOTS = ('pages', 'ui_components', 'ui_shared')
STRING_RE = re.compile(r"""(?<![\w])(['"])([^'"\n\\]*[A-Za-z][^'"\n\\]*)\1""")
SKIP_RE = re.compile(r'^(<|#|[A-Za-z_][A-Za-z0-9_./:-]*$)')


def looks_user_facing(text: str) -> bool:
    value = text.strip()
    if len(value) < 3:
        return False
    if SKIP_RE.match(value):
        return False
    if any(token in value for token in ('SELECT ', 'INSERT ', 'UPDATE ', 'DELETE ', 'context=')):
        return False
    has_letters = any(ch.isalpha() for ch in value)
    return has_letters and (' ' in value or value.istitle())


def main() -> int:
    grouped = defaultdict(list)
    for root in ROOTS:
        for path in pathlib.Path(root).rglob('*.py'):
            for lineno, line in enumerate(path.read_text(encoding='utf-8').splitlines(), start=1):
                if '.tr(' in line or " t('" in line or 'default=' in line:
                    continue
                for match in STRING_RE.finditer(line):
                    text = match.group(2)
                    if looks_user_facing(text):
                        grouped[str(path)].append((lineno, text))
    for module, findings in sorted(grouped.items()):
        print(f'\n[{module}]')
        for lineno, text in findings[:40]:
            print(f'  L{lineno}: {text}')
        if len(findings) > 40:
            print(f'  ... {len(findings) - 40} more')
    total = sum(len(v) for v in grouped.values())
    print(f'\nTotal potential untranslated UI strings: {total}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
