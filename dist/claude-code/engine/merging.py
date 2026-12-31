"""Merging a pull request can release what it holds: it takes a person's approval or the user's word."""

from __future__ import annotations

import json
import os
import re
import subprocess

from shellwords import _CD, mask, runs

_MERGE = r"\bgh(?:\.exe)?(?:\s+(?:-R|--repo)[\s=]\S+)?\s+pr\s+merge\b"
_BY_API = re.compile(r"(?:-X\s*|--method[\s=])PUT\b", re.I)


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
        args = [w for w in rest[:1] if not w.startswith("-")] + (["--repo", repo[0]] if repo else [])
        moved = _CD.findall(command[:hit.start()])
        where = cwd
        if moved:
            target = moved[-1].strip("\"'")
            target = re.sub(r"^/([A-Za-z])/", r"\1:/", target) if os.name == "nt" else target
            where = os.path.join(cwd or os.getcwd(), target)
        if not _approved((ask or view)(args, where)):
            return "a merge of a pull request"
    return ""
