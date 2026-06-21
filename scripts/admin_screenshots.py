#!/usr/bin/env python3
"""Launch the app, switch through Admin tabs, capture screenshots."""
import os
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

OUT_DIR = os.path.join(SCRIPT_DIR, 'docs', 'admin_screenshots')
os.makedirs(OUT_DIR, exist_ok=True)


def _grab(window, path):
    window.update_idletasks()
    window.update()
    x = window.winfo_rootx()
    y = window.winfo_rooty()
    w = window.winfo_width()
    h = window.winfo_height()
    try:
        import pyscreenshot as ImageGrab
    except Exception:
        from PIL import ImageGrab
    img = ImageGrab.grab(bbox=(x, y, x + w, y + h))
    img.save(path)
    print(f'wrote {path} ({w}x{h})')


def main():
    from ui import ProcessKMSApp
    app = ProcessKMSApp()
    app.geometry('1400x900')
    app.update_idletasks()
    app.update()

    tabs = ['Audit Log', 'Disposal Register', 'Security', 'Settings', 'Employees']
    for name in tabs:
        try:
            app.show_admin(name)
        except Exception as e:
            print(f'show_admin({name!r}) failed: {e}')
            continue
        # Drain event queue / let widgets settle.
        for _ in range(5):
            app.update_idletasks()
            app.update()
            time.sleep(0.05)
        slug = name.lower().replace(' ', '_')
        _grab(app, os.path.join(OUT_DIR, f'admin_{slug}.png'))

    app.destroy()


if __name__ == '__main__':
    main()
