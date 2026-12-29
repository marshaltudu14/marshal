"""Which of some files a shell command or an inline program writes, moves or removes."""

from __future__ import annotations

import fnmatch
import os
import re
from pathlib import Path

from layout import norm
from programtargets import changes, code_of
from shellpaths import whole_paths
from shellvars import UNKNOWN, expand, variables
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
            under: str = "", inside=None) -> list[Path]:
    """The files the command changes: `removed` when written, moved or deleted; `rewritten` only when
    written, since moving or deleting those is held elsewhere. `under` is a part of a path: a change
    of anything there, new files too, is reported as that part; `inside` says which places count."""
    base, command = cwd or os.getcwd(), whole_paths(command)
    known = {norm(os.path.normpath(str(p))): p for p in [*removed, *rewritten]}
    held = {norm(os.path.normpath(str(p))) for p in removed}
    found: list[Path] = []

    def hit(targets, paths=known, exact=False):
        for target in targets:
            if under and under in target + "/" and Path(under) not in found and (not inside or inside(target)):
                found.append(Path(under))
            for path, real in known.items():
                if path in paths and real not in found and (
                        path == target or ("*" in target and fnmatch.fnmatchcase(path, target) if exact
                                           else _covers(target, path))):
                    found.append(real)

    names = variables(command)
    words_of_all = [w for w in _WORD.findall(command) if "/" in w or "\\" in w or "." in w]
    moved_to = set(_CD.findall(command))  # where the command goes is not what it works on
    everywhere = [_resolved(t, base) for w in words_of_all if w not in moved_to
                  for t in expand(w.split("=")[-1], names, base) if UNKNOWN not in t]

    def places(word, here, any_named=False):
        """Where a word may point. One that says nothing is any file the command names, when `any_named`."""
        out = []
        for text in expand(word, names, here):
            if word == "$":  # the start of a $( ) substitution
                text = UNKNOWN
            if UNKNOWN not in text:
                out.append(_resolved(text, here))
                continue
            pattern = text.replace(UNKNOWN, "*")
            last = pattern.replace("\\", "/").rstrip("/").rsplit("/", 1)[-1]
            if re.sub(r"\*|\?|\[.*?\]", "", last):
                out.append(norm(pattern) if pattern.startswith("*") else _resolved(pattern, here))
            elif any_named:
                out += everywhere
        return out

    here = base
    for text, masked in _segments(command):
        moved = _CD.findall(text)
        if moved:
            to = expand(moved[-1], names, here)
            here = _resolved(to[0] if len(to) == 1 and UNKNOWN not in to[0] else moved[-1], here)
            continue
        for arrow in _REDIRECT.finditer(masked):
            word = _WORD.match(text, arrow.end())
            if word:
                hit(places(word.group(0), here), exact=True)
        if _PROGRAM.search(masked):
            piped = command[:command.find(text)].rstrip().endswith("|")
            written, gone = changes(code_of(text, command, piped), words_of_all)
            hit([p for n in written + gone for p in places(n, here)], exact=True)
            hit([p for n in gone for p in places(n, here)], held)
        words = _WORD.findall(_PREFIX.sub("", text))
        if not words:
            continue
        verb, args = words[0].strip("\"'").replace("\\", "/").split("/")[-1].lower(), words[1:]
        if verb == "git" and args:
            verb = args[0].lower()
            if verb == "clean" and any(re.match(r"-[a-z]*f", a) for a in args):
                hit([p for a in args[1:] if not a.startswith("-") for p in places(a, here, True)]
                    or [norm(here)], held)
                continue
            if verb not in ("rm", "mv", "checkout", "restore"):
                continue
            args = args[1:]
        plain = [a for a in args if not a.startswith("-") and not re.match(r"^\d?>", a)]
        targets = [p for a in plain for p in places(a, here, verb in _REMOVE)]
        if verb in _REMOVE:
            hit(targets, held)
        elif verb in _WRITE or verb in ("checkout", "restore") or (
                verb in ("sed", "perl") and any(re.match(r"-\w*i|--in-place", a) for a in args)):
            hit(targets, exact=True)
        elif verb in _COPY and len(targets) > 1:
            hit([targets[-1]] + [f"{targets[-1]}/{t.rsplit('/', 1)[-1]}" for t in targets[:-1]], exact=True)
        elif verb == "find" and "-delete" in args:
            hit(targets[:1], held)
    return found
