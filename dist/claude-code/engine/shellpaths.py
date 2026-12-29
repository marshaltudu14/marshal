"""A shell command with each path written as one word, so that no half of it is read on its own."""

from __future__ import annotations

import itertools
import re

# what the shell takes literally, and a double-quoted text, which it still expands
_QUOTED = re.compile(r"(?P<literal><<-?\s*['\"]?(?P<mark>\w+)['\"]?.*?^\s*(?P=mark)\s*$|@'.*?^'@|'[^']*')"
                     r"|\"(?:\\.|[^\"\\])*\"", re.S | re.M)
_UNDER = re.compile(r"\$\(([^()\n]*)\)(?=\"?/)")
_NAMED = re.compile(r"\$\{([A-Za-z_]\w*)(?::?\?[^}]*)?\}")
_UNQUOTE = re.compile(r"\"(\$[A-Za-z_]\w*[^\"\s$`]*)\"(?=/)")
_BRACES = re.compile(r"[^\s;&|<>(){}\"']*(?:\{[^\s{}\"';&|<>()]*,[^\s{}\"';&|<>()]*\}[^\s;&|<>(){}\"']*)+")
_LIST = re.compile(r"\{([^{}]*,[^{}]*)\}")
_MOST = 40


def _substituted(command: str) -> str:
    """`$(...)/rest` names a path under a folder only the shell knows, not any path; what the
    substitution runs is read as a command of its own."""
    literal = [m.span() for m in _QUOTED.finditer(command) if m.group("literal")]
    inner = []

    def swap(hit):
        if any(start <= hit.start() < end for start, end in literal):
            return hit.group(0)
        inner.append(hit.group(1))
        return "$_under"

    return "\n".join([_UNDER.sub(swap, command), *inner])


def _spread(word: str) -> str:
    """`a/{b,c}` as `a/b a/c`."""
    parts = _LIST.split(word)
    choices = [part.split(",") if n % 2 else [part] for n, part in enumerate(parts)]
    return " ".join("".join(c) for c in itertools.islice(itertools.product(*choices), _MOST))


def _outside_quotes(command: str, change) -> str:
    out, at = [], 0
    for hit in _QUOTED.finditer(command):
        quoted = hit.group(0) if hit.group("literal") else _NAMED.sub(r"$\1", hit.group(0))
        out += [change(command[at:hit.start()]), quoted]
        at = hit.end()
    return "".join(out + [change(command[at:])])


def whole_paths(command: str) -> str:
    command = _outside_quotes(_substituted(command), lambda text: _NAMED.sub(r"$\1", text))
    command = _UNQUOTE.sub(r"\1", command)
    return _outside_quotes(command, lambda text: _BRACES.sub(lambda m: _spread(m.group(0)), text))
