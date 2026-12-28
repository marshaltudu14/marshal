"""Neutral core: the core and the agents name no tool and no kind of project."""

import json
import re
from pathlib import Path

from . import files, need, read, word

TITLE = "Neutral core"


def run(root):
    root = Path(root)
    need(root, "src/core/router.md")
    patterns = []
    for path, _ in files(root, "src/tools", pattern="tool.json"):
        patterns += [re.compile(p) for p in json.loads(read(path)).get("forbiddenInCore", [])]
    for path, _ in files(root, "src/kinds", pattern="kind.json"):
        kind = json.loads(read(path))
        patterns += [re.compile(word(kind[key]), re.I) for key in ("id", "title") if kind.get(key)]
    found = []
    for path, name in files(root, "src/core", "src/agents"):
        for number, line in enumerate(read(path).split("\n"), 1):
            for pattern in patterns:
                match = pattern.search(line)
                if match:
                    found.append("%s:%d: %s" % (name, number, match.group(0)))
    return found
