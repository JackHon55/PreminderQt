import json
import os
import sys
from pathlib import Path

APP_NAME = "Preminder"

USER_DATA_DIR = Path.home() / "AppData" / "Local" / APP_NAME
USER_DATA_DIR.mkdir(parents=True, exist_ok=True)

TOKEN_FILE = USER_DATA_DIR / "token.json"
PREMINDER_FILE = USER_DATA_DIR / "preminder.json"

if not TOKEN_FILE.exists():
    with open(TOKEN_FILE, "w") as f:
        json.dump({}, f)

if not PREMINDER_FILE.exists():
    with open(PREMINDER_FILE, "w") as f:
        json.dump({}, f)

def resource_path(relative_path):
    """ Get absolute path to resource """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)