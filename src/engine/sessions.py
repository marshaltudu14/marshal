"""Who is running: ids, heartbeats and the two bindings (by directory and by session id)."""

from __future__ import annotations

import os
import re
from pathlib import Path

from say import die
from store import now, read_json

STALE_AFTER = 300  # seconds without a heartbeat; generous, a wrong "dead" reaps live state

BEAT_EVERY = 60


def me_file(r: Path) -> Path:
    key = re.sub(r"[^A-Za-z0-9]", "", str(Path.cwd()))[-32:]
    return r / f".me-{key}"


def resolve_me_ex(r: Path, explicit: str | None = None) -> tuple[str | None, str]:
    """The id and where it came from: explicit, env, cwd, or none."""
    if explicit:
        return explicit, "explicit"
    env = os.environ.get("ORCH_ID")
    if env:
        return env, "env"
    f = me_file(r)
    if f.exists():
        oid = f.read_text(encoding="utf-8").strip()
        if oid:
            return oid, "cwd"
    return None, "none"


def resolve_me(r: Path, explicit: str | None = None) -> str:
    oid, _source = resolve_me_ex(r, explicit)
    if oid is None:
        die("no orchestrator id - run 'orch init <slug>', pass it, or set ORCH_ID")
    return oid


def sessions(r: Path) -> list[dict]:
    out = []
    for f in sorted((r / "sessions").glob("*.json")):
        s = read_json(f, None)
        if s:
            out.append(s)
    return out


def session_path(r: Path, oid: str) -> Path:
    return r / "sessions" / f"{oid}.json"


def liveness(r: Path, oid: str) -> str:
    """live | stale | none. 'none' means no heartbeat file at all."""
    hb = read_json(r / "heartbeat" / f"{oid}.json", None)
    if not hb:
        return "none"
    return "live" if now() - hb.get("epoch", 0) <= STALE_AFTER else "stale"


def live_session_ids(r: Path) -> list[str]:
    return sorted(s["orch"] for s in sessions(r) if liveness(r, s["orch"]) == "live")


def sid_file(r: Path, session_id: str) -> Path:
    key = re.sub(r"[^A-Za-z0-9]", "", session_id)[-40:]
    return r / f".sid-{key}"
