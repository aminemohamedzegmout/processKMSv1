#!/usr/bin/env python3
import os
import sys

# Ensure the project root is on sys.path so imports work correctly
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

# Launch the Tkinter UI
from ui import ProcessKMSApp

if __name__ == '__main__':
    ProcessKMSApp().mainloop()
