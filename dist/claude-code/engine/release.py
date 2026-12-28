"""What in a command ships something or touches a deployed database."""

import re

from facts import Facts
from merging import merge_act
from publishing import deployment
from shellwords import git_calls, mask

def _pushed(args: list[str], where: str, facts: Facts) -> str:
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


def release_act(command: str, cwd: str, facts: Facts) -> str:
    """What in a command ships something, or touches a deployed database; "" when nothing."""
    for sub, args, where in git_calls(command, cwd):
        what = _pushed(args, where, facts) if sub == "push" else ""
        if what:
            return what
    what = merge_act(command, cwd)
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
