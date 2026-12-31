"""Merging a pull request can release what it holds: it takes a person's approval or the user's word."""

from __future__ import annotations

import json
import re
import subprocess

from shellwords import gh_calls

_BY_API = re.compile(r"(?:^| )(?:-X ?|--method[ =])PUT\b", re.I)


def view(args: list[str], cwd: str) -> dict | None:
    """What the host says about a pull request's reviews; None when it cannot be asked."""
    try:
        out = subprocess.run(["gh", "pr", "view", *args, "--json", "reviewDecision,latestReviews"],
                             cwd=cwd or None, capture_output=True, text=True, timeout=5, check=False)
        return json.loads(out.stdout) if out.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        return None


def _approved(seen: dict | None) -> bool:
    """The host counts it approved, and at least one approval is a person's."""
    if not seen or seen.get("reviewDecision") != "APPROVED":
        return False
    return any(r.get("state") == "APPROVED" and not str((r.get("author") or {}).get("login", "")).endswith("[bot]")
               for r in seen.get("latestReviews") or [])


def by_api(args: list[str]) -> bool:
    """Do these words of a gh call merge a pull request through the host's interface?"""
    return args[:1] == ["api"] and any(re.search(r"pulls/[^/\s]+/merge\b", a) for a in args) \
        and bool(_BY_API.search(" ".join(args)))


def merges(command: str, cwd: str) -> list[tuple[list[str], str]]:
    """(words, directory) of each gh call that merges a pull request."""
    return [(args, where) for args, where in gh_calls(command, cwd)
            if by_api(args) or args[:2] == ["pr", "merge"] and not {"--help", "--disable-auto"} & set(args)]


def merge_act(command: str, cwd: str, ask=None) -> str:
    """"a merge of a pull request" when the command merges one that no person approved, else ""."""
    for args, where in merges(command, cwd):
        if by_api(args):
            return "a merge of a pull request"
        named = [w for w in args[2:3] if not w.startswith("-")]
        repo = re.findall(r"(?:^| )(?:-R|--repo)[ =](\S+)", " ".join(args))
        repo = repo or re.findall(r"(?:-R|--repo)[\s=]([^\s;&|]+)", command)
        if not _approved((ask or view)(named + (["--repo", repo[0]] if repo else []), where)):
            return "a merge of a pull request"
    return ""
