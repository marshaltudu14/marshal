"""A short mark of the code a branch would ship."""

from __future__ import annotations

import fnmatch
import functools
import hashlib
import os
import re
import subprocess
from pathlib import Path

import keptdiff
from names import FOLDER
from project import base_ref, values
from repo import git

DOC_SUFFIXES = (".md", ".mdx", ".rst", ".adoc", ".txt", ".pdf",
                ".png", ".jpg", ".jpeg", ".gif", ".webp")
CODE_TXT = re.compile(r"(requirements[^/]*|CMakeLists)\.txt$", re.I)


def is_document(path: str, extra: list[str]) -> bool:
    """A file whose change ships no code; `extra` are the project's document paths."""
    plain = path.lower().endswith(DOC_SUFFIXES) and not CODE_TXT.search(path)
    return plain or any(path.startswith(e.rstrip("*")) for e in extra)


def document_paths() -> list[str]:
    return values("Document paths") + [FOLDER + "/"]


def matching(globs: list[str]):
    """`fnmatch` against any of these patterns, for a path already through `os.path.normcase`.

    One compiled test: every unit asks about every file, too often for one `fnmatch` call each.
    """
    one = re.compile("|".join(fnmatch.translate(os.path.normcase(g)) for g in globs))
    return lambda path: one.match(path) is not None


def code_state(ref: str, only: list[str] | None = None,
               seen: list[str] | None = None) -> str | None:
    """A short mark of the code a branch would ship; "" when it changes documents only.

    `only` keeps the files of one unit (path patterns); `seen` collects the code files. It is taken
    from the lines the branch adds and removes against its merge base, so merging the base without a
    conflict leaves it as it was, and any later code change, a conflict resolution included, gives
    another mark.
    """
    files = code_changes(str(Path.cwd()), ref)
    if files is None:
        return None
    mark, found = hashlib.sha256(), False
    held = matching(only) if only else None
    for path, folded, lines in files:
        if seen is not None:
            seen.append(path)
        if not held or held(folded):
            found = True
            mark.update(lines)
    return mark.hexdigest()[:12] if found else ""


@functools.lru_cache(maxsize=None)  # every unit asks, and git is slow on a large branch; main() clears it
def code_changes(cwd: str, ref: str) -> list[tuple[str, str, bytearray]] | None:
    """(path, its normcase, the part of the mark it gives) of each code file the branch changes."""
    base = base_ref()
    fork = git("merge-base", base, ref) if base else None
    tip = git("rev-parse", "--verify", "--quiet", ref + "^{commit}") if fork else None
    if not tip:
        return None
    extra = document_paths()
    key = "\n".join([fork, tip, CODE_TXT.pattern, *DOC_SUFFIXES, "", *extra])
    kept = keptdiff.load(key)
    if kept is not None:
        return kept
    out = subprocess.run(
        ["git", "-c", "core.quotepath=false", "diff", "--no-color", "--no-ext-diff",
         "--no-renames", "--full-index", "-U0", fork, tip],
        capture_output=True, check=False)
    if out.returncode != 0:
        return None
    files, counting, in_hunk, binary, part = [], False, False, b"", bytearray()
    for line in out.stdout.split(b"\n"):
        if line.startswith(b"diff --git "):
            path = line.decode("utf-8", "replace").rsplit(" b/", 1)[-1]
            counting, in_hunk = not is_document(path, extra), False
            if counting:
                part = bytearray(line)
                files.append((path, os.path.normcase(path), part))
        elif not counting:
            continue
        elif line.startswith(b"@@"):
            in_hunk = True
        elif line.startswith(b"index "):
            binary = line.split()[1].split(b"..")[-1]
        elif line.startswith(b"Binary files"):
            part += binary
        elif line.startswith((b"new file", b"deleted file", b"new mode", b"old mode")):
            part += line
        elif in_hunk and line[:1] in (b"+", b"-"):
            part += line.rstrip(b"\r") + b"\n"
    keptdiff.save(key, files)
    return files
