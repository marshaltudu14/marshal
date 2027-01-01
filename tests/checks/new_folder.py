"""New folder: a made-up kind (a made-up domain with its role, a skill) and tool, added to a copy, build with
no other change."""

import json
import tempfile
from pathlib import Path

from . import NotThere, manifests, need, skills, use_build
from .generated import copy_package

TITLE = "New folder"
ID = "made-up-zz"
OWN_ID = "made-up-zz-screen"
SURFACE = {"id": "made-up-zz", "label": "Made-up screen", "walk": "Looked at where it runs."}
GENERATOR = (
    "def generate(src, names, tool, out_root):\n"
    "    out = out_root / 'dist' / tool['id']\n"
    "    out.mkdir(parents=True)\n"
    "    (out / 'made.txt').write_bytes(names['command'].encode())\n"
    "    return []\n"
)


SKILL_ID = "made-up-zz-skill"
ROLE_ID = "made-up-zz-planner"
ROLE = ("---\nname: %s\ndescription: Made up. Not test-engineer.\nrole: other\ntier: default\n"
        "title: made-up planner\nstage: plan\n---\n\nMade up.\n" % ROLE_ID)
DOMAIN = {"$schema": "../../../schema/domain.schema.json", "id": ID, "title": "Made-up zz domain",
          "applies": "Made up.", "team": [{"agent": ROLE_ID, "step": "3", "when": "Made up."}], "readers": []}
SKILL = ("---\nname: %s\ndescription: Made up.\nlicense: Apache-2.0\nmetadata:\n"
         "  agents: %s\n---\n\nMade up.\n" % (SKILL_ID, ROLE_ID))


def made_up_kinds():
    """One kind with no screen, and one with a surface no other kind has."""
    return [{
        "$schema": "../../../schema/kind.schema.json", "id": name, "title": "Made-up " + name,
        "summary": "A made-up kind.", "signs": [{"file": "*.zz"}], "checked": [], "readers": [],
        "proofs": [], "surfaces": surfaces, "fallsAway": [], "questions": [], "standards": [],
        "skills": [SKILL_ID],
    } for name, surfaces in ((ID, []), (OWN_ID, [SURFACE]))]


def _add(root):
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
    folders = [(root / "src" / "kinds" / kind["id"], {"kind.json": json.dumps(kind)})
               for kind in made_up_kinds()]
    folders.append((root / "src" / "domains" / ID, {"domain.json": json.dumps(DOMAIN)}))
    folders.append((root / "src" / "domains" / ID / "roles", {ROLE_ID + ".md": ROLE}))
    folders.append((root / "src" / "library" / SKILL_ID, {"SKILL.md": SKILL}))
    folders.append((root / "src" / "tools" / ID,
                    {"tool.json": json.dumps(tool), "generate.py": GENERATOR}))
    for folder, files in folders:
        folder.mkdir(parents=True, exist_ok=True)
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
        found = [line for line in manifests.run(copy) + skills.run(copy) if ID in line]
        if not (copy / "dist" / ID / "made.txt").is_file():
            found.append("the made-up tool was not built")
        others = [p for p in (copy / "dist").iterdir() if p.name != ID]
        if not others:
            raise NotThere("no other tool builds yet")
        for other in others:
            for kind in (ID, OWN_ID):
                if not (other / "kinds" / kind / "kind.json").is_file():
                    found.append("dist/%s does not carry the made-up kind %s" % (other.name, kind))
            if not (other / "library" / SKILL_ID / "SKILL.md").is_file():
                found.append("dist/%s does not carry the made-up skill" % other.name)
            if not (other / "domains" / ID / "roles" / (ROLE_ID + ".md")).is_file():
                found.append("dist/%s does not carry the made-up domain's role" % other.name)
            if (other / "agents" / (ROLE_ID + ".md")).exists():
                found.append("dist/%s registers a domain's role as an agent" % other.name)
        if report.missing:
            found += [line for line in report.missing if line.startswith(ID)]
        return found
