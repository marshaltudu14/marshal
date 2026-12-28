"""Which of some files a shell command or an inline program writes, moves or removes."""

from __future__ import annotations

import fnmatch
import os
import re
from pathlib import Path

from layout import norm
from shellwords import _CD, mask

_REMOVE = ("rm", "rmdir", "rd", "del", "erase", "unlink", "shred", "remove-item", "ri", "mv", "move", "ren",
           "rename", "move-item", "mi", "rename-item")
_WRITE = ("tee", "truncate", "set-content", "add-content", "out-file", "clear-content")
_COPY = ("cp", "copy", "copy-item", "cpi", "install", "rsync")
_PREFIX = re.compile(r"^\s*(?:(?:do|then|else|sudo|command|xargs|env)\s+|-\S+\s+(?=rm|mv)|\w+=\S*\s+)*")
_WORD = re.compile(r"\"[^\"]*\"|'[^']*'|[^\s<>;&|()]+")
_REDIRECT = re.compile(r"(?<![-=])>{1,2}\|?\s*")
_PROGRAM = re.compile(r"(?:^|[;&|\n(])\s*(?:\w+=\S*\s+)*(?:[\w./-]*/)?(?:python[\d.]*|py|node|ruby|perl|pwsh|"
                      r"powershell)(?:\.exe)?(?=\s|$)")
_CHANGES = re.compile(r"open\([^)\n]*['\"][rwab+]*[wa+][rwab+]*['\"]|write_text|write_bytes|writeFile|"
                      r"appendFile|WriteAllText|unlink|rmtree|rmdir|rmSync|renameSync|os\.remove|os\.rename|"
                      r"os\.replace|shutil\.move|\.rename\(")


def _resolved(word: str, base: str) -> str:
    word = word.strip("\"'")
    if os.name == "nt":
        word = re.sub(r"^/([A-Za-z])/", r"\1:/", word)
    return norm(os.path.normpath(os.path.join(base, word)))


def _covers(target: str, path: str) -> bool:
    """Is `path` the target, inside it, or matched by its pattern?"""
    if path == target or path.startswith(target.rstrip("/") + "/"):
        return True
    if not re.search(r"[*?\[]", target):
        return False
    parts = path.split("/")
    return any(fnmatch.fnmatchcase("/".join(parts[:n]), target) for n in range(len(parts), 0, -1))


def _segments(command: str):
    """(text, its masked form, the directory it runs in) of each plain command."""
    masked, start = mask(command), 0
    for cut in [*re.finditer(r"&&|\|\||[;&|\n(){}]", masked), None]:
        end = cut.start() if cut else len(command)
        yield command[start:end], masked[start:end]
        start = cut.end() if cut else end


def changed(command: str, cwd: str, removed: list[Path], rewritten: list[Path],
            under: str = "") -> list[Path]:
    """The files the command changes: `removed` when written, moved or deleted; `rewritten` only when
    written, since moving or deleting those is held elsewhere. `under` is a part of a path: a change
    of anything there, new files too, is reported as that part."""
    base = cwd or os.getcwd()
    known = {norm(os.path.normpath(str(p))): p for p in [*removed, *rewritten]}
    held = {norm(os.path.normpath(str(p))) for p in removed}
    found: list[Path] = []

    def hit(targets, paths=known, exact=False):
        for target in targets:
            if under and under in target + "/" and Path(under) not in found:
                found.append(Path(under))
            for path, real in known.items():
                if path in paths and (path == target or not exact and _covers(target, path)) and real not in found:
                    found.append(real)

    words_of_all = [w for w in _WORD.findall(command) if "/" in w or "\\" in w or "." in w]
    everywhere = [_resolved(w.split("=")[-1], base) for w in words_of_all]
    here = base
    for text, masked in _segments(command):
        moved = _CD.findall(text)
        if moved:
            here = _resolved(moved[-1], here)
            continue
        for arrow in _REDIRECT.finditer(masked):
            word = _WORD.match(text, arrow.end())
            if word:
                hit(everywhere if "$" in word.group(0) else [_resolved(word.group(0), here)],
                    exact="$" not in word.group(0))
        words = _WORD.findall(_PREFIX.sub("", text))
        if not words:
            continue
        verb, args = words[0].strip("\"'").replace("\\", "/").split("/")[-1].lower(), words[1:]
        if verb == "git" and args:
            verb = args[0].lower()
            if verb == "clean" and any(re.match(r"-[a-z]*f", a) for a in args):
                hit([_resolved(a, here) for a in args[1:] if not a.startswith("-")] or [norm(here)], held)
                continue
            if verb not in ("rm", "mv", "checkout", "restore"):
                continue
            args = args[1:]
        plain = [a for a in args if not a.startswith("-") and not re.match(r"^\d?>", a)]
        targets = [_resolved(a, here) for a in plain]
        if any("$" in a for a in plain) and verb in _REMOVE + _WRITE + _COPY:
            targets += everywhere
        if verb in _REMOVE:
            hit(targets, held)
        elif verb in _WRITE or verb in ("checkout", "restore") or (
                verb in ("sed", "perl") and any(re.match(r"-\w*i|--in-place", a) for a in args)):
            hit(targets, exact=True)
        elif verb in _COPY and len(targets) > 1:
            hit([targets[-1]] + [f"{targets[-1]}/{t.rsplit('/', 1)[-1]}" for t in targets[:-1]], exact=True)
        elif verb == "find" and "-delete" in args:
            hit(targets[:1], held)

    if _PROGRAM.search(mask(command)) and _CHANGES.search(command):
        named = re.findall(r"'([^'\n]{2,300})'", command) + re.findall(r'"([^"\n]{2,300})"', command) + words_of_all
        hit([_resolved(n, base) for n in named if "/" in n or "\\" in n or n.endswith(".md")])
    return found
