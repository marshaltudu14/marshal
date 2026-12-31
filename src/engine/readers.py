"""A green review wave is recorded only when its readers were sent and each read all of its unit."""

from __future__ import annotations

import re

from agents import bare
from edits import written
from facts import Facts
from layout import norm
from ledger import read_ledger
from shellwords import invoked, mask

_RECORD = r"\brounds\s+record\s+([\w.-]+)"
_CODE = {"backend-reviewer", "frontend-reviewer"}
_CODE_ANGLE = re.compile(r"backend|frontend|database|security|scalability|code", re.I)


def _option(part: str, name: str) -> str:
    found = re.search(rf"--{name}[\s=]+(?:\"([^\"]*)\"|'([^']*)'|(\S+))", part)
    return next((g for g in found.groups() if g is not None), "") if found else ""


def _missing(command: str, state: dict, facts: Facts) -> str:
    for part, hit in invoked(command, _RECORD):
        text = command[part.start():part.end()]
        rest = mask(command)[part.start():part.end()]
        if "--clean" not in rest or "--milestone" in rest:
            continue
        path = facts.work / hit.group(1) / "reviews" / "ledger.md"
        if not path.is_file() or read_ledger(path)["kind"] != "feature":
            continue
        carried, crossing = _option(text, "carried"), _option(text, "unit") == "crossing"
        handed = [a for a in state["agents"].values()
                  if a.get("done") and a.get("at", -1) > state.get("faulted", -1)]
        read = [bare(a["type"]) for a in handed if not a.get("partial")]
        short = []
        if not _CODE & set(read) and (crossing or not _CODE_ANGLE.search(carried)):
            short.append("a code reader (backend-reviewer or frontend-reviewer)")
        business = 1 if re.search(r"\bP[123]\b", carried) else 2
        if read.count("business-validator") < business:
            short.append(f"{business} business reader(s) (business-validator)")
        if crossing and "ux-reviewer" not in read:
            short.append("the ux-reviewer")
        if not short:
            continue
        partial = sorted({bare(a["type"]) for a in handed if a.get("partial")})
        said = (f" These reported parts as not read, or no 'NOT READ: none': {', '.join(partial)}; cut the unit "
                f"in two and read it again." if partial else "")
        return (f"This records {hit.group(1)} green, but no complete reading is in from {', '.join(short)} since "
                f"the last fault.{said} Send fresh readers and wait for their reports, or ask the user and record "
                f"their words: orch allow wave \"<what the user said>\".")
    return ""


def review_record(tool: str, call: dict, command: str, state: dict, facts: Facts) -> str:
    """Why this write or command may not put a wave or a waiver on record; "" when it may."""
    if command:
        if state.get("unknown") or state.get("truncated"):
            return ""  # what was sent cannot be told
        return _missing(command, state, facts)
    if tool not in ("Edit", "Write"):
        return ""
    path = str(call.get("file_path") or "")
    name = norm(path)
    if not facts.in_trees(path) or "/reviews/" not in name:
        return ""
    if re.search(r"-wave-\d+-[^/]*\.md$", name):
        return "A wave is recorded only by orch rounds record, never written by hand."
    if name.endswith("/reviews/ledger.md"):
        file = facts.home / path
        after = written(tool, call, facts.text(file))
        found = re.search(r"^Waiver:[ \t]*(.*)$", after, re.M)
        given = found.group(1).strip() if found else ""
        if given and given.lower() != "none" and not given.startswith("<") and \
                f"Waiver: {given}" not in facts.text(file):
            return ("Only the user waives a review. Ask, then record their words: orch allow wave "
                    "\"<what the user said>\", and repeat the edit.")
    return ""
