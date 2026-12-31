"""At the end of a turn: go on while work of the run is open."""

import argparse
import contextlib
import json
import os
import re
import sys
import time
from pathlib import Path

import facts as runfacts
from binding import bound_run
from channel import cmd_gc
import hooklimit
from hooklimit import unchecked
from inflight import work_in_flight
from layout import open_milestones
from lifecycle import _reap_session
from names import TITLE
from pointers import doc
from repo import detect_base, home, root, work_state
from rounds import rounds_owed
from runs import holds
from sessions import liveness, sessions

# Blocks in a row before standing down; below the coding tool's own cap of consecutive blocks.

STOP_BLOCK_LIMIT = 6
# Quiet stops while work is in flight, bounded since a server or watcher never ends.
STOP_INFLIGHT_LIMIT = 8
def _scan_milestones(features: list[Path], idle: set = frozenset()) -> tuple[list[str], list[str], int]:
    """(open milestones, unticked task lines, ticked count) read from the files themselves.

    Progress is a task ticked, not the unticked total falling: two ticked and two filed is progress.
    """
    open_ms: list[str] = []
    unticked: list[str] = []
    ticked = 0
    for feature in features:
        if feature.name in idle:
            continue
        for ms in open_milestones(feature):
            try:
                text = ms.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            open_ms.append(f"{feature.name}/{ms.stem}")
            for line in text.splitlines():
                s = line.strip()
                if s.startswith("- [ ]") and not s.startswith("- [ ] <"):
                    unticked.append(f"{ms.stem}: {s[5:].strip()[:80]}")
                elif s.startswith("- [x]") or s.startswith("- [X]"):
                    ticked += 1
    return open_ms, unticked, ticked


def _housekeeping(r: Path, own: str) -> None:
    """Once a day: read messages and sessions whose work has landed leave the coordination folder."""
    mark = r / "read" / ".housekept"
    if mark.exists() and time.time() - mark.stat().st_mtime < 86400:
        return
    mark.write_text("", encoding="utf-8")
    with open(os.devnull, "w", encoding="utf-8") as quiet, contextlib.redirect_stdout(quiet):
        cmd_gc(argparse.Namespace(base=None))
        base = detect_base(None)
        for s in sessions(r):
            if s["orch"] != own and liveness(r, s["orch"]) == "stale" and not holds(home(), s["orch"]) \
                    and work_state(s.get("branch"), base) in ("merged", "gone"):
                _reap_session(r, s["orch"])
    known = {s["orch"] for s in sessions(r)}
    for f in [p for mark in (".sid-*", ".me-*", ".left-*") for p in r.glob(mark)]:
        if time.time() - f.stat().st_mtime > 14 * 86400 and f.read_text(encoding="utf-8").strip() not in known:
            f.unlink(missing_ok=True)


def cmd_stopcheck(args) -> None:
    """Stop hook: refuse to end the turn while milestone work is unfinished.

    Fails open on every error, and never blocks outside a run, or when dispatched work is still in
    flight (bounded), that cannot be told, nothing is unticked, or the ceiling of blocks without a
    ticked task is reached.
    """
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    try:
        hooklimit.quiet_outside(payload)
        if payload.get("agent_id"):
            return
        oid = bound_run(payload)
        if not oid:
            return
        r = root()

        inflight = work_in_flight(payload)
        if inflight is None:
            print(json.dumps(unchecked("stopcheck")))
            return

        quiet = r / "read" / f".stopcheck-wait-{oid}"
        if inflight:
            fingerprint = ",".join(sorted(inflight))
            waited, prev_fp = 0, None
            try:
                raw = quiet.read_text(encoding="utf-8").strip().split("\t", 1)
                waited = int(raw[0])
                if len(raw) > 1:
                    prev_fp = raw[1]
            except (FileNotFoundError, ValueError, IndexError):
                pass
            if prev_fp is not None and prev_fp != fingerprint:
                waited = 0
            if waited < STOP_INFLIGHT_LIMIT:
                quiet.write_text(f"{waited + 1}\t{fingerprint}", encoding="utf-8")
                return
            ceiling_hit = len(inflight)
        else:
            quiet.unlink(missing_ok=True)
            ceiling_hit = 0

        facts = runfacts.of(r, oid)
        if facts is None:
            return

        _housekeeping(r, oid)
        board = facts.board()
        if re.search(r"^NOW:\s*(HOLD|PAUSED)\b", board, re.M | re.I):
            return
        idle = facts.idle_features()
        open_ms, unticked, ticked = _scan_milestones(facts.features(), idle)
        unread = False
        try:
            owed, rounds_run = rounds_owed(facts.features(), idle)
        except Exception:
            owed, rounds_run, unread = [], 0, True
        unticked, ticked = unticked + owed, ticked + rounds_run
        state = r / "read" / f".stopcheck-{oid}"

        if not unticked:
            state.unlink(missing_ok=True)
            if unread:
                print(json.dumps(unchecked("stopcheck")))
            return
        limit = STOP_BLOCK_LIMIT

        count, prev, prev_ticked = 0, -1, -1
        try:
            raw = state.read_text(encoding="utf-8").strip().split(":")
            count, prev = int(raw[0]), int(raw[1])
            if len(raw) > 2:
                prev_ticked = int(raw[2])
        except (FileNotFoundError, ValueError, IndexError):
            pass

        if prev_ticked >= 0:
            progressed = ticked > prev_ticked
        else:
            progressed = len(unticked) < prev
        if progressed:
            count = 0

        if count < 0 and not progressed:
            state.write_text(f"-1:{len(unticked)}:{ticked}", encoding="utf-8")
            return

        if count >= limit:
            state.write_text(f"-1:{len(unticked)}:{ticked}", encoding="utf-8")
            print(json.dumps({"systemMessage":
                              f"{TITLE}: {len(unticked)} task(s) still open, but the "
                              f"continue-hook ceiling ({limit} stops with no task "
                              f"ticked) was reached, so it is standing down rather than looping. "
                              f"Ask it to go on, or to show what is open. Read {doc('RESUME.md')}. The hook "
                              f"re-arms by itself as soon as a task is ticked."}))
            return

        state.write_text(f"{count + 1}:{len(unticked)}:{ticked}", encoding="utf-8")
        more = f" (+{len(unticked) - 3} more)" if len(unticked) > 3 else ""
        lead = (f"{ceiling_hit} dispatched item(s) still look busy after {STOP_INFLIGHT_LIMIT} quiet "
                f"stops (a server or watcher does not count). ") if ceiling_hit else ""
        print(json.dumps({
            "decision": "block",
            "reason": (
                f"{lead}{len(unticked)} task(s) open: {'; '.join(t[:60] for t in unticked[:3])}{more}.\n"
                f"Go on with them, or ask the user with the asking tool. After a context loss "
                f"read {doc('RESUME.md')}"),
        }))
    except Exception as error:
        said = hooklimit.answer("stopcheck", hooklimit.broke(error))
        if said:
            print(json.dumps(said))
