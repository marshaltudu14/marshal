"""What sessions claim from each other: shared surfaces, rulings, files and the merge order."""

import os
import re
from pathlib import Path

from repo import git, root
from say import die, unmangle
from sessions import liveness, me_file, resolve_me, session_path, sessions, sid_file
from store import append_line, iso, now, read_json, write_json
from channel import channel

def cmd_claim(args) -> None:
    r = root()
    oid = resolve_me(r, None)
    value = unmangle(args.value)
    s = read_json(session_path(r, oid), {})
    f = r / "contracts.json"
    claims = read_json(f, [])
    clash = [c for c in claims
             if c["kind"] == args.kind and c["value"] == value and c["orch"] != oid]
    claims.append({"iso": iso(), "epoch": now(), "orch": oid,
                   "branch": s.get("branch", ""), "kind": args.kind,
                   "value": value, "note": args.note or ""})
    write_json(f, claims)
    if clash:
        print("*** CONTESTED - already claimed:")
        for c in clash:
            print(f"    {c['iso']} | {c['orch']} | {c['branch']} | "
                  f"{c['kind']} | {c['value']} | {c['note']}")
        print("*** Resolve with the holder BEFORE dispatching.")
        print("*** This collision class merges CLEAN - git will never show it to you.")
        raise SystemExit(1)
    print(f"claimed {args.kind} {value}")


def cmd_contracts(args) -> None:
    claims = read_json(root() / "contracts.json", [])
    if not claims:
        print("(none)")
    for c in claims:
        print(f"{c['iso']} | {c['orch']} | {c['branch']} | "
              f"{c['kind']} | {c['value']} | {c['note']}")


def cmd_decide(args) -> None:
    r = root()
    oid = resolve_me(r, None)
    f = r / "decisions.json"
    ds = read_json(f, [])
    ds.append({"iso": iso(), "epoch": now(), "orch": oid,
               "scope": args.scope, "text": args.text})
    write_json(f, ds)
    ts = now()
    append_line(channel(r), {
        "id": f"M{ts}-{os.getpid()}", "epoch": ts, "iso": iso(ts),
        "type": "FYI", "frm": oid, "to": "ALL",
        "re": f"DECISION({args.scope})", "body": args.text,
    })
    print("recorded and broadcast to every session.")
    print("This is a STAGING BUFFER: once the repo's own docs record it, "
          "'orch promote <n>' takes it out.")


def cmd_decisions(args) -> None:
    ds = read_json(root() / "decisions.json", [])
    if not ds:
        print("(none)")
    for i, d in enumerate(ds, 1):
        print(f"{i}. [{d['scope']}] {d['text']}   ({d['orch']}, {d['iso']})")


def cmd_promote(args) -> None:
    r = root()
    f = r / "decisions.json"
    ds = read_json(f, [])
    if not 1 <= args.n <= len(ds):
        die(f"no decision #{args.n} (there are {len(ds)})")
    gone = ds.pop(args.n - 1)
    write_json(f, ds)
    print(f"promoted out of the buffer: [{gone['scope']}] {gone['text']}")
    print("Confirm it is now written into the project's durable docs and committed -")
    print("the coordination directory is not where product truth lives.")


def _prefix(pattern: str) -> str:
    return re.sub(r"\*+$", "", pattern).rstrip("/")


def cmd_overlap(args) -> None:
    r = root()
    oid = resolve_me(r, args.orch)
    mine = read_json(session_path(r, oid), {}).get("files", [])
    if not mine:
        print(f"no files declared for {oid} - declare them before dispatching")
        return
    hits = 0
    for s in sessions(r):
        if s["orch"] == oid:
            continue
        for a in mine:
            for b in s.get("files", []):
                pa, pb = _prefix(a), _prefix(b)
                if not pa or not pb:
                    continue
                if pa.startswith(pb) or pb.startswith(pa):
                    hits += 1
                    print(f"OVERLAP  {s['orch']} ({liveness(r, s['orch'])}, "
                          f"branch {s.get('branch','')})")
                    print(f"    mine  : {a}")
                    print(f"    theirs: {b}")
    if not hits:
        print("no declared file overlap with any other session")
        print("NOTE: file overlap is the EASY class. Check 'orch contracts' too -")
        print("      routes, migration slots and contract shapes collide WITHOUT a git conflict.")
        return
    print("\nResolve before dispatching: 'orch send <them> CONFLICT ...' and get an ACK,")
    print("or queue behind them. After dispatch you have code built on the assumption.")
    raise SystemExit(1)


def cmd_mergeq(args) -> None:
    r = root()
    f = r / "mergequeue.json"
    q = read_json(f, [])
    if args.action == "list":
        waiting = [i for i in q if i["status"] == "waiting"]
        if not waiting:
            print("(queue empty)")
        for i in waiting:
            print(f"{i['iso']} | {i['orch']} | {i['branch']} | {i['surface']}")
        return
    oid = resolve_me(r, None)
    if args.action == "add":
        s = read_json(session_path(r, oid), {})
        ahead = [i for i in q if i["surface"] == args.surface and i["status"] == "waiting"]
        q.append({"iso": iso(), "orch": oid, "branch": s.get("branch", ""),
                  "surface": args.surface, "status": "waiting"})
        write_json(f, q)
        print(f"queued for '{args.surface}' with {len(ahead)} ahead of you")
        if ahead:
            print("  Land those first, then rebase onto the ACTUALLY merged result "
                  "and revalidate there.")
    else:
        for i in q:
            if i["orch"] == oid and i["status"] == "waiting":
                i["status"] = "merged"
        write_json(f, q)
        print(f"marked merged for {oid}")


def overlap_remark(r: Path, path: str, sid: str) -> str:
    """One remark about a file another live session declared, once per file and session."""
    me = ""
    f = sid_file(r, sid) if sid and sid_file(r, sid).exists() else me_file(r)
    if f.exists():
        me = f.read_text(encoding="utf-8").strip()
    if not path or not me:
        return ""
    top = git("rev-parse", "--show-toplevel")
    rel = str(Path(path).resolve())
    if top:
        try:
            rel = str(Path(path).resolve().relative_to(Path(top).resolve()))
        except ValueError:
            pass
    rel = rel.replace("\\", "/")
    who = []
    for s in sessions(r):
        if s["orch"] == me or liveness(r, s["orch"]) != "live":
            continue
        if any(pre and (rel.startswith(pre) or pre.startswith(rel))
               for pre in map(_prefix, s.get("files", []))):
            who.append(s["orch"])
    if not who:
        return ""
    memory = r / "read" / f".overlap-{re.sub(r'[^A-Za-z0-9]', '', sid or me)}"
    cause = f"{rel}|{','.join(sorted(who))}"
    said = memory.read_text(encoding="utf-8").split("\n") if memory.exists() else []
    if cause in said:
        return ""
    memory.write_text("\n".join((said + [cause])[-200:]), encoding="utf-8")
    return (f"'{rel}' is declared by the live session {', '.join(who)}: check 'orch contracts' "
            f"and send it a CONFLICT before relying on a shape you did not agree.")
