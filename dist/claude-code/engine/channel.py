"""The shared channel: send, read, answer, search and retire messages."""

import json
import os
import re
import sys
from pathlib import Path

from repo import detect_base, root, work_state
from say import die
from sessions import liveness, resolve_me, session_path, sessions
from store import append_line, iso, now, read_json, read_lines, write_json

GC_GRACE = 120
ARCHIVE_KEEP = 300
CHAT_DEFAULT = 15
REPLY_OWED = {"ASK", "CLAIM", "CONFLICT", "HANDOFF"}
TYPES = REPLY_OWED | {"FYI", "ACK", "REPLY"}


def channel(r: Path) -> Path:
    return r / "channel.jsonl"


def archive(r: Path) -> Path:
    return r / "archive.jsonl"


def read_pos(r: Path, oid: str) -> int:
    p = r / "read" / oid
    try:
        return int(p.read_text(encoding="utf-8").strip())
    except (FileNotFoundError, ValueError):
        return 0


def set_read_pos(r: Path, oid: str, epoch: int) -> None:
    (r / "read" / oid).write_text(str(epoch), encoding="utf-8")


def fmt_msg(m: dict, me: str = "") -> str:
    who = "you" if m.get("frm") == me else m.get("frm", "?")
    head = f"[{m.get('type')}] {who} -> {m.get('to')}  ({m.get('id')})  {m.get('re','')}"
    body = m.get("body", "").rstrip()
    if body:
        body = "\n".join("    " + ln for ln in body.splitlines())
        return head + "\n" + body
    return head


def acked_ids(msgs: list[dict]) -> set[str]:
    return {m.get("re") for m in msgs if m.get("type") in ("ACK", "REPLY")}


def outstanding(msgs: list[dict]) -> list[dict]:
    done = acked_ids(msgs)
    return [m for m in msgs if m.get("type") in REPLY_OWED and m.get("id") not in done]


def cmd_send(args) -> None:
    r = root()
    frm = resolve_me(r, None)
    if args.type not in TYPES:
        die(f"type must be one of {'|'.join(sorted(TYPES))}")
    if args.to != "ALL" and not session_path(r, args.to).exists():
        print(f"orch: warning - {args.to} has no session file; posting anyway",
              file=sys.stderr)
    body = "" if sys.stdin.isatty() else sys.stdin.read().rstrip()
    ts = now()
    msg = {"id": f"M{ts}-{os.getpid()}", "epoch": ts, "iso": iso(ts),
           "type": args.type, "frm": frm, "to": args.to,
           "re": args.subject, "body": body}
    append_line(channel(r), msg)
    if args.type in REPLY_OWED:
        print(f"{msg['id']} -> {args.to} ({args.type}) - REPLY OWED. "
              f"It stays on the channel until ACKed.")
    else:
        print(f"{msg['id']} -> {args.to} ({args.type})")


def cmd_inbox(args) -> None:
    r = root()
    oid = resolve_me(r, args.orch)
    msgs = read_lines(channel(r))
    since = 0 if args.all else read_pos(r, oid)
    shown = [m for m in msgs
             if m.get("epoch", 0) > since and m.get("frm") != oid]
    if not shown:
        print("(nothing new)")
    for m in shown:
        if m.get("to") == oid:
            mark = ">> "
        elif m.get("to") == "ALL":
            mark = "*  "
        else:
            mark = "   "
        print(mark + fmt_msg(m, oid).replace("\n", "\n   "))
    if getattr(args, "_mark", False) and msgs:
        set_read_pos(r, oid, max(m.get("epoch", 0) for m in msgs))


def cmd_drain(args) -> None:
    args._mark = True
    args.all = False
    cmd_inbox(args)


def cmd_chat(args) -> None:
    r = root()
    me = ""
    try:
        me = resolve_me(r, None)
    except SystemExit:
        pass
    live = read_lines(channel(r))
    arch = read_lines(archive(r))
    n = 0 if args.count == "all" else int(args.count)

    if n == 0 or len(live) < n:
        take = 0 if n == 0 else max(0, n - len(live))
        older = arch if take == 0 else arch[-take:]
        if older:
            print(f"--- earlier (archived; {len(arch)} total) ---")
            for m in older:
                print(fmt_msg(m, me) + "\n")
            print("--- live ---")

    for m in (live if n == 0 else live[-n:]):
        print(fmt_msg(m, me) + "\n")

    total = len(live) + len(arch)
    if n and total > n:
        print(f"(showing ~{n} of {total}; 'chat 50' or 'chat all' for more, "
              f"'search <pattern>' to find something specific)")
    open_msgs = outstanding(live)
    print("--- outstanding (awaiting a reply) ---")
    if not open_msgs:
        print("(nothing outstanding - every question has been answered)")
    for m in open_msgs:
        age = (now() - m.get("epoch", 0)) // 60
        stale = liveness(r, m.get("to", "")) if m.get("to") != "ALL" else "—"
        note = "  <- recipient is not running" if stale == "stale" else ""
        print(f"  {m['id']}  {m['frm']} -> {m['to']}  {m.get('re','')} "
              f"({age}m unanswered){note}")


