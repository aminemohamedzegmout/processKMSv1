"""Keep v1.1.1 data separate from every earlier installation."""
import os
from pathlib import Path


def profile_dir():
    appdata = os.environ.get('APPDATA') or os.environ.get('LOCALAPPDATA')
    root = Path(appdata) / 'ProcessKMS' if appdata else Path.home() / '.processkms'
    return root / 'v1.1.1'
