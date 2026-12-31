"""The reading limits of the files of a run: said over the limit, refused far over it."""

import re
from pathlib import Path

from edits import written
from facts import Facts
from layout import norm, show
from names import FOLDER
from package import limits
from pointers import doc

REFUSED_AT = 1.5  # times the limit

ARTIFACTS = "05-stages/artifacts/00-overview.md"

_PATTERNS = (("board", r"private/runs/[^/]+/board\.md"), ("agentReport", r"private/runs/[^/]+/agents/.+\.md"),
             ("projectFacts", r"project\.md"), ("brief", r"work/briefs/[^/]+\.md"),
             ("requirement", r"work/[^/]+/feature\.md"), ("plan", r"work/[^/]+/plan\.md"),
             ("milestone", r"work/[^/]+/milestones/[^/]+\.md"),
             ("skill", r"skills/[^/]+/skill\.md"), ("lesson", r"(?:work|private)/lessons/[^/]+\.md"),
             ("finding",r"(?:work/[^/]+/reviews|private/findings/[^/]+)/(?!ledger\.md|[^/]*-wave-)[^/]+\.md"))


def limit_key(path: str, facts: Facts) -> str:
    """The key of limits.json that holds a file, or ""."""
    p = norm(path)
    folder = "/" + FOLDER.lower() + "/"
    if folder in p:
        inside = p.rsplit(folder, 1)[1]
        for key, pattern in _PATTERNS:
            if re.fullmatch(pattern.lower(), inside):
                return key
    named = facts.project("Product document the workflow maintains") or facts.project("Product document")
    if named and p.endswith("/" + norm(named[0]).lstrip("./")):
        return "productDocument"
    return ""


def size_rule(tool: str, call: dict, facts: Facts) -> tuple[str, list]:
    """(refusal, remarks) for an Edit or Write of a file that has a limit."""
    if tool not in ("Edit", "Write"):
        return "", []
    path = str(call.get("file_path") or "")
    key = limit_key(path, facts) if path else ""
    if not key:
        return "", []
    limit = limits()["files"][key]
    before = facts.text(Path(path))
    after = written(tool, call, before)
    size, was = len(after.encode("utf-8")), len(before.encode("utf-8"))
    if size <= limit:
        return "", []
    name = show(Path(path), facts.home)
    if size > limit * REFUSED_AT and size > was:
        return (f"This would make {name} {size} bytes; its limit is {limit} and nothing over "
                f"{int(limit * REFUSED_AT)} is written. Read {doc(ARTIFACTS)}"), []
    return "", [(f"size:{name}", str(size // max(limit // 4, 1)),
                 f"{name} is {size} bytes, over its limit of {limit}. Read {doc(ARTIFACTS)}")]
