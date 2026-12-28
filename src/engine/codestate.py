"""A short mark of the code a branch would ship."""

from __future__ import annotations

import fnmatch
import hashlib
import re
import subprocess

from names import FOLDER
from project import base_ref, values
from repo import git

DOC_SUFFIXES = (".md", ".mdx", ".rst", ".adoc", ".txt", ".pdf",
                ".png", ".jpg", ".jpeg", ".gif", ".webp")
CODE_TXT = re.compile(r"(requirements[^/]*|CMakeLists)\.txt$", re.I)


def code_state(ref: str, only: list[str] | None = None,
               seen: list[str] | None = None) -> str | None:
    """A short mark of the code a branch would ship; "" when it changes documents only.

    `only` keeps the files of one unit (path patterns); `seen` collects the code files. It is taken
    from the lines the branch adds and removes against its merge base, so merging the base without a
    conflict leaves it as it was, and any later code change, a conflict resolution included, gives
    another mark.
    """
    base = base_ref()
    fork = git("merge-base", base, ref) if base else None
    if not fork:
        return None
    out = subprocess.run(
        ["git", "-c", "core.quotepath=false", "diff", "--no-color", "--no-ext-diff",
         "--no-renames", "--full-index", "-U0", fork, ref],
        capture_output=True, check=False)
    if out.returncode != 0:
        return None
    extra = values("Document paths") + [FOLDER + "/"]
    mark, counting, found, in_hunk, binary = hashlib.sha256(), False, False, False, b""
    for line in out.stdout.split(b"\n"):
        if line.startswith(b"diff --git "):
            path = line.decode("utf-8", "replace").rsplit(" b/", 1)[-1]
            is_doc = (path.lower().endswith(DOC_SUFFIXES) and not CODE_TXT.search(path)) \
                or any(path.startswith(e.rstrip("*")) for e in extra)
            counting, in_hunk = not is_doc, False
            if counting and seen is not None:
                seen.append(path)
            if counting and only:
                counting = any(fnmatch.fnmatch(path, g) for g in only)
            if counting:
                found = True
                mark.update(line)
        elif not counting:
            continue
        elif line.startswith(b"@@"):
            in_hunk = True
        elif line.startswith(b"index "):
            binary = line.split()[1].split(b"..")[-1]
        elif line.startswith(b"Binary files"):
            mark.update(binary)
        elif line.startswith((b"new file", b"deleted file", b"new mode", b"old mode")):
            mark.update(line)
        elif in_hunk and line[:1] in (b"+", b"-"):
            mark.update(line.rstrip(b"\r") + b"\n")
    return mark.hexdigest()[:12] if found else ""
