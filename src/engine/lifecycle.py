"""A session's life: init, register, heartbeat, who, bind, sweep, reap."""

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import binding
import runs
from starthooks import shim
from channel import channel, cmd_open, outstanding, read_pos, set_read_pos
from claims import cmd_contracts, cmd_decisions, cmd_mergeq
from repo import detect_base, home, root, work_state
from say import die
from sessions import (BEAT_EVERY, STALE_AFTER, liveness, me_file, resolve_me, session_path,
                      sessions, sid_file)
from store import append_line, iso, now, read_json, read_lines, rmtree, write_json

def cmd_init(args) -> None:
    r = root()
    if not args.slug:
        print(r)
        return
    top = home()
    if top:
        runs.check(top)
    oid = args.slug if args.slug.startswith("ORCH-") else \
        f"ORCH-{args.slug}-{time.strftime('%H%M', time.gmtime())}"
    p = session_path(r, oid)
    if not p.exists():
        write_json(p, {
            "orch": oid, "started": iso(), "status": "starting",
            "branch": "", "worktree": str(Path.cwd()), "task": "",
            "files": [], "base_sync": "", "updated": iso(),
        })

    mf = me_file(r)
    if mf.exists():
        held = mf.read_text(encoding="utf-8").strip()
        if held and held != oid:
            lv = liveness(r, held)
            if lv == "live" and not os.environ.get("ORCH_ID"):
                die(
                    f"this directory is already bound to {held}, which is LIVE "
                    f"right now. Refusing to steal it for {oid} -- that would "
                    f"silently break {held}'s cwd-derived commands.\n"
                    f"  If {held} is truly done, sweep it first: "
                    f"'ORCH_ID={held} orch sweep'.\n"
                    f"  If you ARE {held} continuing this session, pass "
                    f"'ORCH_ID={held}' instead of minting a new id."
                )
            if lv == "live":
                print(f"orch: reclaiming this directory from {held} "
                      f"(LIVE, but ORCH_ID was explicitly set) for {oid}",
                      file=sys.stderr)
            elif lv != "none":
                print(f"orch: reclaiming this directory from {held} "
                      f"({lv}, not live) for {oid}", file=sys.stderr)
    mf.write_text(oid, encoding="utf-8")
    binding.take_up(r, oid)
    shim()
    if not (r / "read" / oid).exists():
        set_read_pos(r, oid, 0)
    if top:
        for line in runs.start(top, oid):
            print(line, file=sys.stderr)
    print(oid)


def cmd_register(args) -> None:
    r = root()
    oid = resolve_me(r, args.orch)
    p = session_path(r, oid)
    s = read_json(p, None)
    if s is None:
        die(f"unknown session {oid} - run 'orch init <slug>' first")
    for key, val in (("branch", args.branch), ("worktree", args.worktree),
                     ("task", args.task), ("status", args.status),
                     ("base_sync", args.base), ("notes", args.notes)):
        if val is not None:
            s[key] = val
    if args.files is not None:
        s["files"] = [f for f in re.split(r"[|,]", args.files) if f.strip()]
    s["updated"] = iso()
    write_json(p, s)
    print(f"registered {oid}")


def cmd_heartbeat(args) -> None:
    r = root()
    oid = resolve_me(r, args.orch)
    hb = r / "heartbeat" / f"{oid}.json"

    if args.action == "start":
        cur = read_json(hb, None)
        if cur and now() - cur.get("epoch", 0) <= STALE_AFTER:
            print(f"heartbeat already live for {oid}")
            return
        kwargs = {}
        if os.name == "nt":
            kwargs["creationflags"] = 0x00000008 | 0x08000000
        else:
            kwargs["start_new_session"] = True
        proc = subprocess.Popen(
            [sys.executable, str(Path(__file__).resolve().with_name("main.py")), "_beat", oid],
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, cwd=str(Path.cwd()), **kwargs,
        )
        print(f"heartbeat started for {oid} (pid {proc.pid})")
    elif args.action == "stop":
        cur = read_json(hb, None)
        if cur and cur.get("pid"):
            try:
                os.kill(int(cur["pid"]), 9)
            except (OSError, ValueError):
                pass
        hb.unlink(missing_ok=True)
        print(f"heartbeat stopped for {oid}")
    else:
        write_json(hb, {"epoch": now(), "iso": iso(), "pid": os.getpid()})
        print(f"beat {oid}")


def cmd__beat(args) -> None:
    """Detached loop. Its lifetime is the session's: that is the signal."""
    r = root()
    hb = r / "heartbeat" / f"{args.orch}.json"
    while True:
        if not session_path(r, args.orch).exists():
            hb.unlink(missing_ok=True)
            return
        write_json(hb, {"epoch": now(), "iso": iso(), "pid": os.getpid()})
        time.sleep(BEAT_EVERY)


def cmd_who(args) -> None:
    r = root()
    msgs = read_lines(channel(r))
    print("SESSIONS")
    ss = sessions(r)
    if not ss:
        print("  (none)")
    for s in ss:
        oid = s["orch"]
        lv = liveness(r, oid)
        since = read_pos(r, oid)
        unread = sum(1 for m in msgs
                     if m.get("epoch", 0) > since and m.get("frm") != oid)
        print(f"  {oid:<22} {lv:<6} branch={s.get('branch',''):<26} "
              f"status={s.get('status',''):<14} unread={unread}")
        if s.get("task"):
            print(f"      task : {s['task']}")
        if s.get("worktree"):
            print(f"      tree : {s['worktree']}")
        if s.get("files"):
            print(f"      files: {' '.join(s['files'])}")
    print("\nLOCKS")
    held = [d for d in (r / "locks").iterdir() if d.is_dir()] if (r / "locks").exists() else []
    held = [d for d in held if not d.name.startswith(".")]
    if not held:
        print("  (none held)")
    for d in held:
        info = read_json(d / "holder.json", {})
        print(f"  {d.name:<14} {info.get('orch','?')} since {info.get('iso','?')} "
              f"- {info.get('note','')}")


