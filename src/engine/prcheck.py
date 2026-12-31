"""Refusing `gh pr create` and `gh pr merge` while a green review wave is owed."""

from __future__ import annotations

import os
import re

import gitfiles
from allowing import log, take_allow, want
from layout import norm
from pointers import ENFORCEMENT, doc
from repo import git, root
from rounds import rounds_verdict
from sessions import sid_file
from shellwords import GH_PR

PR_COMMAND = re.compile(r"(?:^|[;&|({\n])\s*(?:\w+=\S*\s+)*" + GH_PR + r"(create|new|merge)\b")


def pr_check(payload: dict) -> str | None:
    """The refusal, or None. An error is the guard's to answer: it knows whether the step may pass unchecked."""
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    command = str((payload.get("tool_input") or {}).get("command") or "")
    if "gh" not in command or " pr " not in command:
        return None
    masked = re.sub(r"<<-?\s*['\"]?(\w+)['\"]?.*?^\s*\1\s*$|'[^']*'|\"(?:\\.|[^\"\\])*\"",
                    lambda m: "_" * len(m.group(0)), command, flags=re.S | re.M)
    for hit in PR_COMMAND.finditer(masked):
        end = re.search(r"[;&|\n)]", masked[hit.end():])
        args = command[hit.end():hit.end() + end.start() if end else len(command)]
        words = re.findall(r"\"[^\"]*\"|'[^']*'|\S+", args)
        words = [w.strip("\"'") for w in words]
        moved = re.findall(r"(?:^|[;&|\n])\s*(?:cd|Set-Location)\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+)",
                           command[:hit.start()])
        where = payload.get("cwd") or os.getcwd()
        if moved:
            target = moved[-1].strip("\"'")
            target = re.sub(r"^/([A-Za-z])/", r"\1:/", target) if os.name == "nt" else target
            where = os.path.join(where, target)
        if os.path.isdir(where):
            os.chdir(where)
        branch = ""
        for i, word in enumerate(words):
            if word in ("--head", "-H") and i + 1 < len(words):
                branch = words[i + 1]
            elif word.startswith("--head="):
                branch = word[7:]
        if hit.group(1) == "merge":
            takes_value = {"-b", "--body", "-F", "--body-file", "-t", "--subject",
                           "-R", "--repo", "-A", "--author-email", "--match-head-commit"}
            plain = [w for i, w in enumerate(words) if not w.startswith("-")
                     and not (i and words[i - 1] in takes_value)]
            if plain:
                branch = plain[0]
                if re.match(r"^(#?\d+|https?://.*)$", branch):
                    return (f"The review wave is checked by branch, and this merge gives a number or an address: "
                            f"name the branch instead. Read {doc(ENFORCEMENT)}")
        branch = branch.split(":")[-1] or git("rev-parse", "--abbrev-ref", "HEAD") or ""
        if branch and branch != "HEAD":
            why = held(rounds_verdict(branch), branch, payload)
            if why:
                return why
    return None


def held(why: str | None, branch: str, payload: dict) -> str | None:
    """The refusal of a step that ships a branch with its wave owed, unless the user's word frees it."""
    if not why:
        return None
    target = f"branch {branch} in {norm(str(gitfiles.common(os.getcwd()) or os.getcwd()))}"
    if take_allow(root(), "wave", str(payload.get("transcript_path") or ""), target):
        return None
    bound = sid_file(root(), str(payload.get("session_id") or "").strip())
    if bound.is_file():
        want(root(), bound.read_text(encoding="utf-8").strip(), "wave", target)
    log(root(), "", "wave", "refused", why)
    return why