def cmd_search(args) -> None:
    r = root()
    pat = re.compile(args.pattern, re.IGNORECASE)
    hit = False
    for label, path in (("live", channel(r)), ("archived", archive(r))):
        found = [m for m in read_lines(path)
                 if pat.search(json.dumps(m, ensure_ascii=False))]
        if found:
            hit = True
            print(f"-- {label} --")
            for m in found:
                print(fmt_msg(m) + "\n")
    if not hit:
        print(f"(no message matches '{args.pattern}')")


def cmd_open(args) -> None:
    r = root()
    open_msgs = outstanding(read_lines(channel(r)))
    if not open_msgs:
        print("(nothing outstanding - every question has been answered)")
        return
    for m in open_msgs:
        age = (now() - m.get("epoch", 0)) // 60
        print(f"{m['id']}  [{m['type']}]  {m['frm']} -> {m['to']}  "
              f"{m.get('re','')}  ({age}m unanswered)")


def cmd_ack(args) -> None:
    r = root()
    msgs = read_lines(channel(r))
    orig = next((m for m in msgs if m.get("id") == args.msgid), None)
    if orig is None:
        die(f"no message {args.msgid} on the live channel (already retired, or wrong id)")
    frm = resolve_me(r, None)
    ts = now()
    note = args.note or "acknowledged"
    append_line(channel(r), {
        "id": f"M{ts}-{os.getpid()}", "epoch": ts, "iso": iso(ts),
        "type": "ACK", "frm": frm, "to": orig.get("frm"),
        "re": args.msgid, "body": note,
    })
    print(f"ACKed {args.msgid} -> {orig.get('frm')}")


def cmd_monitor_cmd(args) -> None:
    r = root()
    oid = resolve_me(r, args.orch)
    print(f'tail -n 0 -F "{channel(r)}" 2>/dev/null | '
          f'"{sys.executable}" -u "{Path(__file__).resolve().with_name("main.py")}" fmt --me "{oid}"')


def cmd_fmt(args) -> None:
    """Render tailed lines as one readable line per message."""
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            m = json.loads(line)
        except json.JSONDecodeError:
            continue
        if m.get("frm") == args.me:
            continue
        tag = "YOU" if m.get("to") == args.me else m.get("to", "")
        print(f"@MSG {m.get('type')} from {m.get('frm')} to {tag}: "
              f"{m.get('re','')} [{m.get('id')}]", flush=True)


def cmd_gc(args) -> None:
    r = root()
    base = detect_base(args.base)
    live, raw = [], {}
    for text in _raw_lines(channel(r)):
        try:
            message = json.loads(text)
        except json.JSONDecodeError:
            continue
        live.append(message)
        raw[id(message)] = text

    live_ids = [s["orch"] for s in sessions(r) if liveness(r, s["orch"]) == "live"]
    floor = min((read_pos(r, i) for i in live_ids), default=0)
    cutoff = min(floor, now() - GC_GRACE)

    done = acked_ids(live)
    keep, retire = [], []
    for m in live:
        if m.get("type") in REPLY_OWED:
            (retire if m.get("id") in done else keep).append(m)
        else:
            (keep if m.get("epoch", 0) > cutoff else retire).append(m)

    if retire:
        arch = read_lines(archive(r)) + retire
        arch = arch[-ARCHIVE_KEEP:]
        tmp = archive(r).with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(m, separators=(",", ":")) + "\n" for m in arch),
                       encoding="utf-8")
        tmp.replace(archive(r))
        tmp2 = channel(r).with_suffix(".tmp")
        tmp2.write_text("".join(raw[id(m)] + "\n" for m in keep),
                        encoding="utf-8")
        tmp2.replace(channel(r))
        print(f"channel: {len(live)} -> {len(keep)} messages ({len(retire)} archived)")
    else:
        print("channel: nothing to retire")

    cf = r / "contracts.json"
    claims = read_json(cf, [])
    if claims:
        kept = [c for c in claims
                if not (c.get("branch") and work_state(c["branch"], base) in ("merged", "gone"))]
        if len(kept) != len(claims):
            write_json(cf, kept)
            print(f"contracts: {len(claims) - len(kept)} claim(s) released "
                  f"(branch merged or gone)")
        else:
            print("contracts: all claims still live")

    ds = read_json(r / "decisions.json", [])
    if ds:
        print(f"decisions: {len(ds)} ruling(s) staged here - promote any the repo's")
        print("           own docs should permanently own, then 'orch promote <n>'.")


def _raw_lines(path: Path) -> list[str]:
    """The lines as they stand: a kept message is never rewritten."""
    try:
        return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    except FileNotFoundError:
        return []
