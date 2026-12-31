"""Existing files that a shell command or an inline script rewrites by name."""

import os
import re
from pathlib import Path

from facts import Facts
from programtargets import LITERAL, WRITE_CALL, code_of
from shellvars import UNKNOWN, expand, variables
from shellwords import _CD, mask

MANY_FILES = 10  # from here on one same change may be done by a script

_INTERPRETER = re.compile(r"(?:^|[;&|\n(])\s*(?:\w+=\S*\s+)*(?:[\w./-]*/)?(?:python[\d.]*|py|node|ruby)(?:\.exe)?(?=\s|$)([^;&|\n]*)")
_CMDLET = re.compile(r"Set-Content|Add-Content|Out-File", re.I)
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
        script = _script(args)
        if not script:
            texts.append(code_of(command[hit.start():], command, command[:hit.start()].rstrip().endswith("|")))
            continue
        for path in _places(script.strip("\"'"), bases):
            if os.path.isfile(path) and not facts.in_trees(path) and os.path.getsize(path) < 400_000:
                texts.append(Path(path).read_text(encoding="utf-8", errors="replace"))
                break
    found: list[str] = []

    def add(names, folders):
        for name in names:
            for path in _places(name, folders):
                if path not in found and os.path.isfile(path) and facts.in_trees(path):
                    found.append(path)

    for text in dict.fromkeys(texts):
        folders = bases + [d for d in LITERAL.findall(text) if d.endswith("/")][:12]
        for hit in WRITE_CALL.finditer(text):
            # only what the write itself names: a file the program also reads is not one it changes
            add(_named(next(g for g in hit.groups() if g), text)[:200], folders)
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
        if _CMDLET.search(hit.group(0)):
            part = _written_by(command[hit.end():stop])
        words = [t for w in re.findall(r"\$\{?\w+\}?[^\s;&|\"']*", part) for t in expand(w, values)]
        add([p for p in _PATHLIKE.findall(part) + words if UNKNOWN not in p and "$" not in p], bases)
    return found


def _script(arguments: str) -> str:
    """The program file an interpreter is given; "" when the program is in the command itself."""
    for word in re.findall(r"\"[^\"]*\"|'[^']*'|\S+", arguments.split("<<")[0]):
        if word in ("-", "-c", "-e", "--eval"):
            break
        if re.search(r"\.(py|[cm]?js|rb)[\"']?$", word):
            return word
    return ""


def _named(expression: str, code: str, seen: frozenset = frozenset()) -> list[str]:
    """The texts an expression holds; without any, those its names were given. Nothing else is guessed."""
    found = LITERAL.findall(expression)
    if found or len(seen) > 6:
        return found
    for name in re.findall(r"(?<![\w.])([A-Za-z_]\w*)(?!\w|\s*\()", expression):
        if name in seen:
            continue
        for given in re.findall(rf"(?<![\w.]){name}\s*=(?!=)([^\n;]*)|\bfor\s+{name}\s+(?:in|of)\s+([^\n]*)", code):
            found += _named(given[0] or given[1], code, seen | {name})
    return found


def _written_by(arguments: str) -> str:
    """The one file a PowerShell writer changes: the path it names, else its first bare word."""
    words = re.findall(r"\"[^\"]*\"|'[^']*'|[^\s)]+", arguments)
    for i, word in enumerate(words[:-1]):
        if word.lower() in ("-path", "-literalpath", "-filepath"):
            return words[i + 1]
    return next((w for i, w in enumerate(words) if not w.startswith("-")
                 and not (i and words[i - 1].startswith("-"))), "")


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
