"""Refusal kinds, the one-time exception, and the log of what was refused or said."""

import json
import re
import time
from pathlib import Path

from repo import root
from say import die
from sessions import resolve_me_ex
from store import read_json
from userwords import said

# `size` holds the reading limits of the files of a run.
KINDS = ("unread", "brief", "close", "wave", "release", "helper-git",
         "script-edit", "size", "lesson", "study", "leave")

LASTS = 600  # seconds an exception stays open
_STEPS = ("release", "wave")  # dropped when their step is refused for something else
_taken: list[tuple[Path, dict]] = []  # used by the step at hand


def _rows(coord: Path) -> list[dict]:
    """The open exceptions; one too old, or without its time, is none."""
    try:
        rows = [json.loads(l) for l in (coord / "allow.jsonl").read_text(encoding="utf-8").splitlines()
                if l.strip()]
        return [r for r in rows if not r.get("used") and time.time() - int(r.get("at") or 0) < LASTS]
    except (OSError, ValueError, TypeError, AttributeError):
        return []


def _save(coord: Path, rows: list[dict]) -> None:
    (coord / "allow.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")


def _wanted(coord: Path, who: str, kind: str) -> Path:
    return coord / f"wanted-{re.sub(r'[^a-zA-Z0-9_.-]', '_', who)}-{kind}.json"


def want(coord: Path, who: str, kind: str, target: str) -> None:
    """A step was refused: the next exception of its kind frees that step only."""
    _wanted(coord, who, kind).write_text(json.dumps({"for": target, "at": int(time.time())}), encoding="utf-8")


def allow(coord: Path, kind: str, reason: str, who: str) -> str:
    """Record one exception in place of any open one of its kind. Returns what alone it frees."""
    seen = read_json(_wanted(coord, who, kind), {})
    target = seen.get("for", "") if time.time() - seen.get("at", 0) < LASTS else ""
    rows = [r for r in _rows(coord) if (r.get("kind"), r.get("by")) != (kind, who)]
    _save(coord, rows + [{"kind": kind, "reason": reason, "by": who, "at": int(time.time()), "for": target}])
    log(coord, who, kind, "allow", reason)
    return target


def take_allow(coord: Path, kind: str, transcript: str, target: str = "") -> bool:
    """Use up one open exception of this kind, for this step, whose words are the user's own in this session."""
    rows = _rows(coord)
    fits = [r for r in rows if r.get("kind") == kind and r.get("for", "") in ("", target)]
    found = said(transcript, [str(r.get("reason")) for r in fits]) if fits else None
    if found is None:
        return False
    rows.remove(fits[found])
    _save(coord, rows)
    _taken.append((coord, fits[found]))
    return True


def forget_taken() -> None:
    """A new step begins: what earlier ones used stays used."""
    _taken.clear()


def give_back() -> None:
    """The step did not run, so what it took is open again."""
    while _taken:
        coord, row = _taken.pop()
        rows = _rows(coord)
        if row not in rows:
            _save(coord, rows + [row])


def drop(coord: Path, who: str, kinds: tuple = _STEPS) -> None:
    rows = _rows(coord)
    gone = [r for r in rows if r.get("by") in (who, "?") and r.get("kind") in kinds]
    if gone:
        _save(coord, [r for r in rows if r not in gone])
        log(coord, who, "allow", "dropped", ", ".join(sorted({r["kind"] for r in gone})))


def drop_unchecked(coord: Path, who: str) -> None:
    """A step that passed unchecked may have been the one: nothing recorded for it stays to free another."""
    drop(coord, who, tuple(k for k in KINDS if k != "leave"))


def open_allowances(coord: Path, who: str) -> list[str]:
    return [f"{r['kind']}, {max(1, int(LASTS - time.time() + r['at']) // 60)} min left"
            + (f", only: {r['for']}" if r.get("for") else f": {r.get('reason')}")
            for r in _rows(coord) if r.get("by") in (who, "?")]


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
    target = allow(r, args.kind, args.reason, who)
    print(f"allowed once: {args.kind} ({args.reason}), for {LASTS // 60} minutes"
          + (f", only: {target}" if target else ""))
