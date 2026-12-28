"""A lease between sessions; mkdir is the mutex."""

from repo import root
from say import die
from sessions import liveness, resolve_me
from store import iso, now, read_json, rmtree, write_json

def cmd_lock(args) -> None:
    r = root()
    d = r / "locks" / args.name
    if args.action == "status":
        if not d.exists():
            print(f"{args.name}: free")
            return
        info = read_json(d / "holder.json", {})
        print(f"{args.name}: {info.get('orch','?')} since {info.get('iso','?')} "
              f"- {info.get('note','')}")
        q = read_json(d / "queue.json", [])
        for item in q:
            print(f"  queued: {item.get('orch')} - {item.get('note','')}")
        return

    oid = resolve_me(r, None)
    if args.action == "acquire":
        try:
            d.mkdir()
        except FileExistsError:
            info = read_json(d / "holder.json", {})
            holder = info.get("orch", "?")
            if holder == oid:
                print("ALREADY HELD by you")
                return
            q = read_json(d / "queue.json", [])
            if not any(i.get("orch") == oid for i in q):
                q.append({"orch": oid, "iso": iso(), "note": args.note or ""})
                write_json(d / "queue.json", q)
            print(f"QUEUED behind {holder} (position {len(q)})")
            if liveness(r, holder) == "stale":
                print(f"  NOTE: holder {holder} is not running - "
                      f"verify, then 'orch lock steal {args.name}'")
            raise SystemExit(1)
        write_json(d / "holder.json",
                   {"orch": oid, "iso": iso(), "epoch": now(), "note": args.note or ""})
        print(f"ACQUIRED {args.name} by {oid}")
    elif args.action == "release":
        if not d.exists():
            print(f"{args.name} not held")
            return
        info = read_json(d / "holder.json", {})
        if info.get("orch") != oid:
            die(f"{args.name} held by {info.get('orch')}, not you - "
                f"never force-release another session's lock")
        rmtree(d)
        print(f"RELEASED {args.name}")
    elif args.action == "steal":
        if not d.exists():
            print(f"{args.name} not held")
            return
        info = read_json(d / "holder.json", {})
        holder = info.get("orch", "?")
        if liveness(r, holder) == "live":
            die(f"{args.name} holder {holder} is LIVE - a held lease is never taken by force")
        write_json(d / "holder.json", {
            "orch": oid, "iso": iso(), "epoch": now(),
            "note": f"reclaimed from {holder} (heartbeat {liveness(r, holder)})",
        })
        print(f"RECLAIMED {args.name} from {holder}")
