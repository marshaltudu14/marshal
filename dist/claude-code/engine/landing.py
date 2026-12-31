"""Refusing a local merge or a push that brings code no green review wave read into the base or a release branch."""

from __future__ import annotations

import os

from codestate import document_paths, is_document
from ledger import ledgers, read_ledger
from prcheck import held
from project import base_ref, values
from repo import git
from rounds import rounds_verdict
from merging import by_api
from shellwords import git_calls

_SKIP = {"--abort", "--continue", "--quit", "--help", "--dry-run"}
_VALUED = {"-m", "-F", "-s", "-X", "-o", "--message", "--file", "--strategy", "--strategy-option",
           "--push-option", "--repo", "--receive-pack"}


def _long_lived_names() -> set[str]:
    base = (base_ref() or "").removeprefix("origin/")
    return {n for n in [base, *values("Base branch"), *values("Release branches"), "main", "master"] if n}


def _plain(args: list[str]) -> list[str]:
    return [a for i, a in enumerate(args) if not a.startswith("-") and not (i and args[i - 1] in _VALUED)]


def _short(ref: str) -> str:
    return ref.lstrip("+").removeprefix("refs/heads/").removeprefix("refs/remotes/").removeprefix("origin/")


def _exists(ref: str) -> bool:
    return git("rev-parse", "--verify", "--quiet", ref + "^{commit}") is not None


def _reviewed_tips(lasting: set[str]) -> list[str]:
    """Branches whose ledger lets them ship."""
    found = []
    for path in ledgers():
        branch = read_ledger(path)["branch"]
        if branch and branch not in lasting and rounds_verdict(branch) is None:
            found += [r for r in (branch, f"origin/{branch}") if _exists(r)]
    return found


def _unread(source: str, lasting: set[str]) -> str | None:
    """Why this long-lived branch may not be pushed: code on it that came from no reviewed branch."""
    published = [f"origin/{n}" for n in lasting if _exists(f"origin/{n}")]
    if not published or not _exists(source):
        return None
    out = git("log", "--no-merges", "--no-renames", "--name-only", "--format=%x00%h", source, "--not",
              *published, *_reviewed_tips(lasting))
    extra = document_paths()
    bare = []
    for block in (out or "").split("\0"):
        commit, _, files = block.partition("\n")
        if any(f and not is_document(f, extra) for f in files.split("\n")):
            bare.append(commit.strip())
    if not bare:
        return None
    return (f"This push carries code that no green review wave read ({', '.join(bare[:5])}). Put it on a feature "
            f"branch, review it until green (orch rounds), and merge that branch.")


def landing_check(payload: dict) -> str | None:
    """The refusal of a merge into, or a push to, the base or a release branch; None when it may pass."""
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    command = str((payload.get("tool_input") or {}).get("command") or "")
    if by_api(command):
        return held("A merge by the host's interface is not checked against its review: use "
                    "gh pr merge <branch>.", "by-api", payload)
    on: dict[str, str] = {}  # the branch each directory is on, as the command leaves it
    for sub, args, where in git_calls(command, str(payload.get("cwd") or "")):
        if not os.path.isdir(where):
            continue
        os.chdir(where)
        here = on.get(where) or git("rev-parse", "--abbrev-ref", "HEAD") or ""
        if sub in ("checkout", "switch"):
            named = _plain(args)
            made = next((args[i + 1] for i, a in enumerate(args[:-1]) if a in ("-b", "-B", "-c", "-C")), "")
            if made or (len(named) == 1 and "--" not in args and _exists(named[0])):
                on[where] = made or _short(named[0])
            continue
        if sub not in ("merge", "pull", "push") or _SKIP & set(args):
            continue
        lasting = _long_lived_names()
        plain = _plain(args)
        if sub == "push":
            specs = plain[1:] or [here]
            if {"--all", "--mirror"} & set(args):
                specs = sorted(lasting)
            for spec in specs:
                source, colon, target = spec.lstrip("+").partition(":")
                target = _short(target if colon else source)
                if target in ("HEAD", "@"):
                    target = here
                if target not in lasting or not source:
                    continue
                source = here if source in ("HEAD", "@") else source
                why = (_unread(source, lasting) if _short(source) in lasting
                       else rounds_verdict(_short(source), source))
                why = held(why, _short(source), payload)
                if why:
                    return why
        elif here in lasting:
            for ref in plain[1:] if sub == "pull" else plain:
                branch = _short(ref)
                if branch in lasting:
                    continue
                if sub == "pull":
                    ref = f"{plain[0]}/{branch}" if _exists(f"{plain[0]}/{branch}") else ref
                why = held(rounds_verdict(branch, ref if _exists(ref) else None), branch, payload)
                if why:
                    return why
    return None
