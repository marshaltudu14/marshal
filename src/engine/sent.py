"""What each reviewer was sent for: the area its brief names, and the code as it stood when it was sent."""

from __future__ import annotations

import json
import re
from pathlib import Path

from ledger import counts, ledgers, read_ledger, scope_state, scopes
from repo import git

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


def _file(coord: Path, sid: str) -> Path:
    return coord / "read" / f".sent-{sid}.json"


def marks(coord: Path, sid: str) -> dict:
    """{id of the dispatching call: the code mark at that moment} of one session."""
    try:
        return json.loads(_file(coord, sid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def mark(payload: dict, coord: Path, sid: str) -> None:
    """Keep the code an agent is sent to read; nothing for a brief that names no unit of a ledger."""
    if payload.get("tool_name") not in ("Agent", "Task"):
        return
    area = area_of((payload.get("tool_input") or {}).get("prompt"))
    call = str(payload.get("tool_use_id") or "")
    if not area or not call:
        return
    for path in ledgers():
        if path.parent.parent.name.casefold() != area[0].casefold():
            continue
        led = read_ledger(path)
        if led["broken"]:
            return
        scope = next((s for s in scopes(led) if s.casefold() == area[1].casefold()), None)
        if scope:
            kept = marks(coord, sid)
            kept[call] = code_mark(led, scope)
            _file(coord, sid).write_text(json.dumps(kept), encoding="utf-8")
        return
