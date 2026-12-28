"""Which names an inline program writes, moves or removes."""

from __future__ import annotations

import re

from shellwords import mask

LITERAL = re.compile(r"[\"'`]([^\"'`\n]{1,300})[\"'`]")
WRITE_CALL = re.compile(r"\bopen\(\s*([^,\n]+?)\s*,\s*(?:mode\s*=\s*)?['\"][rwab+]*[wa+][rwab+]*['\"]"
                        r"|([\w.\[\]]+|(?:\w+\.)?Path\([^\n]*?\))\.write_(?:text|bytes)\("
                        r"|\b(?:writeFile|appendFile)(?:Sync)?\(\s*([^,\n]+?)\s*,"
                        r"|\b(?:WriteAllText|AppendAllText)\(\s*([^,\n]+?)\s*,"
                        r"|([\w.\[\]]+|(?:\w+\.)?Path\([^\n]*?\))\.open\(\s*(?:mode\s*=\s*)?['\"][rwab+]*[wa+]")
_REMOVE_CALL = re.compile(r"(?<!\w)(?:(os|shutil|fs|fsp)\.)?(remove|unlink|rmdir|removedirs|rename|renames|replace|"
                          r"rmtree|move|rm|rmSync|unlinkSync|rmdirSync|renameSync)\s*\(")
# Without os, shutil or fs in front, the other names are those of lists and strings.
_ALONE = ("unlink", "rmdir", "rename", "rmtree", "rmSync", "unlinkSync", "rmdirSync", "renameSync")
_METHODS = ("unlink", "rmdir", "rename")  # also called on a path
_TEMPORARY = re.compile(r"mkdtemp|mkstemp|gettempdir|TemporaryDirectory|NamedTemporaryFile|tmpdir", re.I)
_TOKEN = re.compile(r"[\"'`]([^\"'`\n]{0,300})[\"'`]|(?<![\w.])([A-Za-z_]\w*)(?!\w|\s*\()")
_MOST = 20


def code_of(segment: str, command: str, piped: bool) -> str:
    """The program a plain command hands to its interpreter: a heredoc, an inline text, or what is piped in."""
    body = re.search(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)^\s*\1\s*$", segment, re.S | re.M)
    if body:
        return body.group(2)
    inline = re.search(r"\s(?:-[ce]|-Command|--eval)\s+(\"(?:\\.|[^\"\\])*\"|'[^']*')", segment, re.S)
    if inline:
        text = inline.group(1)
        return text[1:-1].replace('\\"', '"') if text.startswith('"') else text[1:-1]
    return command if piped else ""


def _arguments(code: str, at: int) -> list[str]:
    """The arguments of the call whose bracket ends just before `at`."""
    out, depth, start, quote = [], 0, at, ""
    for i in range(at, min(len(code), at + 600)):
        c = code[i]
        if quote:
            quote = "" if c == quote and code[i - 1] != "\\" else quote
        elif c in "\"'`":
            quote = c
        elif c in "([{":
            depth += 1
        elif c in ")]}" and depth:
            depth -= 1
        elif c == ")" or c == "\n" and not depth:
            return out + [code[start:i]]
        elif c == "," and not depth:
            out.append(code[start:i])
            start = i + 1
    return out + [code[start:at + 600]]


def _receiver(code: str, dot: int) -> str:
    """What stands before a method call."""
    depth, i = 0, dot
    while i > 0:
        c = code[i - 1]
        if c in ")]":
            depth += 1
        elif c in "([" and depth:
            depth -= 1
        elif not depth and not (c.isalnum() or c in "_."):
            break
        i -= 1
    return code[i:dot]


def _named(expression: str, code: str, seen: frozenset = frozenset()) -> tuple[list[str], bool]:
    """(the names an expression may give, whether it is a known place outside: a temporary one)."""
    if _TEMPORARY.search(expression):
        return [], True
    parts, outside = [], False
    for hit in _TOKEN.finditer(expression):
        literal, name = hit.group(1), hit.group(2)
        if literal is not None:
            parts.append([literal.replace("\\\\", "\\")])
            continue
        if name in seen or len(seen) > 6:
            continue
        values = []
        for given in re.findall(rf"(?<![\w.]){name}\s*=(?!=)([^\n;]*)"
                                rf"|\bfor\s+(?:const\s+|let\s+|\(\s*const\s+)?[\w\s,()]*?\b{name}\b[\w\s,()]*?"
                                rf"\s+(?:in|of)\s+([^\n]*)", code):
            found, away = _named(given[0] or given[1], code, seen | {name})
            values += found
            outside = outside or away
        if values:
            parts.append(list(dict.fromkeys(values))[:_MOST])
    out = [""] if parts else []
    for choices in parts:
        out = [f"{a}/{b}" if a else b for a in out for b in choices][:_MOST]
    return out, outside


def changes(code: str, words: list[str]) -> tuple[list[str], list[str]]:
    """(names written, names moved or removed) by a program.

    `words` are those of the whole command; where a call does not say what it changes, any of them and
    any text in the program may be it.
    """
    written, removed = [], []
    every = None

    def anything():
        nonlocal every
        if every is None:
            every = [n for n in LITERAL.findall(code) + words
                     if re.search(r"[A-Za-z0-9]", re.sub(r"\\[ntr]", "", n)) and ("/" in n or "\\" in n or "." in n)]
        return every

    def take(expression, into, must=True):
        found, outside = _named(expression, code)
        into.extend(found if found or outside or not must else anything())

    for hit in WRITE_CALL.finditer(code):
        take(next(g for g in hit.groups() if g), written)
    masked = mask(code)
    for hit in _REMOVE_CALL.finditer(code):
        module, verb = hit.group(1), hit.group(2)
        if masked[hit.start():hit.start() + 1] == "_" and code[hit.start()] != "_":
            continue  # named inside a text of the program
        method = not module and code[:hit.start()].endswith(".")
        if not module and verb not in _ALONE:
            continue
        args = _arguments(code, hit.end())
        if method and verb in _METHODS:
            take(_receiver(code, hit.start() - 1), removed)
            if verb == "rename":
                take(args[0], removed, False)
            continue
        take(args[0], removed)
        if verb in ("rename", "renames", "replace", "move", "renameSync"):
            for other in args[1:2]:
                take(other, removed, False)
    return written, removed
