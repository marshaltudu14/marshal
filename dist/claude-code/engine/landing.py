"""Refusing `git merge` and `git push` into the base or a release branch while the review wave is owed.

It reads the commands typed plainly, to catch a slip; it is not tamper-proof.
"""

from __future__ import annotations

import os

import gitfiles
from prcheck import held
from project import long_lived
from repo import common_dir, git
from rounds import rounds_verdict
from shellwords import git_calls


def landing_check(payload: dict) -> str | None:
    """The refusal, or None."""
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    command = str((payload.get("tool_input") or {}).get("command") or "")
    own = common_dir()  # before any directory is entered: only the run's repository is held
    entered: dict[str, str] = {}  # the branch each directory is on, as the command leaves it
    for sub, args, where in git_calls(command, str(payload.get("cwd") or "")):
        if sub not in ("checkout", "switch", "merge", "push") or not os.path.isdir(where) \
                or gitfiles.common(where) != own:
            continue
        os.chdir(where)
        plain = [a for a in args if not a.startswith("-")]
        if sub in ("checkout", "switch"):
            if plain and "--" not in args:
                entered[where] = plain[-1]
            continue
        here = entered.get(where) or git("rev-parse", "--abbrev-ref", "HEAD") or ""
        sources = []
        if sub == "push":
            for spec in plain[1:]:
                source, colon, target = spec.lstrip("+").partition(":")
                if source and long_lived(target if colon else source):
                    sources.append(here if source == "HEAD" else source)
        elif long_lived(here) and not {"--abort", "--quit", "--help"} & set(args):
            sources = plain
        for source in sources:
            branch = source.removeprefix("origin/")
            why = held(rounds_verdict(branch), branch, payload)
            if why:
                return why
    return None
