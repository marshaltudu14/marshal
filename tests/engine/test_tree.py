"""The steps hold together and carry no word of any one repository (sections 21 and 22 of the old suite)."""

import os
import re
import unittest
from pathlib import Path

from harness import CORE, ROOT, Case

ROUTER = CORE / "router.md"


def linked(path: Path, dead: list) -> set:
    """The files a step points to, by link or by a path under core/."""
    text, out = path.read_text(encoding="utf-8"), set()
    links = [] if "templates" in path.parts else re.findall(r"\]\(([^)\s]+)\)", text)
    named = re.findall(r"`([0-9]{2}-[a-z-]+/[A-Za-z0-9./_-]+\.md)`", text)
    for target, base in [(t, path.parent) for t in links] + [(t, CORE) for t in named]:
        target = target.split("#")[0]
        if not target or "://" in target or "<" in target or "{{" in target:
            continue
        there = Path(os.path.normpath(base / target))
        if there.exists():
            out.add(there)
        else:
            dead.append(f"{path.name} -> {target}")
    return out


class Tree(Case):
    def test_the_steps_hold_together(self):
        files, dead = sorted(CORE.rglob("*.md")), []
        links = {f: linked(f, dead) for f in files}
        pointed = {p for f, out in links.items() for p in out if p != f}
        steps = [f for f in files if re.match(r"\d\d-", f.relative_to(CORE).parts[0])]
        self.ok(not dead, "no dead link", dead[:12])
        alone = [f.name for f in steps if f not in pointed]
        self.ok(not alone, "no step that nothing links to", alone)
        silent = []
        for f in steps:
            if "templates" in f.parts:
                continue
            text = f.read_text(encoding="utf-8")
            if "**Read when" not in text or not re.search(r"^## .*NEXT|^\*\*Back to:?\*\*", text, re.M):
                silent.append(f.name)
        self.ok(not silent, "every step says when it is read and what follows", silent)
        near = set(links[ROUTER])
        for f in list(near):
            near |= links.get(f, set())
        far = [f.name for f in steps if f not in near]
        self.ok(not far, "every step within two steps of the router", far)
        words = len(ROUTER.read_text(encoding="utf-8").split())
        self.ok(words <= 2300, "the router is at most 2300 words", words)
        self.finish()

    def test_no_word_of_one_repository(self):
        """The words come from a project file that lists them; MARSHAL_PROJECT_WORDS names it."""
        named = os.environ.get("MARSHAL_PROJECT_WORDS")
        if not named:
            self.skipTest("MARSHAL_PROJECT_WORDS names no project file")
        text = Path(named).read_text(encoding="utf-8")
        part = re.split(r"(?m)^## Words that must never appear in the workflow.*$", text)
        words = re.findall(r"(?m)^- `(.*)`", part[1].split("\n## ")[0]) if len(part) > 1 else []
        found = []
        for path in (ROOT / "src").rglob("*"):
            if path.suffix in (".md", ".py", ".json", "") and path.is_file():
                body = path.read_text(encoding="utf-8", errors="replace")
                found += [f"{path.name}: {w}" for w in words if re.search(w, body, re.I)]
        self.ok(not found, "no repository word in the package", found[:20])
        self.finish()


if __name__ == "__main__":
    unittest.main()
