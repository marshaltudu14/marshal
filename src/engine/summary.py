"""`orch state`: the run in ten lines."""

from __future__ import annotations

import json
import re

import facts as runfacts
from agentrules import running
from allowing import open_allowances
from closing import unlooked
from facts import Facts
from repo import root
from say import die
from sessions import resolve_me
from store import read_json

def summary(facts: Facts, state: dict | None) -> list[str]:
    """The run in ten lines."""
    board = facts.board()
    now = re.search(r"^NOW:\s*(.*)$", board, re.M)
    idle = facts.idle_features()
    active = sorted(d.name for d in facts.features() if (d / "plan.md").is_file() and d.name not in idle)
    open_ms = facts.milestones()
    gates, unticked = [], 0
    for p in open_ms:
        for line in facts.text(p).split("\n"):
            if line.startswith("- [ ]"):
                unticked += 1
                m = re.match(r"- \[ \] (\S+-(?:CHECK|G\d+))", line)
                if m:
                    gates.append(m.group(1))
    owed = [f"{d}: {', '.join(unlooked(facts.work / d, '', facts)[:3])}"
            for d in active if unlooked(facts.work / d, "", facts)]
    waves = [f"{d}: {facts.wave_owed(d)}" for d in active if facts.wave_owed(d)]
    last = []
    try:
        rows = [json.loads(l) for l in (facts.coord / "gates.log").read_text(encoding="utf-8").splitlines()]
        last = [f"{r['at']} {r['rule']}" for r in rows if r["orch"] == facts.oid and r["what"] == "refused"][-3:]
    except (OSError, ValueError, KeyError):
        pass
    agents = len(running(state, facts)) if state else "unknown"
    out = [f"run       {facts.oid}",
           f"now       {now.group(1) if now else 'no NOW line'}",
           f"features  {', '.join(active) or 'none'}" + (f" (paused: {', '.join(sorted(idle))})" if idle else ""),
           f"milestone {', '.join(p.stem for p in open_ms) or 'none open'}",
           f"gates     {', '.join(gates[:6]) or 'none open'} ({unticked} boxes unticked)",
           f"wave      {'; '.join(waves) or 'none owed'}",
           f"pages     {'; '.join(owed) or 'no look owed'}",
           f"agents    {agents} running",
           f"refusals  {'; '.join(last) or 'none'}",
           *[f"allowed   {row}" for row in open_allowances(facts.coord, facts.oid)],
           f"log       {facts.coord / 'gates.log'}"]
    return [line[:150] for line in out]


def cmd_state(args) -> None:
    """The run in ten lines."""
    r = root()
    oid = resolve_me(r, args.orch)
    sid = next((f.name[5:] for f in r.glob(".sid-*")
                if f.read_text(encoding="utf-8").strip() == oid), "")
    facts = runfacts.of(r, oid, sid)
    if not facts:
        die(f"no run folder for {oid}")
    scanned = read_json(r / "read" / f".scan-{facts.sid}.json", None)
    if scanned:
        facts.transcript = scanned.get("path", "")
    print("\n".join(summary(facts, scanned)))