def cmd_bind(args) -> None:
    """Bind a run's id to a session id, so two runs sharing a directory are not confused."""
    r = root()
    oid = resolve_me(r, args.orch)
    f = sid_file(r, args.session)
    f.write_text(oid, encoding="utf-8")
    print(f"bound {oid} -> session {args.session}")
    print(f"  {f}")


def _reap_session(r: Path, oid: str) -> None:
    top = home()
    if top:
        runs.close(top, oid)
    session_path(r, oid).unlink(missing_ok=True)
    binding.end(r, oid)
    (r / "heartbeat" / f"{oid}.json").unlink(missing_ok=True)
    (r / "read" / oid).unlink(missing_ok=True)
    for d in (r / "locks").iterdir():
        if d.is_dir() and read_json(d / "holder.json", {}).get("orch") == oid:
            rmtree(d)


def cmd_reap(args) -> None:
    r = root()
    base = detect_base(args.base)
    print(f"base: {base or '<none detected - pass it explicitly for accurate verdicts>'}\n")
    for s in sessions(r):
        oid, br = s["orch"], s.get("branch", "")
        lv, ws = liveness(r, oid), work_state(s.get("branch"), base)

        if lv == "none":
            print(f"{oid:<22} LEGACY   branch={br:<26} work={ws:<9} "
                  f"-> no heartbeat. Treat as POSSIBLY LIVE.")
            print(f"{'':<24}Ask it to adopt the protocol; never reap on this alone.")
            continue

        if lv == "live" and (ws in ("unmerged", "unknown") or home() and runs.holds(home(), oid)):
            print(f"{oid:<22} LIVE     branch={br:<26} work={ws:<9} -> leave alone")
        elif lv == "live":
            print(f"{oid:<22} LEAKED   branch={br:<26} work={ws:<9} "
                  f"-> owner should sweep; pinging it")
            if args.apply:
                ts = now()
                append_line(channel(r), {
                    "id": f"M{ts}-{os.getpid()}", "epoch": ts, "iso": iso(ts),
                    "type": "FYI", "frm": "orch-gc", "to": oid, "re": "leaked-session",
                    "body": "Your work has landed but your session state is still "
                            "registered. Run 'orch sweep'.",
                })
        elif ws in ("merged", "gone") and home() and runs.holds(home(), oid):
            print(f"{oid:<22} HELD     branch={br:<26} work={ws:<9} -> its run still has open work or a "
                  f"recent Board; its owner sweeps it")
        elif ws in ("merged", "gone"):
            print(f"{oid:<22} DEAD     branch={br:<26} work={ws:<9} "
                  f"-> reap (work landed, nothing lost)")
            if args.apply:
                _reap_session(r, oid)
                print(f"{'':<24}reaped")
        elif ws == "unmerged":
            print(f"{oid:<22} ORPHANED branch={br:<26} work={ws:<9} "
                  f"*** NEVER auto-delete ***")
            print(f"{'':<24}tree: {s.get('worktree','<unknown>')}")
            print(f"{'':<24}Unmerged commits exist and nobody is running. Escalate to")
            print(f"{'':<24}the user: adopt the branch, or confirm it is abandoned.")
        else:
            print(f"{oid:<22} UNCLEAR  branch={br:<26} work={ws:<9} "
                  f"-> verify the branch by hand before acting")
    if not args.apply:
        print("\n(dry run - add --apply to reap DEAD sessions; ORPHANED is never touched)")


def cmd_sweep(args) -> None:
    r = root()
    oid = resolve_me(r, args.orch)
    base = detect_base(args.base)
    s = read_json(session_path(r, oid), {})
    ws = work_state(s.get("branch"), base)

    if ws == "unmerged":
        print(f"REFUSING to sweep {oid}: branch '{s.get('branch')}' still has "
              f"unmerged commits.")
        print("Leaving this session registered is the ONLY signal that unlanded "
              "work exists.")
        print("Report it, then sweep once it has landed or been abandoned deliberately.")
        raise SystemExit(1)

    open_to_me = [m for m in outstanding(read_lines(channel(r))) if m.get("to") == oid]
    if open_to_me:
        print(f"WARNING: {len(open_to_me)} question(s) addressed to you are still "
              f"unanswered:")
        for m in open_to_me:
            print(f"  {m['id']}  from {m['frm']}: {m.get('re','')}")
        print("Answer them before you go, or the asker never learns the answer.\n")

    hb = read_json(r / "heartbeat" / f"{oid}.json", None)
    if hb and hb.get("pid"):
        try:
            os.kill(int(hb["pid"]), 9)
        except (OSError, ValueError):
            pass
    _reap_session(r, oid)
    me_file(r).unlink(missing_ok=True)
    print(f"swept {oid}")
    if not sessions(r):
        print("no sessions remain - orchestration state is clean")


def cmd_status(args) -> None:
    cmd_who(args)
    r = root()
    print("\nMERGE QUEUE")
    cmd_mergeq(argparse.Namespace(action="list", surface=None))
    print("\nCONTRACTS")
    cmd_contracts(args)
    print("\nDECISIONS")
    cmd_decisions(args)
    print("\nOUTSTANDING QUESTIONS")
    cmd_open(args)
