"""Verify native selection once queued Tk selection events have settled."""
import os
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.mark.skipif(sys.platform.startswith('linux') and not os.environ.get('DISPLAY'),
                    reason='Tk display required')
def test_active_record_after_impact_navigation_and_clone(tmp_path):
    env = dict(os.environ, HOME=str(tmp_path), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    run = subprocess.run([sys.executable, __file__], cwd=Path(__file__).resolve().parents[1],
                         env=env, text=True, capture_output=True, timeout=80)
    assert run.returncode == 0, run.stdout[-1200:] + run.stderr[-1600:]
    assert 'Selection verified' in run.stdout


def drive():
    import secrets
    import tkinter as tk
    from tkinter import simpledialog, ttk
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    import database as db
    from ui import ProcessKMSApp
    from ui_components.process_impact_dialog import open_impact_reviews
    from data.process_impact import list_impact_reviews

    key = secrets.token_urlsafe(18)
    simpledialog.askstring = lambda *a, **k: key
    app = ProcessKMSApp()
    errors = []
    app.report_callback_exception = lambda typ, exc, tb: errors.append(str(exc))
    def pump():
        app.update_idletasks()
        app.update()
        app.update_idletasks()
        app.update()
    def find(w, kind):
        for child in w.winfo_children():
            if isinstance(child, kind):
                yield child
            yield from find(child,kind)
    try:
        pump()
        admin = app.current_user_actor_id
        args = dict(actor_id=admin, status='Published', owner_actor_id=admin,
                    validator_actor_id=admin, effective_date='2026-02-01',
                    next_review_date='2027-02-01', review_frequency_months=12)
        proc = db.insert_process('Payments', '', **args)
        target = db.insert_knowledge_asset('Signatures', asset_type='CHECKLIST', process_id=proc, **args)
        previous = db.insert_knowledge_asset('Unrelated', asset_type='KA', **args)
        db.update_process_status(proc, 'Retired', actor_id=admin)
        app.geometry('1280x820')
        app.show_page('Knowledge Assets')
        pump()
        app.open_knowledge_asset(previous)
        pump()
        assert app.current_asset_id == previous
        review, = list_impact_reviews(admin)
        panel = open_impact_reviews(app)
        pump()
        tree = next(find(panel,ttk.Treeview))
        tree.selection_set(str(review['id']))
        pump()
        next(b for b in find(panel,ttk.Button) if b.cget('text') == app.tr('impact.open')).invoke()
        pump()
        assert app.current_asset_id == target and app.ka_tv.selection() == (str(target),)
        assert app.ka_title_var.get() == 'Signatures'
        assert all(w.winfo_ismapped() and w.winfo_width() > 100 for w in app.ka_text_widgets.values())
        app.ka_status_var.set('Published')
        pump()
        app.ka_btn_version.invoke()
        pump()
        new = db.get_connection().execute(
            'SELECT id FROM knowledge_assets WHERE supersedes_asset_id=?', (target,)).fetchone()[0]
        assert app.current_asset_id == new and app.ka_tv.selection() == (str(new),)
        assert not errors, errors
        print('Selection verified')
    finally:
        app.destroy()


if __name__ == '__main__':
    drive()
