from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path
from typing import Any, Dict


MIN_WINDOW_WIDTH = 1200
MIN_WINDOW_HEIGHT = 750


def settings_path() -> Path:
    appdata = os.environ.get('APPDATA')
    if appdata:
        base = Path(appdata) / 'ProcessKMS'
    else:
        base = Path.cwd() / 'ProcessKMS'
    base.mkdir(parents=True, exist_ok=True)
    return base / 'settings.json'


DEFAULT_UI_CONFIG: Dict[str, Any] = {
    'mode': 'light',
    'theme': 'flatly',
    'accent': '#10a37f',
    'high_contrast': False,
    'font_family': 'Segoe UI',
    'base_font_size': 10,
    'heading_scale': 1.15,
    'mono_font_family': 'Consolas',
    'table_font_size': 10,
    'table_header_font_size': 10,
    'table_row_height': 28,
    'table_alt_shading': True,
    'table_gridlines': False,
    'density': 'normal',
    'button_size': 'normal',
    'icon_scale': 'normal',
    'sidebar_width': 240,
    'compact_sidebar': False,
    'restore_last_page': False,
    'restore_window_geometry': True,
}

DEFAULT_SETTINGS: Dict[str, Any] = {
    'ui': deepcopy(DEFAULT_UI_CONFIG),
    'language': 'en',
    'window': {
        'width': 1280,
        'height': 820,
        'x': 50,
        'y': 50,
    },
}


def parse_geometry_string(geometry: str) -> Dict[str, int]:
    """Parse Tk geometry string (e.g. 1280x820+40+40)."""
    value = (geometry or '').strip().lower()
    if not value or 'x' not in value:
        raise ValueError('invalid geometry string')
    size_part, *offset_parts = value.replace('-', '+-').split('+')
    width_str, height_str = size_part.split('x', 1)
    parsed = {
        'width': int(width_str),
        'height': int(height_str),
    }
    if len(offset_parts) >= 2:
        parsed['x'] = int(offset_parts[0])
        parsed['y'] = int(offset_parts[1])
    return parsed


class UIConfigStore:
    def __init__(self, path: Path | None = None):
        self.path = path or settings_path()

    def load(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {}
        if self.path.exists():
            with self.path.open('r', encoding='utf-8') as fh:
                loaded = json.load(fh)
                if isinstance(loaded, dict):
                    data = loaded
        return self.merge_with_defaults(data)

    def save(self, settings: Dict[str, Any]) -> None:
        with self.path.open('w', encoding='utf-8') as fh:
            json.dump(settings, fh, indent=2)

    def merge_with_defaults(self, incoming: Dict[str, Any]) -> Dict[str, Any]:
        merged = deepcopy(DEFAULT_SETTINGS)
        for key, value in incoming.items():
            if key in ('ui', 'window') and isinstance(value, dict):
                merged[key].update(value)
            else:
                merged[key] = value
        # Backward compatibility for legacy flat keys
        for legacy in DEFAULT_UI_CONFIG:
            if legacy in incoming and legacy not in merged['ui']:
                merged['ui'][legacy] = incoming[legacy]
        if 'theme' in incoming:
            merged['ui']['theme'] = incoming['theme']
        if 'mode' in incoming:
            merged['ui']['mode'] = incoming['mode']
        if 'density' in incoming:
            merged['ui']['density'] = incoming['density']
        if 'font_size' in incoming:
            size_map = {'small': 9, 'normal': 10, 'large': 12}
            merged['ui']['base_font_size'] = size_map.get(incoming['font_size'], 10)
        if 'restore_last_page' in incoming:
            merged['ui']['restore_last_page'] = bool(incoming['restore_last_page'])
        return merged


def clamp_ui_config(ui: Dict[str, Any]) -> Dict[str, Any]:
    out = dict(ui)
    out['base_font_size'] = max(9, min(18, int(out.get('base_font_size', 10))))
    out['heading_scale'] = max(1.0, min(1.6, float(out.get('heading_scale', 1.15))))
    out['table_font_size'] = max(8, min(18, int(out.get('table_font_size', 10))))
    out['table_header_font_size'] = max(8, min(20, int(out.get('table_header_font_size', 10))))
    out['table_row_height'] = max(20, min(60, int(out.get('table_row_height', 28))))
    out['sidebar_width'] = max(180, min(320, int(out.get('sidebar_width', 240))))
    if out.get('density') not in ('compact', 'normal', 'comfortable'):
        out['density'] = 'normal'
    if out.get('button_size') not in ('small', 'normal', 'large'):
        out['button_size'] = 'normal'
    if out.get('icon_scale') not in ('small', 'normal', 'large'):
        out['icon_scale'] = 'normal'
    return out


def clamp_window_geometry(
    window: Dict[str, Any],
    screen_w: int,
    screen_h: int,
    min_width: int = MIN_WINDOW_WIDTH,
    min_height: int = MIN_WINDOW_HEIGHT,
) -> Dict[str, int]:
    width = max(min_width, int(window.get('width', min_width)))
    height = max(min_height, int(window.get('height', min_height)))
    width = min(width, max(min_width, screen_w))
    height = min(height, max(min_height, screen_h))

    max_x = max(0, screen_w - width)
    max_y = max(0, screen_h - height)
    x = int(window.get('x', 40))
    y = int(window.get('y', 40))
    x = min(max(0, x), max_x)
    y = min(max(0, y), max_y)
    return {'width': width, 'height': height, 'x': x, 'y': y}
