"""Drive the app under Xvfb to screenshot Knowledge Audit help popups.

Run with:
    xvfb-run -a /usr/bin/python3.12 devtools/knowledge_audit_help_screenshots.py [--out DIR --tag TAG --lang en|fr]

Captures: page-level help popup, tab-level popups (4), section-level popups
on the Audit Inputs tab (9 in EN; subset in FR).
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PIL import ImageGrab  # type: ignore


def _settle(app, ticks=8, dt=0.1):
    for _ in range(ticks):
        app.update_idletasks()
        app.update()
        time.sleep(dt)


def _grab(app, path: Path):
    app.update_idletasks()
    app.update()
    x = app.winfo_rootx()
    y = app.winfo_rooty()
    w = app.winfo_width()
    h = app.winfo_height()
    bbox = (x, y, x + w, y + h)
    img = ImageGrab.grab(bbox=bbox)
    img.save(path)
    print(f'[shot] {path}')


def _close_popups(app):
    import tkinter as tk
    try:
        for child in list(app.winfo_children()):
            if isinstance(child, tk.Toplevel):
                child.destroy()
    except Exception:
        pass


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/tmp/knowledge_audit_help')
    parser.add_argument('--tag', default='after')
    parser.add_argument('--lang', default='en')
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    os.environ.setdefault('PROCESSKMS_FAST_BOOT', '1')

    from ui import ProcessKMSApp

    app = ProcessKMSApp()
    app.geometry('1400x900+0+0')
    if args.lang and hasattr(app, 'set_language'):
        try:
            app.set_language(args.lang)
        except Exception:
            try:
                app.localizer.set_language(args.lang)
            except Exception:
                pass
    _settle(app, ticks=6, dt=0.2)

    app.show_page('Knowledge Audit')
    _settle(app, ticks=10, dt=0.15)

    suffix = args.lang

    # 1. Page-level "?" popup
    try:
        app._show_knowledge_audit_help_popup()
        _settle(app, ticks=6, dt=0.15)
        _grab(app, out / f'{args.tag}_{suffix}_01_page.png')
    except Exception as exc:
        print(f'[shot] page popup failed: {exc!r}')
    _close_popups(app)
    _settle(app, ticks=4, dt=0.1)

    # 2. Tab-level help popups
    tab_specs = [
        ('audit_inputs', '02_tab_audit_inputs'),
        ('knowledge_map', '03_tab_knowledge_map'),
        ('risk_register', '04_tab_risk_register'),
        ('questionnaire', '05_tab_questionnaire'),
    ]
    for slug, name in tab_specs:
        try:
            app._show_knowledge_audit_tab_help_popup(slug)
            _settle(app, ticks=6, dt=0.15)
            _grab(app, out / f'{args.tag}_{suffix}_{name}.png')
        except Exception as exc:
            print(f'[shot] tab popup {slug} failed: {exc!r}')
        _close_popups(app)
        _settle(app, ticks=4, dt=0.1)

    # 3. Section-level help popups (on Audit Inputs tab)
    if args.lang == 'en':
        section_specs = [
            ('health_score', '06_sec_health_score'),
            ('filters', '07_sec_filters'),
            ('summary_cards', '08_sec_summary_cards'),
            ('coverage_gaps', '09_sec_coverage_gaps'),
            ('dependency_risk', '10_sec_dependency_risk'),
            ('search_retrieval', '11_sec_search_retrieval'),
            ('governance_quality', '12_sec_governance_quality'),
            ('promoted_feedback', '13_sec_promoted_feedback'),
            ('recommendations', '14_sec_recommendations'),
        ]
    else:
        # FR: at least 3 section-level popups (Health Score, Dependency Risk, Recommendations)
        section_specs = [
            ('health_score', '06_sec_health_score'),
            ('dependency_risk', '07_sec_dependency_risk'),
            ('recommendations', '08_sec_recommendations'),
        ]
    for slug, name in section_specs:
        try:
            app._show_knowledge_audit_section_help_popup(slug)
            _settle(app, ticks=6, dt=0.15)
            _grab(app, out / f'{args.tag}_{suffix}_{name}.png')
        except Exception as exc:
            print(f'[shot] section popup {slug} failed: {exc!r}')
        _close_popups(app)
        _settle(app, ticks=4, dt=0.1)

    app.destroy()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
