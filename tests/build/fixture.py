"""A small made-up package tree, built in a temporary folder."""

import json
import shutil
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src" / "build"))

NAMES = {
    "package": "demo",
    "displayName": "Demo Team",
    "command": "demo",
    "commandDescription": "Does the demo work.",
}

ROUTER = """---
id: router
argument-hint: "<what you want>"
---

# Router

Type `{{command}}`. Facts are in `{{folder}}/project.md`.

Open [the first step](05-stages/first.md).
"""


def agent(name, title, stage, tier="default", role="other"):
    return (
        "---\n"
        'name: "%s"\n'
        'description: "Send for %s work of {{package}}."\n'
        "role: %s\n"
        "tier: %s\n"
        "title: %s\n"
        "stage: %s\n"
        "---\n\n"
        "You do %s work.\n" % (name, name, role, tier, title, stage, name)
    )


def write(root, rel, text):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def read(root, rel):
    return (Path(root) / rel).read_text(encoding="utf-8")


def snapshot(root):
    root = Path(root)
    return {
        p.relative_to(root).as_posix(): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and "__pycache__" not in p.parts
    }


def make_package(case, names=NAMES):
    """Make a source tree with the real build and tool folders and made-up parts."""
    tmp = tempfile.TemporaryDirectory()
    case.addCleanup(tmp.cleanup)
    root = Path(tmp.name)
    ignore = shutil.ignore_patterns("__pycache__")
    shutil.copytree(REPO / "src" / "build", root / "src" / "build", ignore=ignore)
    shutil.copytree(REPO / "src" / "tools" / "claude-code", root / "src" / "tools" / "claude-code",
                    ignore=ignore)
    write(root, "name.json", json.dumps(names))
    write(root, "LICENSE", "made-up license\n")
    write(root, "NOTICE", "made-up notice\n")
    write(root, "src/core/router.md", ROUTER)
    write(root, "src/core/05-stages/first.md", "# First\r\n\r\nUse `{{package}}`.\r\n")
    write(root, "src/domains/toy/domain.json", '{"id": "toy"}\n')
    write(root, "src/engine/launch", "#!/bin/sh\necho {{package}}\n")
    write(root, "src/engine/__pycache__/x.pyc", "junk")
    write(root, "src/agents/README.md", "# Agents\n")
    write(root, "src/agents/maker.md", agent("maker", "maker", "develop"))
    write(root, "src/agents/judge.md", agent("judge", "judge", "review", "strong"))
    write(
        root,
        "README.md",
        "# Top\n\n<!-- team table: generated from src/agents, do not edit -->\nold\n"
        "<!-- end of team table -->\n\nTail\n",
    )
    return root
