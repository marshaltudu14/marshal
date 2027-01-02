"""Existing files that a shell command or an inline script rewrites by name."""

import os
import re
from pathlib import Path

from facts import Facts
from programtargets import LITERAL, WRITE_CALL
from shellvars import UNKNOWN, expand, variables
from shellwords import _CD, mask

MANY_FILES = 10  # from here on one same change may be done by a script

_INTERPRETER = re.compile(r"(?:^|[;&|\n(])\s*(?:\w+=\S*\s+)*(?:[\w./-]*/)?(?:python[\d.]*|py|node|ruby)(?:\.exe)?(?=\s|$)([^;&|\n]*)")
_PATHLIKE = re.compile(r"[\w$@()\[\]+./:\\~-]*[\w)\]]\.[A-Za-z]\w{0,5}\b")
_IN_PLACE = re.compile(r"(?:^|[;&|\n(])\s*(?:do\s+|xargs\s+(?:-\S+\s+)*)?(?:sed\s+(?:-\w+\s+)*(?:-\w*i|--in-place)|perl\s+-\w*i"
                       r"|(?:cat|echo|printf)\b[^;&|\n]*?>)|\b(?:Set-Content|Add-Content|Out-File)\b", re.I)


def script_edits(command: str, cwd: str, facts: Facts) -> list[str]:
    """Existing files of this repository that a command rewrites by name.

    A project's own scripts, generators and formatters are not looked into, and a command that finds
    its files by a pattern is taken for a change across many.
    """
    masked = mask(command)
    bases = [cwd or os.getcwd()] + _CD.findall(command)
    texts = []
    for hit in _INTERPRETER.finditer(masked):
        args = command[hit.start(1):hit.end(1)]
        script = next((w for w in re.findall(r"\"[^\"]*\"|'[^']*'|\S+", args)
                       if re.search(r"\.(py|[cm]?js|rb)[\"']?$", w)), "")
        if not script:
            texts.append(command)
            continue
        for path in _places(script.strip("\"'"), bases):
            if os.path.isfile(path) and not facts.in_trees(path) and os.path.getsize(path) < 400_000:
                texts.append(Path(path).read_text(encoding="utf-8", errors="replace"))
                break
    found: dict[str, str] = {}  # one entry per file, however its folder is written

    def add(names, folders):
        for name in names:
            for path in _places(name, folders):
                if os.path.isfile(path) and facts.in_trees(path):
                    found.setdefault(os.path.normcase(os.path.realpath(path)), path)

    for text in dict.fromkeys(texts):
        folders = bases + [d for d in LITERAL.findall(text) if d.endswith("/")][:12]
        for hit in WRITE_CALL.finditer(text):
            target = next(g for g in hit.groups() if g)
            names = LITERAL.findall(target)
            if not names and re.fullmatch(r"\w+", target):
                given = re.findall(rf"(?:\b{target}\s*=(?!=)|\bfor\s+{target}\s+in\b)([^\n]*)", text)
                names = [n for line in given for n in LITERAL.findall(line)]
                names = names or LITERAL.findall(text)
            add(names[:200], folders)
    values = variables(command)
    for hit in _IN_PLACE.finditer(masked):
        end = re.search(r"[;&|\n]", masked[hit.end():])
        stop = hit.end() + end.start() if end else len(command)
        if hit.group(0).endswith(">"):  # a redirect writes the one file after it
            word = re.match(r"[ \t|]*(\"[^\"\n]*\"|'[^'\n]*'|[^\s<>;&|()]+)", command[hit.end():])
            if word:
                add([t for t in expand(word.group(1), values) if UNKNOWN not in t], bases)
            continue
        part = re.split(r"<<-?\s*['\"]?\w+", command[hit.start():stop])[0]
        words = [t for w in re.findall(r"\$\{?\w+\}?[^\s;&|\"']*", part) for t in expand(w, values)]
        unknown = any(t.startswith(UNKNOWN) for t in words)
        add(_PATHLIKE.findall(command if unknown else part) + words, bases)
    return list(found.values())


def editable(path: str) -> bool:
    """Can the editor tools take this file? Not one with a NUL byte, unless its mark says UTF-16."""
    try:
        data = Path(path).read_bytes()
    except OSError:
        return True
    return data.startswith((b"\xff\xfe", b"\xfe\xff")) or b"\0" not in data


def _places(name: str, folders: list[str]) -> list[str]:
    """Where a name in a command may lie, on this computer's own terms."""
    out = []
    for folder in [""] + folders:
        path = ""
        for step in (folders[0], folder, name):
            step = step.strip("\"'")
            if os.name == "nt":
                step = re.sub(r"^/([A-Za-z])/", r"\1:/", step)
            path = os.path.join(path, step)
        path = os.path.normpath(path)
        if path not in out:
            out.append(path)
    return out
