"""Refusal kinds, the one-time exception, and the log of what was refused or said."""

import json
import time
from pathlib import Path

from repo import root
from say import die
from sessions import resolve_me_ex
from userwords import said

# `size` holds the reading limits of the files of a run.
KINDS = ("unread", "brief", "close", "wave", "release", "helper-git",
         "script-edit", "size", "lesson", "leave")

def allow(coord: Path, kind: str, reason: str, who: str) -> None:
    _append(coord / "allow.jsonl", {"kind": kind, "reason": reason, "by": who,
                                    "at": int(time.time()), "used": False})
    log(coord, who, kind, "allow", reason)


def take_allow(coord: Path, kind: str, transcript: str) -> bool:
    """Use up one recorded exception of this kind whose words are the user's own in this session."""
    path = coord / "allow.jsonl"
    try:
        rows = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    except (OSError, ValueError):
        return False
    unused = [row for row in rows if row.get("kind") == kind and not row.get("used")]
    found = said(transcript, [str(row.get("reason")) for row in unused]) if unused else None
    if found is None:
        return False
    unused[found]["used"] = True
    path.write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    return True


def _append(path: Path, row: dict) -> None:
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")


def log(coord: Path, oid: str, rule: str, what: str, text: str) -> None:
    try:
        path = coord / "gates.log"
        if path.is_file() and path.stat().st_size > 512 * 1024:
            path.write_bytes(path.read_bytes()[-256 * 1024:].split(b"\n", 1)[-1])
        _append(path, {"at": time.strftime("%Y-%m-%dT%H:%M", time.gmtime()), "orch": oid,
                       "rule": rule, "what": what, "text": text[:200]})
    except OSError:
        pass


def cmd_allow(args) -> None:
    """Record the user's word: one call of this kind passes, once it is found in what they wrote."""
    if args.kind not in KINDS:
        die(f"unknown kind. One of: {', '.join(KINDS)}")
    if len(args.reason.strip()) < (4 if args.kind == "leave" else 8):
        die("say why: the user's own words")
    r = root()
    who = resolve_me_ex(r, args.orch)[0] or "?"
    allow(r, args.kind, args.reason, who)
    print(f"allowed once: {args.kind} ({args.reason})")
