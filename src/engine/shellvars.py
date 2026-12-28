"""What a word of a shell command stands for, as far as the command itself says."""

from __future__ import annotations

import re

from shellwords import mask

UNKNOWN = "\x00"  # a part of a word that only the running shell knows
_ASSIGNED = re.compile(r"(?:^|[;&|\n(]|\bexport\s|\blocal\s)[ \t]*(\$?)([A-Za-z_]\w*)(?(1)[ \t]*=[ \t]*|=)"
                       r"(\"[^\"\n]*\"|'[^'\n]*'|[^\s;&|()]*(?:\([^)\n]*\))?)")
_LOOP = re.compile(r"(?:^|[;&|\n])[ \t]*for[ \t]+([A-Za-z_]\w*)[ \t]+in[ \t]+([^;\n]*)")
_VARIABLE = re.compile(r"\$\{([A-Za-z_]\w*)\}|\$\{[^}]*\}|\$env:\w+|\$\([^)]*\)|`[^`]*`|\$([A-Za-z_]\w*)|\$[\d@*?#!]|\$$")
_MOST = 40


def variables(command: str) -> dict[str, list[str]]:
    """Every value the command gives a name; a name set twice has both."""
    masked, found = mask(command), {}
    hits = [(m.start(2), m.group(2), [m.group(3)]) for m in _ASSIGNED.finditer(command)]
    hits += [(m.start(1), m.group(1), re.findall(r"\"[^\"]*\"|'[^']*'|\S+", m.group(2)))
             for m in _LOOP.finditer(command)]
    for at, name, words in sorted(hits):
        if masked[at:at + len(name)] != name:  # inside quotes or a heredoc: named, not run
            continue
        values = [v for word in words for v in expand(word, found)]
        found[name] = list(dict.fromkeys(found.get(name, []) + values))[:_MOST]
    return found


def expand(word: str, names: dict[str, list[str]], here: str = "") -> list[str]:
    """The texts a word may stand for, unquoted; none for PowerShell's $null."""
    if word.startswith("'"):
        return [word.strip("'")]
    word = word.strip('"')
    if word.lower() == "$null":
        return []
    out, at = [""], 0
    for hit in _VARIABLE.finditer(word):
        name = hit.group(1) or hit.group(2)
        values = names.get(name) or ([here] if name == "PWD" and here else [UNKNOWN])
        out = [a + word[at:hit.start()] + v for a in out for v in values][:_MOST]
        at = hit.end()
    return [a + word[at:] for a in out]
