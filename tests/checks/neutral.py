"""Neutral core: the core and the agents name no tool, domain or role; the engine names no role; a skill
names no tool.

A kind whose id or title is one ordinary word (a library, say) is found only where the text means
the kind, so that the word itself stays free. A file's name is not the kind's."""

import json
import re
from pathlib import Path

from . import files, need, read, word

TITLE = "Neutral core"
FILE_NAME = re.compile(r"[\w./-]*[\w-]\.(?:md|py|json|sh|toml|yaml|yml)\b")


def _kind_patterns(kind):
    """(pattern, whether file names are taken out of the line first)."""
    for key in ("id", "title"):
        text = kind.get(key)
        if not text:
            continue
        name = re.escape(text)
        yield re.compile(r"`%s`|\bdomains/%s(?![A-Za-z0-9-])|(?<![A-Za-z0-9-])%s (?:kind|project)s?\b"
                         % (name, name, name), re.I), False
        if re.search(r"[ -]", text):
            yield re.compile(word(text), re.I), True



def run(root):
    root = Path(root)
    need(root, "src/core/router.md")
    tools = []
    for path, _ in files(root, "src/tools", pattern="tool.json"):
        tools += [(re.compile(p), False) for p in json.loads(read(path)).get("forbiddenInCore", [])]
    kinds, every = [], []
    every = []
    for path, _ in files(root, "src/domains", pattern="domain.json"):
        manifest = json.loads(read(path))
        every += _kind_patterns(manifest)
        if manifest.get("signs"):  # a domain a project can be found to be
            kinds += _kind_patterns(manifest)
    roles = [(re.compile(r"(?<![A-Za-z0-9-])%s(?![A-Za-z0-9-])" % re.escape(path.stem)), False)
             for path, _ in files(root, "src/domains", pattern="*.md")
             if path.parent.name == "roles" and "-" in path.stem]
    found = []
    for folders, patterns in ((("src/core", "src/agents"), tools + every + roles), (("src/engine",), roles),
                              (("src/domains/software",), tools + kinds), (("src/library",), tools)):
        for path, name in files(root, *folders):
            for number, line in enumerate(read(path).split("\n"), 1):
                bare = FILE_NAME.sub(" ", line)
                for pattern, without_files in patterns:
                    match = pattern.search(bare if without_files else line)
                    if match:
                        found.append("%s:%d: %s" % (name, number, match.group(0)))
    return found
