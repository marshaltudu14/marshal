"""What in a command ships something or touches a deployed database."""

import re

from facts import Facts
from shellwords import git_calls, mask, runs

def release_act(command: str, cwd: str, facts: Facts) -> str:
    """What in a command ships something, or touches a deployed database; "" when nothing."""
    release = facts.project("Release branches") or ["main", "master"]
    for sub, args, where in git_calls(command, cwd):
        if sub != "push" or "--dry-run" in args:
            continue
        plain = [a for a in args if not a.startswith("-")]
        targets = [a.split(":")[-1].lstrip("+").removeprefix("refs/heads/") for a in plain[1:]]
        if not targets and facts.in_repository(where):
            targets = [facts.current_branch(where)]
        hit = [t for t in targets if t in release]
        if hit:
            return f"a push to the release branch {hit[0]}"
    masked = mask(command)
    patterns = facts.project("Release commands") or [
        r"\b(sam|serverless)\s+deploy\b", r"\bterraform\s+apply\b", r"\bgh\s+workflow\s+run\b"]
    for pattern in patterns:
        m = runs(command, pattern)
        if m:
            return f"a deployment ({m.group(0).strip()[:40]})"
    for pattern in facts.project("Deployed database commands"):
        if re.search(pattern, masked):
            return "a command against a deployed database"
    if re.search(r"\bmigrat", masked):
        for host in re.findall(r"DATABASE_URL\s*=\s*[\"']?\w+://[^@\s\"']*@([^/:\s\"']+)", command):
            if host not in ("localhost", "127.0.0.1", "host.docker.internal") and "$" not in host:
                return f"a migration of the database on {host}"
    return ""
