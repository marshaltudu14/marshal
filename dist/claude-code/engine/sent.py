"""What each reviewer was sent for: the area its brief names, and the code as it stood when it was sent."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

from agents import READERS, bare
from ledger import ledgers, read_ledger, scope_state, scopes
from pointers import LEDGER, doc
from repo import git

# Agents that read a unit when their brief names it, beyond those whose role is to read.
REVIEWERS = READERS | {"architect-tech-lead", "database-migration-architect"}
_AREA = re.compile(r"^[ \t>*_`-]*AREA[ \t*_`]*:[ \t*_`]*([\w.-]+)(?:[ \t]*/[ \t]*([^\n`*]+?))?[ \t*_`.]*$",
                   re.M | re.I)


def area_of(prompt: str) -> list[str] | None:
    """[feature, unit] of a brief's 'AREA: <feature>/<unit>' line; a feature without units is its own unit."""
    found = _AREA.search(str(prompt or ""))
    return [found.group(1), (found.group(2) or "feature").strip()] if found else None


def code_mark(led: dict, scope: str) -> str:
    ref = led["branch"]
    if git("rev-parse", "--verify", "--quiet", ref) is None:
        ref = f"origin/{ref}"
    return scope_state(led, scope, ref) or "-"


def _file(coord: Path, call: str) -> Path:
    """One file for each dispatch, as readers sent together are seen by hooks that run together."""
    return coord / "read" / (".sent-" + re.sub(r"[^A-Za-z0-9_-]", "", call))


def kept(coord: Path, call: str) -> dict:
    """{"code": the mark, "at": when} of one dispatching call; empty when it was never marked."""
    try:
        return json.loads(_file(coord, call).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def mark(payload: dict, coord: Path) -> str:
    """Keep the code a reviewer is sent to read; returns what to say when its reading will not count."""
    if payload.get("tool_name") not in ("Agent", "Task"):
        return ""
    call_in = payload.get("tool_input") or {}
    area = area_of(call_in.get("prompt"))
    call = str(payload.get("tool_use_id") or "")
    if not area or not call or bare(call_in.get("subagent_type")) not in REVIEWERS:
        return ""
    for path in ledgers():
        if path.parent.parent.name.casefold() != area[0].casefold():
            continue
        led = read_ledger(path)
        scope = None if led["broken"] else next((s for s in scopes(led) if s.casefold() == area[1].casefold()), None)
        if scope:
            _file(coord, call).write_text(json.dumps({"code": code_mark(led, scope), "at": time.time_ns()}),
                                          encoding="utf-8")
            return ""
    return (f"AREA {area[0]}/{area[1]} names no unit of a review ledger, so this reading will not count. "
            f"Read {doc(LEDGER)}")
