"""Regression checks for display translations and rebuilding the desktop."""
import os
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import pytest

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from ui_infra.interaction_messages import action_unavailable_text
from ui_infra.localization import Localizer


@pytest.mark.parametrize('action', ['approve_publish', 'request_changes'])
def test_french_policy_warning_describes_status(action):
    tr = Localizer('fr').tr
    message = action_unavailable_text(
        tr('governance.action.' + action),
        f'Action {action} is not allowed in status Published.', tr,
    )
    assert 'Le statut actuel est « Publié ».' in message
    assert 'Published' not in message and action not in message


@pytest.mark.skipif(sys.platform.startswith('linux') and not os.environ.get('DISPLAY'),
                    reason='Tk display required')
def test_language_rebuild_preserves_options_and_query(tmp_path):
    result = subprocess.run(
        [sys.executable, __file__, str(tmp_path)], cwd=Path(__file__).resolve().parents[1],
        env=dict(os.environ, HOME=str(tmp_path), APPDATA=str(tmp_path), LOCALAPPDATA=str(tmp_path)),
        text=True, capture_output=True, timeout=80,
    )
    assert result.returncode == 0, result.stdout[-1500:] + result.stderr[-1500:]


def exercise(path):
    import secrets
    from tkinter import messagebox, simpledialog
    from scripts.scenario_seed import seed_framework_scenarios
    import database as db
    from ui import ProcessKMSApp

    seed = seed_framework_scenarios(str(path / 'fixture.db'))
    aid = seed['adrs']['a1_draft']
    before = db.get_knowledge_asset(aid)
    errors = []
    with patch.object(simpledialog, 'askstring', return_value=secrets.token_urlsafe(24)), \
            patch.object(messagebox, 'showwarning') as warning:
        app = ProcessKMSApp()
        app.report_callback_exception = lambda _, error, tb: errors.append(error)
        try:
            def check_controls(lang):
                app.show_page('Knowledge Assets')
                app.update()
                app.open_knowledge_asset(aid)
                app.update()
                for combo in (app.ka_process_cb, app.ka_owner_cb, app.ka_validator_cb,
                              app.ka_access_group_cb, app.ka_process_filter_cb):
                    assert len(combo['values']) > 1 and combo.get() in combo['values']
                assert app.ka_type_create_cb.get() == ('Fiche de décision' if lang == 'fr' else 'Decision Record')
                current = app._asset_payload_from_form()
                for key in ('asset_type', 'classification', 'process_id', 'owner_actor_id',
                            'validator_actor_id', 'access_group_id'):
                    assert current[key] == before[key]
                app.ka_process_filter_cb.current(1)
                assert app.ka_process_filter_var.get() == app.ka_process_filter_cb.get()
                app.ka_process_filter_cb.current(0)
                assert app.ka_process_filter_var.get() == 'All'

            check_controls('en')
            app.show_page('Search')
            app.update()
            app.q_var.set('text awaiting submission')
            app._type_filter_combo.current(list(app._type_filter_combo['values']).index('Checklists'))
            app._status_filter_combo.current(list(app._status_filter_combo['values']).index('Published'))
            for lang, kind, status in [('fr', 'Listes de contrôle', 'Publié'), ('en', 'Checklists', 'Published')]:
                # The Settings session rebuilds both pages while neither is active.
                app.show_admin('Settings')
                app.update()
                app.set_language(lang)
                app.update()
                check_controls(lang)
                app.show_page('Search')
                app.update()
                assert app.search_entry.get() == 'text awaiting submission'
                assert app._type_filter_combo.get() == kind and app._status_filter_combo.get() == status
            assert db.get_knowledge_asset(aid) == before
            warning.assert_not_called()
            assert not errors, errors
        finally:
            app.destroy()


if __name__ == '__main__':
    exercise(Path(sys.argv[1]))
