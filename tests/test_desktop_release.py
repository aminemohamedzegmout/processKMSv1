"""Run the real Tk application in isolated processes with real modal prompts."""
import os
from pathlib import Path
import subprocess
import sys

import pytest


@pytest.mark.skipif(sys.platform.startswith('linux') and not os.environ.get('DISPLAY'),
                    reason='Tk display required')
def test_startup_password_restart_and_actor_switch(tmp_path):
    secret_path = tmp_path / 'runtime-temporary-key'
    env = dict(os.environ, HOME=str(tmp_path), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path))
    for mode in ('setup','restart'):
        result = subprocess.run([sys.executable, __file__, mode, str(secret_path)],
                                env=env, capture_output=True, text=True, timeout=55,
                                cwd=Path(__file__).resolve().parents[1])
        assert result.returncode == 0, result.stdout[-2000:]+result.stderr[-2000:]
        assert 'Verification completed' in result.stdout


def drive(mode, path):
    import secrets
    import tkinter as tk
    from tkinter import simpledialog
    from unittest.mock import patch
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from ui import ProcessKMSApp
    import database as db
    from data import identity
    from ui_infra.sign_in import AccountPicker

    if mode == 'setup':
        path.write_text(secrets.token_urlsafe(20))
    secret = path.read_text()
    original = simpledialog.Dialog.__init__
    prompts = []

    def automate(dialog, parent, *args, **kw):
        def fill():
            if not dialog.winfo_exists():
                return
            if isinstance(dialog, AccountPicker):
                dialog.choice.current(0)
                prompts.append('choose')
            else:
                assert dialog.entry.cget('show') == '*'
                dialog.entry.insert(0, secret)
                prompts.append('password')
            dialog.ok()
        parent.after(180, fill)
        original(dialog, parent, *args, **kw)

    with patch.object(simpledialog.Dialog, '__init__', automate):
        app = ProcessKMSApp()
        app.update()
        try:
            assert app._current_user_role() == 'Admin'
            assert prompts == (['password','password'] if mode=='setup' else ['choose','password'])
            if mode == 'setup':
                reader = db.insert_employee('Reader', '', '', '', 'Viewer')
                identity.set_password(db.get_connection(), reader, secret, requester=app.current_user_actor_id)
            else:
                app.current_user_cb.current(1)
                app.current_user_cb.event_generate('<<ComboboxSelected>>')
                app.update()
                assert app._current_user_role() == 'Viewer'
                assert prompts[-1] == 'password' and len(prompts)==3
                assert not app.can_role_access_page(app._current_user_role(),'Administration')
            print('Verification completed')
        finally:
            app.destroy()


if __name__=='__main__':
    drive(sys.argv[1], Path(sys.argv[2]))
