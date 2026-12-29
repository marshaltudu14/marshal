"""Every name the engine shows or looks for. The build fills them in."""

import json
from pathlib import Path

PACKAGE = "{{package}}"
COMMAND = "{{command}}"
FOLDER = "{{folder}}"

if PACKAGE.startswith("{" * 2):  # run from a tree the build has not filled: name.json says it
    for _up in Path(__file__).resolve().parents[1:3]:
        if (_up / "name.json").is_file():
            _names = json.loads((_up / "name.json").read_text(encoding="utf-8"))
            PACKAGE, COMMAND = _names["package"], _names["command"]
            FOLDER = "." + PACKAGE
            break

TITLE = PACKAGE.upper()  # the name as it is read; the others are what is typed or on disk
RENEW = f"{PACKAGE}-renew"  # the git alias a person types to renew a run's copy
