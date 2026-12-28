"""New folder: a made-up kind and tool, added to a copy, build with no other change."""

import json
import tempfile
from pathlib import Path

from . import NotThere, manifests, need, use_build
from .generated import copy_package

TITLE = "New folder"
ID = "made-up-zz"
GENERATOR = (
    "def generate(src, names, tool, out_root):\n"
    "    out = out_root / 'dist' / tool['id']\n"
    "    out.mkdir(parents=True)\n"
    "    (out / 'made.txt').write_bytes(names['command'].encode())\n"
    "    return []\n"
)


def _add(root):
    kind = {
        "$schema": "../../../schema/kind.schema.json", "id": ID, "title": "Made-up zz",
        "summary": "A made-up kind.", "signs": [{"file": "*.zz"}], "checked": [], "readers": [],
        "proofs": [], "fallsAway": [], "questions": [], "standards": [],
    }
    same = {"support": "none", "how": "Not at all.", "whenMissing": "Nothing."}
    capabilities = ("read", "edit", "run", "send-agent", "message-agent", "ask-user", "refuse-step",
                    "survive-reset")
    tool = {
        "$schema": "../../../schema/tool.schema.json", "id": ID, "title": "Made-up zz tool",
        "checkedOn": "2000-01-01", "typed": "x",
        "capabilities": {name: same for name in capabilities},
        "enforcement": {"level": "none", "userSees": "x", "hooks": []},
        "outputs": [], "install": "x", "update": "x", "forbiddenInCore": [], "sources": [],
        "notVerified": [],
    }
    for folder, files in (
        (root / "src" / "kinds" / ID, {"kind.json": json.dumps(kind)}),
        (root / "src" / "tools" / ID, {"tool.json": json.dumps(tool), "generate.py": GENERATOR}),
    ):
        folder.mkdir(parents=True)
        for name, content in files.items():
            (folder / name).write_bytes(content.encode("utf-8"))


def run(root):
    root = Path(root)
    need(root, "src/core/router.md")
    use_build(root)
    import build
    from common import BuildError

    with tempfile.TemporaryDirectory() as tmp:
        copy = Path(tmp)
        copy_package(root, copy)
        (copy / "schema").mkdir()
        for path in (root / "schema").glob("*.json"):
            (copy / "schema" / path.name).write_bytes(path.read_bytes())
        _add(copy)
        try:
            report = build.build(copy)
        except BuildError as error:
            return ["the build fails: %s" % str(error).replace(str(copy.resolve()), ".")]
        found = [line for line in manifests.run(copy) if ID in line]
        if not (copy / "dist" / ID / "made.txt").is_file():
            found.append("the made-up tool was not built")
        others = [p for p in (copy / "dist").iterdir() if p.name != ID]
        if not others:
            raise NotThere("no other tool builds yet")
        for other in others:
            if not (other / "kinds" / ID / "kind.json").is_file():
                found.append("dist/%s does not carry the made-up kind" % other.name)
        if report.missing:
            found += [line for line in report.missing if line.startswith(ID)]
        return found
