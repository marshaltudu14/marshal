"""Skills: each shipped one has the right shape, is small, carries no program and may be shipped;
a kind names only skills that are there."""

import json
import re
from pathlib import Path

from . import NotThere, files, read, use_build

TITLE = "Skills"
MOST_BYTES = 8192
MOST_DESCRIPTION = 200
TEXT_SUFFIXES = (".md", ".txt")
BARE_TEXT = ("LICENSE", "NOTICE")
ALLOWED = ("Apache-2.0", "MIT", "BSD-2-Clause", "BSD-3-Clause")
# The package's own license, which our skills say; anything else is another's work.
OURS = "Apache-2.0"
ORIGIN = ("source", "commit", "changed")


def metadata(path):
    """The indented lines under 'metadata:' of the front matter."""
    head = re.match(r"---\n(.*?)\n---\n", read(path).replace("\r\n", "\n"), re.S)
    block = re.search(r"^metadata:[ \t]*\n((?:[ \t]+.*\n?)*)", head.group(1), re.M) if head else None
    found = {}
    for line in block.group(1).split("\n") if block else []:
        key, colon, value = line.strip().partition(":")
        if colon:
            found[key] = value.strip().strip("\"'")
    return found


def _listed(text):
    return [item.strip("\"'") for item in re.split(r"[\s,\[\]]+", text) if item.strip("\"'")]


def _one(folder, where, agents, kinds, front_matter):
    skill = folder / "SKILL.md"
    if not skill.is_file():
        return ["%s: no SKILL.md" % where]
    found = []
    size = len(read(skill).replace("\r\n", "\n").encode("utf-8"))
    if size > MOST_BYTES:
        found.append("%s/SKILL.md: %d bytes, the limit is %d" % (where, size, MOST_BYTES))
    fields, _ = front_matter(skill)
    meta = metadata(skill)
    name, description = fields.get("name", ""), fields.get("description", "")
    license = fields.get("license", "")
    if name != folder.name or not re.match(r"^[a-z0-9]+(-[a-z0-9]+)*$", folder.name):
        found.append("%s: the name '%s' is not the folder's name in lower case and hyphens"
                     % (where, name))
    if not description:
        found.append("%s: no description" % where)
    elif len(description) > MOST_DESCRIPTION:
        found.append("%s: the description has %d characters, the limit is %d"
                     % (where, len(description), MOST_DESCRIPTION))
    if not license:
        found.append("%s: no license" % where)

    who = _listed(meta.get("agents", ""))
    if not who:
        found.append("%s: metadata.agents names nobody" % where)
    found += ["%s: there is no agent %s" % (where, a) for a in who if a not in agents and a != "lead"]
    found += ["%s: there is no kind %s" % (where, k) for k in _listed(meta.get("kinds", ""))
              if k not in kinds and k != "*"]

    for path, _ in files(folder, "."):
        inside = path.relative_to(folder).as_posix()
        if not (path.suffix in TEXT_SUFFIXES or path.name in BARE_TEXT) or read(path).startswith("#!"):
            found.append("%s/%s: a skill carries text only, no program" % (where, inside))

    licensed = (folder / "LICENSE.txt").is_file()
    if licensed or (license and license != OURS) or any(key in meta for key in ORIGIN):
        if license not in ALLOWED:
            found.append("%s: the license %s is not one of the allowed %s"
                         % (where, license, ", ".join(ALLOWED)))
        if not licensed:
            found.append("%s: no LICENSE.txt" % where)
        found += ["%s: no metadata.%s" % (where, key) for key in ORIGIN if not meta.get(key)]
        if meta.get("changed") not in (None, "", "yes", "no"):
            found.append("%s: metadata.changed is yes or no" % where)
    return found


def run(root):
    root = Path(root)
    library = root / "src" / "library"
    folders = sorted(p for p in library.iterdir() if p.is_dir()) if library.is_dir() else []
    if not folders:
        raise NotThere("src/library holds no skill")
    use_build(root)
    from common import agent_files, front_matter

    agents = {path.stem for path in agent_files(root / "src")}
    agents |= {path.stem for path in (root / "src" / "domains").glob("*/roles/*.md")}
    kinds = sorted(p.parent for p in (root / "src" / "domains").glob("*/domain.json"))
    found = []
    for folder in folders:
        found += _one(folder, "src/library/" + folder.name, agents, [k.name for k in kinds],
                      front_matter)
    there = {folder.name for folder in folders}
    for kind in kinds:
        try:
            named = json.loads(read(kind / "domain.json")).get("skills", [])
        except ValueError:
            continue  # the manifest check says so
        found += ["src/domains/%s/domain.json: there is no skill %s" % (kind.name, s)
                  for s in named if s not in there]
    return found
