"""Text: no broken link, no step that cannot be reached, no file over its limit."""

import json
import re
from pathlib import Path

from . import files, need, read

TITLE = "Text"
LINK = re.compile(r"\]\(([^)\s]+)\)")
# The router's limit counts its source; a tool adds front matter and its own note on top.
BUILT_SKILL_BYTES = 11500
MENTION = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_./-]*\.(?:md|py)\b")


def broken_links(root):
    found = []
    markdown = [p for p in files(root, "src", "docs", pattern="*.md")]
    if (root / "README.md").is_file():
        markdown.append((root / "README.md", "README.md"))
    for path, name in markdown:
        # A template is only ever read as a copy somewhere else, so its links are relative to there.
        if name.endswith(".template.md"):
            continue
        prose = re.sub(r"```.*?```", "", read(path), flags=re.S)
        for target in LINK.findall(prose):
            if re.match(r"[a-z]+:|#|\$|\{", target):
                continue
            if not (path.parent / target.split("#")[0]).exists():
                found.append("%s: broken link to %s" % (name, target))
    return found


def unreached(core):
    """Files of the core that no chain of mentions from the router leads to."""
    every = {p.resolve() for p, _ in files(core, ".", pattern="*.md")}
    every |= {p.resolve() for p, _ in files(core, ".", pattern="*.py")}
    # The README is the map of the tree: it names everything, so it leads nowhere by itself.
    readme = (core / "README.md").resolve()
    seen = set()
    left = [(core / "router.md").resolve()]
    while left:
        path = left.pop()
        if path in seen:
            continue
        seen.add(path)
        if path == readme or path.suffix != ".md":
            continue
        for mention in MENTION.findall(read(path)):
            for base in (path.parent, core):
                target = (base / mention).resolve()
                if target in every:
                    left.append(target)
    return sorted(every - seen - {readme})


def over_limit(core):
    found = []
    limits = json.loads(read(core / "limits.json"))
    sizes = limits["files"]
    own = {"router.md": sizes["router"], "RESUME.md": sizes["carryOnStep"]}
    for path, name in files(core, ".", pattern="*.md"):
        if name == "README.md":
            continue
        content = read(path).replace("\r\n", "\n")
        size = len(content.encode("utf-8"))
        most = own.get(name, sizes["stepFile"])
        if size > most:
            found.append("src/core/%s: %d bytes, the limit is %d" % (name, size, most))
        words = len(content.split())
        if words > limits["stepFileWords"]:
            found.append("src/core/%s: %d words, the limit is %d"
                         % (name, words, limits["stepFileWords"]))
    return found


def built_skills_over_limit(root):
    found = []
    for path, name in files(root, "dist", pattern="SKILL.md"):
        size = len(read(path).replace("\r\n", "\n").encode("utf-8"))
        if size > BUILT_SKILL_BYTES:
            found.append("%s: %d bytes, the limit is %d" % (name, size, BUILT_SKILL_BYTES))
    return found


def run(root):
    root = Path(root).resolve()
    found = broken_links(root)
    core = root / "src" / "core"
    if found and not (core / "router.md").is_file():
        return found
    need(root, "src/core/router.md")
    need(root, "src/core/limits.json")
    found += ["%s: no step leads to it" % p.relative_to(root).as_posix() for p in unreached(core)]
    return found + over_limit(core) + built_skills_over_limit(root)
