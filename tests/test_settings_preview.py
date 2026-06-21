from ui_infra.preview import preview_palette_for_ui


def test_preview_palette_tracks_mode_and_accent():
    light = preview_palette_for_ui({'mode': 'light', 'accent': '#0d6efd', 'high_contrast': False})
    dark = preview_palette_for_ui({'mode': 'dark', 'accent': '#10a37f', 'high_contrast': True})

    assert light['bg'] == '#ffffff'
    assert light['accent'] == '#0d6efd'
    assert dark['bg'] == '#0f1318'
    assert dark['accent'] == '#10a37f'
    assert dark['muted'] != light['muted']


def test_preview_palette_high_contrast_changes_panel_tone():
    normal = preview_palette_for_ui({'mode': 'light', 'high_contrast': False})
    high = preview_palette_for_ui({'mode': 'light', 'high_contrast': True})
    assert normal['panel'] != high['panel']
