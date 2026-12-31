"""Reading a shell command: what it runs, which git calls it makes, what it prints."""

import os
import re

from layout import norm

_SHELL_READ = re.compile(r"(?:^|[;&|\n(])\s*(?:cat|sed|head|tail|less|type|Get-Content|gc)\s+([^;&|\n>]*)", re.I)
_CD = re.compile(r"(?:^|[;&|\n])\s*(?:cd|Set-Location)\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)")


def shell_reads(command: str) -> list[str]:
    moved = _CD.findall(command)
    base = norm(moved[-1]).rstrip("/") if moved else ""
    out = []
    for m in _SHELL_READ.finditer(command):
        for token in re.findall(r"\"[^\"]+\"|'[^']+'|[^\s]+", m.group(1)):
            token = norm(token)
            if token.endswith(".md") and "*" not in token:
                out.append(token if not base or re.match(r"^([a-z]:)?/", token) else f"{base}/{token}")
    return out


def mask(command: str) -> str:
    return re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$|@'.*?^'@|'[^']*'|\"(?:\\.|[^\"\\])*\"",
                  lambda m: "_" * len(m.group(0)), command, flags=re.S | re.M)


def _command_words(command: str) -> str:
    """The command masked for finding what it runs: a comment ends its part and hides its words, and braces
    inside a word ({owner}, @{-1}) do not group."""
    masked = re.sub(r"\{[\w.,:~^-]*\}", lambda m: "_" * len(m.group(0)), mask(command))
    return re.sub(r"(?<![^\s;&|()])#[^\n]*", lambda m: ";" + "_" * (len(m.group(0)) - 1), masked)


_PIECE = re.compile(
    r"(?P<joined>[\\`]\r?\n)"
    r"|<<-?[ \t]*(['\"]?)(?P<mark>\w+)\2"
    r"|(?P<here>@'\r?\n.*?\r?\n'@|@\"\r?\n.*?\r?\n\"@)"
    r"|'(?P<single>[^']*)'"
    r"|\"(?P<double>(?:\\.|[^\"\\])*)\""
    r"|(?P<comment>(?<![^\s;&|()])#[^\n]*)"
    r"|(?P<redirect>\d?>>?(?:&\d?)?|<+)"
    r"|(?P<end>[;&|\n()])"
    r"|(?P<space>[ \t\r]+)"
    r"|(?P<plain>[^\s'\"#;&|()<>\\`@]+|.)", re.S)


def plain_commands(command: str) -> list[list[str]]:
    """The words of each command of a line, as the shell would hand them on: quotes taken off, comments,
    redirections and the text of a here-document left out, a continued line joined."""
    out, words, word, marks, skip, at = [], [], None, [], False, 0

    def put() -> None:
        nonlocal word, skip
        if word is None:
            return
        if word in ("{", "}"):
            close()
        elif skip:
            skip = False
        else:
            words.append(word)
        word = None

    def close() -> None:
        nonlocal words, skip
        if words:
            out.append(words)
        words, skip = [], False

    while at < len(command):
        hit = _PIECE.match(command, at)
        at = hit.end()
        kind = hit.lastgroup
        if kind in ("single", "double", "plain", "here"):
            text = hit.group(kind)
            if kind == "double":
                text = re.sub(r'\\(["\\$`])', r"\1", text)
            word = (word or "") + text
            continue
        put()
        if kind == "mark":
            marks.append(hit.group("mark"))
        elif kind == "redirect":
            skip = not re.search(r"&\d$", hit.group(0))
        elif kind == "end":
            close()
            while hit.group(0) == "\n" and marks:
                last = re.compile(rf"^[ \t]*{marks.pop(0)}[ \t]*\r?$", re.M).search(command, at)
                at = last.end() if last else len(command)
    put()
    close()
    return out


_BEFORE = {"then", "do", "else", "elif", "if", "while", "until", "!", "{", "time", "nohup", "command", "sudo",
           "env", "exec", "xargs", "="}
