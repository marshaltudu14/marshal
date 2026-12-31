"""A green record counts only readers sent for that unit, on that code, who read all of it.

The check runs inside `rounds record`, so however the command is spelled it is checked. It holds a session
bound to an open run; a person's own terminal is not held.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

from agents import READERS
from allowing import log, take_allow, want
from binding import bound_run
from edits import written
from layout import norm
from pointers import ENFORCEMENT, LEDGER, REVIEW, doc
from repo import common_dir
from say import die
from sent import code_mark, marks
from sessions import sid_file
from transcript import scan

_CODE = {"backend-reviewer", "frontend-reviewer"}
_CODE_CARRIED = re.compile(r"\b(backend|frontend|code)\b", re.I)


class Session:
    """What the sessions of one run sent."""

    def __init__(self, coord: Path, oid: str, sid: str):
        self.coord, self.oid = coord, oid
        self.agents, self.marks, self.transcript, self.unread = {}, {}, "", True
        own = re.sub(r"[^A-Za-z0-9]", "", sid)
        bound = [f.name[5:] for f in coord.glob(".sid-*") if f.read_text(encoding="utf-8").strip() == oid]
        for one in [*(b for b in bound if not own.endswith(b)), own]:
            cache = coord / "read" / f".scan-{one}.json"
            state = _cached(cache)
            path = str(state.get("path") or "")
            fresh = scan(path, cache) if path else None
            self.agents.update((fresh or state).get("agents", {}))
            self.marks.update(marks(coord, one))
            if one == own:
                self.transcript, self.unread = path, fresh is None

    def sent_for(self, feature: str, scope: str) -> dict:
        """The reviewers sent for one unit of one feature."""
        area = [feature.casefold(), scope.casefold()]
        return {ident: a for ident, a in self.agents.items()
                if a.get("type") in READERS and [x.casefold() for x in a.get("area") or []] == area}


def _cached(cache: Path) -> dict:
    try:
        return json.loads(cache.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def session() -> Session | None:
    """The run of the session this command is run from; None outside a run."""
    sid = os.environ.get("CLAUDE_CODE_SESSION_ID", "").strip()
    oid = bound_run({"session_id": sid}) if sid else ""
    if not oid:
        return None
    coord = common_dir() / "orchestration"
    return Session(coord, oid, sid) if sid_file(coord, sid).is_file() else None


def _missing(held: Session, led: dict, scope: str, carried: str) -> str:
    """Why the reading of one unit is not complete; "" when it is."""
    spent = {ident for row in led["rows"] for ident in row["agents"]}
    mine = [a for ident, a in held.sent_for(led["name"], scope).items() if ident not in spent]
    now = code_mark(led, scope)
    current = [a for a in mine if held.marks.get(a.get("call")) == now]
    complete = [a for a in current if a.get("done") and a.get("partial") is False]
    kinds = [a["type"] for a in complete]
    crossing = scope == "crossing"
    missing = []
    if not _CODE & set(kinds) and (crossing or not _CODE_CARRIED.search(carried)):
        missing.append("a code reader (backend-reviewer or frontend-reviewer)")
    business = 1 if led["kind"] == "repair" or re.search(r"\bP[123]\b", carried) else 2
    if kinds.count("business-validator") < business:
        missing.append(f"{business} business reader(s) (business-validator)")
    if crossing and "ux-reviewer" not in kinds:
        missing.append("the ux-reviewer")
    partial = sorted({a["type"] for a in current
                      if a.get("done") and a.get("partial") and not a.get("stopped")
                      and not any(c["type"] == a["type"] and c.get("at", 0) > a.get("at", 0) for c in complete)})
    if not missing and not partial:
        return ""
    why = []
    if missing:
        why.append(f"no complete reading is in from {', '.join(missing)}")
    if partial:
        why.append(f"there is no complete reading of every part: not all was read by {', '.join(partial)}")
    if len(current) < len(mine):
        why.append(f"{len(mine) - len(current)} reader(s) were sent before the code that would ship now")
    return "; ".join(why)


def require(held: Session, led: dict, scope: str, carried: str) -> None:
    """End the command unless the unit was read, or the user's word frees this record."""
    if held.unread:
        die(f"The record of this session could not be read to its end, so nothing is recorded green. "
            f"Read {doc(ENFORCEMENT)}")
    why = _missing(held, led, scope, carried)
    if not why:
        return
    target = f"record {led['name']} {scope}"
    if take_allow(held.coord, "wave", held.transcript, target):
        return
    want(held.coord, held.oid, "wave", target)
    words = (f"This records {led['name']} green for '{scope}' (AREA: {led['name']}/{scope}), but {why}. "
             f"Read {doc(REVIEW)}")
    log(held.coord, held.oid, "wave", "refused", words)
    die(words)


def review_record(tool: str, call: dict, facts) -> str:
    """Why this write may not put a wave or a waiver on record; "" when it may."""
    if tool not in ("Edit", "Write"):
        return ""
    path = str(call.get("file_path") or "")
    name = norm(path)
    if not facts.in_trees(path) or "/reviews/" not in name:
        return ""
    if re.search(r"-wave-\d+-[^/]*\.md$", name):
        return f"A wave is recorded only by orch rounds record, never written by hand. Read {doc(LEDGER)}"
    if name.endswith("/reviews/ledger.md"):
        file = facts.home / path
        after = written(tool, call, facts.text(file))
        found = re.search(r"^Waiver:[ \t]*(.*)$", after, re.M)
        given = found.group(1).strip() if found else ""
        if given and given.lower() != "none" and not given.startswith("<") and \
                f"Waiver: {given}" not in facts.text(file):
            return f"Only the user waives a review. Read {doc(LEDGER)}"
    return ""
