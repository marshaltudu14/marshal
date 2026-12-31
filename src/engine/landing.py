"""Refusing a local merge or a push that brings code no green review wave read into the base or a release branch.

It reads plain git commands and `gh`; a command inside a script or another shell, and a merge made on the host's
website, are not seen.
"""

from __future__ import annotations

import os

import gitfiles
from merging import by_api
from pointers import ENFORCEMENT, REVIEW, doc
from prcheck import held
from project import base_ref, values
from repo import common_dir, git
from rounds import rounds_verdict
from shellvars import UNKNOWN, expand, variables
from shellwords import gh_calls, git_calls
from unreviewed import unread

_SKIP = {"--abort", "--continue", "--quit", "--help", "--dry-run"}
_VALUED = {"-m", "-F", "-s", "-X", "-o", "--message", "--file", "--strategy", "--strategy-option",
           "--push-option", "--repo", "--receive-pack"}


def _long_lived_names() -> set[str]:
    base = (base_ref() or "").removeprefix("origin/")
    return {n for n in [base, *values("Base branch"), *values("Release branches"), "main", "master"] if n}


def _plain(args: list[str]) -> list[str]:
    return [a for i, a in enumerate(args)
            if (a == "-" or not a.startswith("-")) and not (i and args[i - 1] in _VALUED)]


def _short(ref: str) -> str:
    ref = ref.lstrip("+").removeprefix("refs/").removeprefix("heads/").removeprefix("remotes/")
    remote, slash, rest = ref.partition("/")
    return rest if slash and remote in (git("remote") or "origin").split() + ["origin"] else ref


def _exists(ref: str) -> bool:
    return git("rev-parse", "--verify", "--quiet", ref + "^{commit}") is not None


def _known(branch: str) -> bool:
    """A branch here, or one only a remote has so far."""
    return _exists(branch) or any(_exists(f"{r}/{branch}") for r in (git("remote") or "").split())


def _previous() -> str:
    """The branch `-` stands for."""
    return git("rev-parse", "--abbrev-ref", "@{-1}") or "-"


def landing_check(payload: dict) -> str | None:
    """The refusal of a merge into, or a push to, the base or a release branch; None when it may pass."""
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    command = str((payload.get("tool_input") or {}).get("command") or "")
    own = common_dir()  # before any directory is entered: only the run's repository is held
    if any(by_api(args) for args, _ in gh_calls(command, str(payload.get("cwd") or ""))):
        return held(f"A merge by the host's interface is not checked against its review. Read {doc(REVIEW)}",
                    "by-api", payload)
    on: dict[str, str] = {}  # the branch each directory is on, as the command leaves it
    named_in = variables(command)
    for sub, args, where in git_calls(command, str(payload.get("cwd") or "")):
        if not os.path.isdir(where) or gitfiles.common(where) != own:
            continue
        os.chdir(where)
        here = on.get(where) or git("rev-parse", "--abbrev-ref", "HEAD") or ""
        if sub in ("checkout", "switch"):
            named = [_previous() if a == "-" else a for a in _plain(args)]
            made = next((args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-b", "-B", "-c", "-C")), "")
            if made or (len(named) == 1 and "--" not in args and _known(named[0])):
                on[where] = made or _short(named[0])
            continue
        if sub not in ("merge", "pull", "push") or _SKIP & set(args):
            continue
        lasting = _long_lived_names()
        plain = [_previous() if a == "-" else a for a in _plain(args)]
        plain = [w for a in plain for w in (expand(a, named_in) if "$" in a else [a])]
        untold = (f"Which branch this git {sub} reaches cannot be told: name it in the command. "
                  f"Read {doc(ENFORCEMENT)}")
        if sub == "push":
            specs = plain[1:] or [here]
            if {"--all", "--mirror"} & set(args) or any(s.lstrip("+") == ":" or "*" in s for s in specs):
                specs = sorted(lasting)  # every matching branch goes, the lasting ones among them
            for spec in specs:
                if UNKNOWN in spec or "$" in spec:
                    return untold
                source, colon, target = spec.lstrip("+").partition(":")
                target = _short(target if colon else source)
                if target in ("HEAD", "@"):
                    target = here
                if target not in lasting or not source:
                    continue
                source = here if source in ("HEAD", "@") else source
                why = (unread(source, lasting) if _short(source) in lasting
                       else rounds_verdict(_short(source), source))
                why = held(why, _short(source), payload)
                if why:
                    return why
        elif here in lasting:
            for ref in plain[1:] if sub == "pull" else plain:
                if UNKNOWN in ref or "$" in ref:
                    return untold
                branch = _short(ref)
                if branch in lasting:
                    continue
                if sub == "pull":
                    ref = f"{plain[0]}/{branch}" if _exists(f"{plain[0]}/{branch}") else ref
                why = held(rounds_verdict(branch, ref if _exists(ref) else None), branch, payload)
                if why:
                    return why
    return None