_ASSIGNS = re.compile(r"(\$?[\w:.]+=.*|\$[\w:]+)$", re.S)
_ONLY_NAMES = {"echo", "printf", "grep", "egrep", "rg", "ag", "findstr", "select-string", "cat", "type", "head",
               "tail", "less", "man", "which", "write-host", "write-output"}
_MOVES = {"cd", "set-location", "pushd", "sl"}


def _program(word: str) -> str:
    return word.replace("\\", "/").split("/")[-1].lower().removesuffix(".exe")


def _path(where: str, target: str) -> str:
    if os.name == "nt":
        target = re.sub(r"^/([A-Za-z])/", r"\1:/", target)
    return os.path.join(where, target)


def _runs(command: str, cwd: str):
    """(words from the program on, directory) of each command of a line, `cd` followed."""
    where = cwd or os.getcwd()
    for words in plain_commands(command):
        at = 0
        while at < len(words) and (words[at] in _BEFORE or _ASSIGNS.match(words[at])
                                   or at and words[at].startswith("-")):
            at += 1
        words = words[at:]
        if not words:
            continue
        if _program(words[0]) in _MOVES:
            named = [w for w in words[1:] if not w.startswith("-")]
            if named:
                where = _path(where, named[0])
            continue
        yield words, where


def git_calls(command: str, cwd: str) -> list[tuple[str, list[str], str]]:
    """(subcommand, arguments, directory) of each git call a command makes."""
    out = []
    for words, where in _runs(command, cwd):
        if _program(words[0]) != "git":
            continue
        at = 1
        while at < len(words) and words[at].startswith("-"):
            if words[at] == "-C" and at + 1 < len(words):
                where = _path(where, words[at + 1])
            at += 2 if words[at] in ("-C", "-c", "--git-dir", "--work-tree", "--namespace") else 1
        if at < len(words) and re.match(r"[a-z][\w-]*$", words[at].rstrip("}")):
            out.append((words[at].rstrip("}"), words[at + 1:], where))
    return out


def gh_calls(command: str, cwd: str) -> list[tuple[list[str], str]]:
    """(arguments from the subcommand on, directory) of each gh call, behind any wrapper; a command that only
    reads or prints what it is given runs nothing."""
    out = []
    for words, where in _runs(command, cwd):
        if _program(words[0]) in _ONLY_NAMES:
            continue
        for at, word in enumerate(words):
            if _program(word) == "gh":
                args = words[at + 1:]
                while args and args[0].startswith("-"):
                    args = args[2 if args[0] in ("-R", "--repo") else 1:]
                out.append((args, where))
                break
    return out


def changes_repository(sub: str, args: list[str]) -> bool:
    if sub in ("commit", "push", "reset", "merge", "rebase", "cherry-pick", "revert", "switch",
               "checkout", "restore", "pull", "am"):
        return not ("--help" in args or "--dry-run" in args)
    if sub == "stash":
        return not args or args[0] not in ("list", "show")
    if sub == "worktree":
        return bool(args) and args[0] in ("add", "remove", "move", "prune")
    if sub == "clean":
        return any(re.match(r"^-[a-z]*f", a) for a in args)
    return False


def runs(command: str, pattern: str):
    """A match of `pattern` where a command is run, not where it is only named."""
    return re.search(r"(?:^|[;&|\n(])\s*(?:(?:sudo|time|env|nohup|then|do|else|(?:uv|poetry|pipenv)\s+run|bundle\s+exec|"
                     r"python[\d.]*\s+-m|py\s+-m|\w+=\S*)\s+)*(?:(?:\w*np[mx]|node|yarn|bunx|sh|bash)\s+"
                     r"(?:(?:run|exec|dlx|--\S+(?:\s+\S+)?)\s+)*)?(?:\./)?[\w./-]*?(?:" + pattern + ")",
                     mask(command))
