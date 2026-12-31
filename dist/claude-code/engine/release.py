"""What in a command ships something or touches a deployed database."""

import os
import re

import gitfiles
from facts import Facts
from layout import norm
from merging import merge_act
from publishing import deployment
from shellwords import _CD, GH_PR, git_calls, mask

def pushed(args: list[str], where: str, facts: Facts) -> str:
    """What a push releases: a release branch, everything, or a tag."""
    if "--dry-run" in args:
        return ""
    release = facts.project("Release branches") + ["main", "master"]
    plain = [a for a in args if not a.startswith("-")]
    targets = [a.split(":")[-1].lstrip("+").removeprefix("refs/heads/") for a in plain[1:]]
    if not targets and facts.in_repository(where):
        targets = [facts.current_branch(where)]
    targets = [facts.current_branch(where) if t in ("HEAD", "@") else t for t in targets]
    hit = [t for t in targets if t in release]
    if hit:
        return f"a push to the release branch {hit[0]}"
    if {"--all", "--mirror"} & set(args):
        return "a push of every branch"
    if {"--tags", "--follow-tags"} & set(args) or any(re.match(r"(refs/tags/|v?\d+\.\d+)", t) for t in targets):
        return "a push of a tag"
    return ""


def release_act(command: str, cwd: str, facts: Facts, ask=None) -> str:
    """What in a command ships something, or touches a deployed database; "" when nothing."""
    for sub, args, where in git_calls(command, cwd):
        what = pushed(args, where, facts) if sub == "push" else ""
        if what:
            return what
    what = merge_act(command, cwd, ask)
    if what:
        return what
    masked = mask(command)
    words = deployment(command, facts.project("Release commands"))
    if words:
        return f"a deployment ({words[:40]})"
    for pattern in facts.project("Deployed database commands"):
        try:
            found = re.search(pattern, masked)
        except re.error:
            found = pattern in masked
        if found:
            return "a command against a deployed database"
    if re.search(r"\bmigrat", masked):
        for host in re.findall(r"DATABASE_URL\s*=\s*[\"']?\w+://[^@\s\"']*@([^/:\s\"']+)", command):
            if host not in ("localhost", "127.0.0.1", "host.docker.internal") and "$" not in host:
                return f"a migration of the database on {host}"
    return ""


def _repository(where: str) -> str:
    return norm(str(gitfiles.common(where) or where))


def release_target(command: str, cwd: str, facts: Facts) -> str:
    """Every release a command makes, with the repository and branch it names; "" when it makes none.

    An exception recorded for one such step frees no other.
    """
    def unasked(args, where):
        return None  # the host was asked once already; naming a step needs no answer from it

    what = release_act(command, cwd, facts, unasked)
    if not what:
        return ""
    parts = []
    for sub, args, where in git_calls(command, cwd):
        if sub == "push" and pushed(args, where, facts):
            named = [a for a in args if not a.startswith("-")] or [facts.current_branch(where)]
            parts.append(f"push {' '.join(named)} in {_repository(where)}")
    moved = _CD.findall(command)
    base = cwd or os.getcwd()
    there = _repository(os.path.join(base, moved[-1].strip("\"'")) if moved else base)
    if merge_act(command, cwd, unasked):
        parts += [f"{' '.join(part.split())} in {there}" for part in re.split(r"[;&|\n]+", command)
                  if re.search(GH_PR + r"merge\b|pulls/[^/\s]+/merge\b", part)]
    words = deployment(command, facts.project("Release commands"))
    if words:
        parts.append(f"{words[:80]} in {there}")
    return "; ".join(parts) or f"{what} in {there}"
