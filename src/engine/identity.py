"""Refusing to act as another session when the id is only guessed from the directory."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from sessions import live_session_ids, liveness, me_file, resolve_me_ex

CWD_DERIVED_CMDS = {
    "register", "heartbeat", "send", "inbox", "drain", "chat", "ack",
    "monitor-cmd", "lock", "claim", "decide", "overlap", "mergeq", "sweep",
    "bind",
}
_READ_ONLY_ACTIONS = {("lock", "status"), ("mergeq", "list")}
READONLY_CMDS = {"inbox", "chat", "monitor-cmd", "overlap"}


def check_identity_guard(r: Path, cmd: str, args: argparse.Namespace) -> None:
    """Refuse (a command that writes) or warn (one that reads) when the id came from the
    directory and names a session that is not running, or two or more sessions are live."""
    if cmd not in CWD_DERIVED_CMDS:
        return
    if (cmd, getattr(args, "action", None)) in _READ_ONLY_ACTIONS:
        return
    explicit = getattr(args, "orch", None)
    oid, source = resolve_me_ex(r, explicit)
    if source != "cwd":
        return
    live = live_session_ids(r)

    # A run that has never beaten is not a dead one: with nobody else running, it is the one starting.
    starting = cmd == "bind" or (cmd, getattr(args, "action", None)) == ("heartbeat", "start")
    if starting and not live and liveness(r, oid) == "none":
        return

    stale = oid not in live
    if not stale and len(live) <= 1:
        return

    mutating = cmd not in READONLY_CMDS
    who = ", ".join(live) if live else "none"
    lines = [
        f"orch: {'REFUSING to run' if mutating else 'WARNING: running'} "
        f"'{cmd}' as {oid}.",
        "  That id came from the current directory, not from you:",
        f"    {me_file(r)}",
    ]
    if stale:
        lines.append(
            f"  and {oid} IS NOT RUNNING -- live right now: {who}.")
        lines.append(
            "  Nothing reaps these files, so a directory keeps naming whoever "
            "claimed it last, however long ago they exited,")
    else:
        lines.append(f"  {len(live)} sessions are live right now ({who}),")
    if mutating:
        lines.append(
            "  so acting on it would silently rewrite a DEAD session's state."
            if stale else
            "  so the directory cannot say which one you are -- and acting as "
            "the wrong one silently rewrites another session's state.")
        lines.append("  Re-run with your own id asserted, e.g.:")
        lines.append(f"    ORCH_ID=<your-ORCH-id> orch {cmd} ...")
    else:
        lines.append(
            "  so this would read a dead session's state as yours. Set ORCH_ID "
            "(or pass --orch) to your own id."
            if stale else
            "  so the directory cannot say which one you are. Set ORCH_ID "
            "(or pass --orch) once you know which session you are.")
    print("\n".join(lines), file=sys.stderr)
    if mutating:
        raise SystemExit(1)
