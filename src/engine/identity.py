"""Refusing to act as another session when the id is only guessed from the directory."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from names import COMMAND
from sessions import live_session_ids, me_file, resolve_me_ex, sid_file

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


def _hook_orch_id(r: Path, payload: dict) -> str:
    """Which run this session is, at hook time: its own binding, then the directory's, then
    ORCH_ID. A directory's binding is never written to the session by itself."""
    sid = str(payload.get("session_id") or "").strip()
    if sid:
        f = sid_file(r, sid)
        if f.exists():
            oid = f.read_text(encoding="utf-8").strip()
            if oid:
                return oid

    f = me_file(r)
    if f.exists():
        oid = f.read_text(encoding="utf-8").strip()
        if oid:
            if sid:
                try:
                    (r / "read" / ".stopcheck-unbound").write_text(
                        f"{sid}\t{oid}\t{Path.cwd()}\n", encoding="utf-8")
                except OSError:
                    pass
            return oid

    return os.environ.get("ORCH_ID", "").strip()


def _ambiguous_binding(r: Path, payload: dict, oid: str) -> str | None:
    """Words to say when this session's id was guessed and is provably not its own."""
    sid = str(payload.get("session_id") or "").strip()
    if not sid or sid_file(r, sid).exists():
        return None

    live = live_session_ids(r)
    reason = None

    if oid not in live:
        reason = (f"'{oid}' IS NOT RUNNING (live right now: "
                  f"{', '.join(live) if live else 'none'})")

    if reason is None:
        try:
            for f in r.glob(".sid-*"):
                try:
                    if f.read_text(encoding="utf-8").strip() == oid:
                        reason = (f"'{oid}' is already bound to a DIFFERENT "
                                  f"session id")
                        break
                except OSError:
                    continue
        except OSError:
            return None

    if reason is None and len(live) > 1:
        reason = (f"{len(live)} sessions are live ({', '.join(live)}) and this "
                  f"one is unbound, so the directory cannot say which it is")

    if reason is None:
        return None

    return (
        f"{COMMAND}: THIS SESSION IS NOT BOUND, so the Stop hook just resolved "
        f"it to '{oid}' from the working directory -- and {reason}. "
        f"That id's milestone is NOT necessarily yours, so "
        f"the hook is standing down rather than deciding about someone else's work. "
        f"A restart hands a session a NEW session_id, which is how a previously "
        f"correct binding stops matching without anything reporting an error. "
        f"Fix it in one command, then continue:\n"
        f"    orch bind {sid} <YOUR-ORCH-ID>\n"
        f"Do NOT overwrite the directory key (.me-<cwd>) instead -- that would "
        f"make your hook work by breaking the other session's, which is currently "
        f"the one that is right."
    )
