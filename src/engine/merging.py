"""Merging a pull request can release what it holds: it takes a person's approval or the user's word."""

from __future__ import annotations

import json
import os
import re
import subprocess

from shellwords import _CD, GH_PR, mask, runs

_MERGE = GH_PR + r"merge\b"
_BY_API = re.compile(r"(?:-X\s*|--method[\s=])PUT\b", re.I)
_TAKES_VALUE = {"-b", "--body", "-F", "--body-file", "-t", "--subject", "-R", "--repo", "-A", "--author-email",
                "--match-head-commit"}


def selector(words: list[str]) -> str:
    """The pull request the words after `merge` name; "" for the current branch's."""
    return next((w for i, w in enumerate(words)
                 if not w.startswith("-") and not (i and words[i - 1] in _TAKES_VALUE)), "")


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


def merge_act(command: str, cwd: str, ask=None) -> str:
    """"a merge of a pull request" when the command merges one that no person approved, else ""."""
    masked = mask(command)
    for hit in re.finditer(r"[^;&|\n]+", masked):
        part = command[hit.start():hit.end()]
        api = runs(part, r"\bgh(?:\.exe)?\s+api\b")
        if api and re.search(r"pulls/[^/\s]+/merge\b", part) and _BY_API.search(part):
            return "a merge of a pull request"
        found = runs(part, _MERGE)
        if not found or re.search(r"\s(?:--help|--disable-auto)\b", part):
            continue
        rest = [w.strip("\"'") for w in re.findall(r"\"[^\"]*\"|'[^']*'|\S+", part[found.end():])]
        repo = re.findall(r"(?:-R|--repo)[\s=](\S+)", part)
        named = selector(rest)
        args = ([named] if named else []) + (["--repo", repo[0]] if repo else [])
        moved = _CD.findall(command[:hit.start()])
        where = cwd
        if moved:
            target = moved[-1].strip("\"'")
            target = re.sub(r"^/([A-Za-z])/", r"\1:/", target) if os.name == "nt" else target
            where = os.path.join(cwd or os.getcwd(), target)
        if not _approved((ask or view)(args, where)):
            return "a merge of a pull request"
    return ""
