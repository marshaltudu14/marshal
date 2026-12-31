"""A green record counts only readers sent for that unit, on that code, who read all of their part of it.

The check runs inside `rounds record`, so however the command is spelled it is checked. It holds a session
bound to an open run; a person's own terminal is not held.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

import kinds
from allowing import log, take_allow, want
from binding import bound_run
from edits import written
from layout import norm
from ledger import waiver_of
from pointers import ENFORCEMENT, LEDGER, REVIEW, doc
from repo import common_dir
from say import die
from sent import REVIEWERS, code_mark, kept
from sessions import sid_file
from transcript import scan

_CODE = {"backend-reviewer", "frontend-reviewer"}
_TRIES = 20  # a long session record is read in parts


class Session:
    """What the sessions of one run sent."""

    def __init__(self, coord: Path, oid: str, sid: str):
        self.coord, self.oid = coord, oid
        self.agents, self.transcript, self.unread = {}, "", True
        own = re.sub(r"[^A-Za-z0-9]", "", sid)
        bound = [f.name[5:] for f in coord.glob(".sid-*") if f.read_text(encoding="utf-8").strip() == oid]
        for one in [*(b for b in bound if not own.endswith(b)), own]:
            cache = coord / "read" / f".scan-{one}.json"
            state = _cached(cache)
            path = str(state.get("path") or "")
            fresh = None
            for _ in range(_TRIES if path else 0):
                fresh = scan(path, cache)
                if fresh:
                    break
            self.agents.update((fresh or _cached(cache)).get("agents", {}))
            if one == own:
                self.transcript, self.unread = path, fresh is None

    def sent_for(self, feature: str, scope: str) -> dict:
        """The reviewers sent for one unit of one feature."""
        area = [feature.casefold(), scope.casefold()]
        return {ident: a for ident, a in self.agents.items()
                if a.get("type") in REVIEWERS and [x.casefold() for x in a.get("area") or []] == area}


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


def _why_not(a: dict) -> str:
    if not a.get("done"):
        return "has not reported yet"
    if a.get("stopped"):
        return "was stopped or failed before reporting"
    if a.get("line"):
        return f"left part unread (NOT READ : {a['line']})"
    return "gave no NOT READ line in what it returned"


def _seats(led: dict, scope: str) -> list[tuple[set, int, str]]:
    """(who may sit, how many, the words) of each reader a unit needs."""
    business = 1 if led["kind"] == "repair" else 2
    seats = [(_CODE, 1, "a code reader (backend-reviewer or frontend-reviewer)"),
             ({"business-validator"}, business, f"{business} business reader(s) (business-validator)")]
    if scope == "crossing" and kinds.surfaces() != [kinds.USE]:
        seats.append(({"ux-reviewer"}, 1, "the ux-reviewer"))
    return seats


def unit_readers(held: Session, led: dict, scope: str) -> list[dict]:
    """The readers of a unit that no earlier wave used."""
    spent = {ident for row in led["rows"] for ident in row["agents"]}
    return [{**a, "ident": ident} for ident, a in held.sent_for(led["name"], scope).items() if ident not in spent]


def _missing(held: Session, led: dict, scope: str) -> str:
    """Why the reading of one unit is not complete; "" when it is."""
    mine = unit_readers(held, led, scope)
    now = code_mark(led, scope)
    marked = [{**a, "kept": kept(held.coord, str(a.get("call") or ""))} for a in mine]
    current = [a for a in marked if a["kept"].get("code") == now]
    complete = [a for a in current if a.get("done") and a.get("partial") is False]
    why = []
    missing = [words for who, many, words in _seats(led, scope)
               if sum(a["type"] in who for a in complete) < many]
    if missing:
        why.append(f"no complete reading is in from {', '.join(missing)}")
    # a later complete reading by the same kind of reader takes the place of one that is not
    open_ = [f"{a['type']} {_why_not(a)}" for a in current if a not in complete and not any(
        c["type"] == a["type"] and c["kept"]["at"] > a["kept"]["at"] for c in complete)]
    if open_:
        why.append("; ".join(sorted(set(open_))))
    if why and len(current) < len(mine):
        why.append(f"{len(mine) - len(current)} reader(s) read other code: they were sent before the code that "
                   f"would ship now, or before this unit was in the ledger")
    return "; ".join(why)


def require(held: Session, led: dict, scope: str) -> None:
    """End the command unless the unit was read, or the user's word frees this record."""
    why = (f"the record of this session could not be read to its end (read {doc(ENFORCEMENT)})"
           if held.unread else _missing(held, led, scope))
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
    """Why this write may not put on record what lifts or replaces a review; "" when it may."""
    if tool not in ("Edit", "Write"):
        return ""
    path = str(call.get("file_path") or "")
    name = norm(path)
    if not facts.in_trees(path) or "/reviews/" not in name or not name.endswith(".md"):
        return ""
    before = facts.text(facts.home / path)
    after = written(tool, call, before)
    if re.search(r"-wave-\d+-[^/]*\.md$", name) or re.search(r"^kind:[ \t]*wave\b", after[:4000], re.M | re.I):
        return f"A wave is recorded only by orch rounds record, never written by hand. Read {doc(LEDGER)}"
    if name.endswith("/reviews/ledger.md"):
        if waiver_of(after) and waiver_of(after) != waiver_of(before):
            return f"Only the user waives a review. Read {doc(LEDGER)}"
        repair = re.compile(r"^Kind:[ \t]*repair\b", re.M | re.I)
        if before and repair.search(after) and not repair.search(before):
            return (f"A feature's ledger is not turned into a repair, which needs fewer readers. A repair is begun "
                    f"with orch rounds init --repair \"<reason>\". Read {doc(LEDGER)}")
    return ""
