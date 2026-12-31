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


_GIT = re.compile(r"(?:^|[;&|({\n])\s*(?:\w+=\S*\s+)*git(?:\.exe)?((?:\s+-[Cc]\s+(?:\"[^\"]*\"|'[^']*'|\S+))*(?:\s+--?[\w-]+(?:=\S+)?)*)\s+([a-z][\w-]*)")


def git_calls(command: str, cwd: str) -> list[tuple[str, list[str], str]]:
    """(subcommand, arguments, directory) of each git call a command makes."""
    masked, out = _command_words(command), []
    for hit in _GIT.finditer(masked):
        end = re.search(r"[;&|\n)}]", masked[hit.end():])
        stop = hit.end() + end.start() if end else len(command)
        args = [w.strip("\"'") for w in re.findall(r"\"[^\"]*\"|'[^']*'|\S+", command[hit.end():stop])]
        args = [a for a in args if not re.match(r"^\d?>", a)]
        where = cwd or os.getcwd()
        moved = _CD.findall(command[:hit.start() + 1])
        dash = re.findall(r"-C\s+(\"[^\"]*\"|'[^']*'|\S+)", command[hit.start():hit.end()])
        for target in moved + dash:
            where = os.path.join(where, re.sub(r"^/([A-Za-z])/", r"\1:/", target.strip("\"'"))
                                 if os.name == "nt" else target.strip("\"'"))
        out.append((hit.group(2), args, where))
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


_NAMES_ONLY = re.compile(r"\s*(?:#|(?:echo|printf|grep|egrep|rg|ag|findstr|select-string|cat|type|head|tail|less|man|"
                         r"which|write-host|write-output)\b)", re.I)


def invoked(command: str, pattern: str):
    """(start of its part, match) for each unquoted `pattern` a command may run, behind any wrapper; a part that
    only reads or prints what it is given runs nothing."""
    masked = _command_words(command)
    for part in re.finditer(r"[^;&|\n(){}]+", masked):
        if not _NAMES_ONLY.match(part.group(0)):
            for hit in re.finditer(pattern, part.group(0)):
                yield part, hit


def runs(command: str, pattern: str):
    """A match of `pattern` where a command is run, not where it is only named."""
    return re.search(r"(?:^|[;&|\n(])\s*(?:(?:sudo|time|env|nohup|then|do|else|(?:uv|poetry|pipenv)\s+run|bundle\s+exec|"
                     r"python[\d.]*\s+-m|py\s+-m|\w+=\S*)\s+)*(?:(?:\w*np[mx]|node|yarn|bunx|sh|bash)\s+"
                     r"(?:(?:run|exec|dlx|--\S+(?:\s+\S+)?)\s+)*)?(?:\./)?[\w./-]*?(?:" + pattern + ")",
                     mask(command))
