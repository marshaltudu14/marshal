"""No agent of a run renews the checks that hold it: in a session of a run, a call that runs the renewal is
refused."""

from __future__ import annotations

import re

from names import TITLE
from programtargets import code_of
from renewing import ALIAS, WORD
from shellwords import mask

_NAMED = (ALIAS, WORD)
_WORDS = re.compile(r"(?:\"(?:\\.|[^\"\\])*\"|'[^']*'|[^\s\"'<>])+")
_HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?[^\n]*\n(.*?)^\s*\1\s*$", re.S | re.M)
# These only read or print what they are given.
_READERS = ("grep", "egrep", "fgrep", "rg", "ag", "findstr", "select-string", "sls", "echo", "printf", "cat", "type",
            "head", "tail", "less", "more", "ls", "dir", "find", "sed", "awk", "gh", "which", "man", "write-host",
            "write-output")
# These run a command line they are given.
_SHELLS = ("sh", "bash", "zsh", "dash", "ksh", "su", "cmd", "powershell", "pwsh", "eval", "iex", "invoke-expression")
# These open a terminal of their own, where the program would take the agent for a person.
_OPENERS = ("start", "start-process", "saps", "wt", "mintty", "conhost", "osascript", "open", "script", "expect",
            "tmux", "screen", "xterm", "gnome-terminal", "konsole", "x-terminal-emulator")
_PREFIXES = ("sudo", "env", "nohup", "time", "command", "exec", "winpty", "stdbuf", "nice", "timeout", "xargs",
             "then", "do", "else", "!")
_INTERPRETER = re.compile(r"(?:python[\d.]*|py|node|ruby|perl)$")
_STARTS = re.compile(r"subprocess|os\.system|popen|spawn|runpy|child_process|\bexec|cmd_renew|\bmain\(")


def _segments(command: str):
    masked, start = mask(command), 0
    for cut in [*re.finditer(r"&&|\|\||[;&|\n(){}]", masked), None]:
        yield start, command[start:cut.start() if cut else len(command)]
        start = cut.end() if cut else start


def _plain(word: str) -> str:
    return re.sub(r"\"((?:\\.|[^\"\\])*)\"|'([^']*)'",
                  lambda m: m.group(2) if m.group(1) is None else m.group(1).replace('\\"', '"'), word)


def _verb(word: str) -> str:
    return word.replace("\\", "/").rsplit("/", 1)[-1].lower().removesuffix(".exe")


def _git(args: list[str], depth: int) -> bool:
    while args and args[0].startswith("-"):
        if args[0] == "-c" and len(args) > 1 and args[1].startswith("alias.") and any(n in args[1] for n in _NAMED):
            return True
        args = args[2:] if args[0] in ("-C", "-c", "--git-dir", "--work-tree") else args[1:]
    if not args:
        return False
    if args[0] == "config":  # another name for it
        return any(a.startswith("alias.") for a in args) and any(
            a.startswith("!") and any(n in a for n in _NAMED) for a in args)
    return args[0] == ALIAS


def runs_renewal(command: str, depth: int = 0) -> bool:
    """Does the command run the renewal, itself or through another program?"""
    if depth > 3 or not any(n in command for n in (*_NAMED, "renewing")):
        return False
    for at, text in _segments(command):
        body = _HEREDOC.search(text)
        raw = _WORDS.findall(text[:body.start()] if body else text)
        if any(runs_renewal(inner, depth + 1) for w in raw if w.startswith('"')
               for found in re.findall(r"\$\(([^)]*)\)|`([^`]*)`", w) for inner in found if inner):
            return True
        words = [_plain(w) for w in raw]
        while words and (re.match(r"\w+=|-|\d+$", words[0]) or _verb(words[0]) in _PREFIXES):
            words = words[1:]
        if not words:
            continue
        verb, args = _verb(words[0]), words[1:]
        piped = command[:at].rstrip().endswith("|")
        if verb == "git":
            if _git(args, depth):
                return True
            continue
        if verb in _NAMED or verb not in _READERS and any(a in _NAMED for a in args):
            return True
        if verb in _OPENERS and any(n in text for n in _NAMED):
            return True
        if verb in _SHELLS:
            # What follows the switch that takes a command line, or a heredoc, or a pipe.
            texts = [" ".join(args[i + 1:]) for i, a in enumerate(args)
                     if re.match(r"(?:-\w*c|//?[ck]|-command)$", a, re.I)]
            texts += [" ".join(args)] if verb in ("eval", "iex", "invoke-expression") else []
            texts += [body.group(2)] if body else []
            if any(runs_renewal(t, depth + 1) for t in texts):
                return True
            if piped and any(n in command for n in _NAMED):
                return True
        if _INTERPRETER.match(verb):
            code = code_of(text, command, piped)
            if "cmd_renew" in code or _STARTS.search(code) and any(n in code for n in (*_NAMED, "renewing")):
                return True
    return False


def refusal(payload: dict) -> str:
    """Why this tool call is refused; "" when it may pass. No word of the user lets it through."""
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return ""
    if not runs_renewal(str((payload.get("tool_input") or {}).get("command") or "")):
        return ""
    return (f"{TITLE}: only the user renews a run's copy of the checks, by typing `git {ALIAS}` in their own "
            f"terminal. Do not run it or work around it; ask them.")
