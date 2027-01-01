"""What is said once and never refused."""

import os
import re

from agentrules import DEFAULT_UNCOMMITTED
from agents import BUILDERS, READERS, bare, is_dispatch
from domains import reread, role_of
from facts import Facts
from layout import private, work
from names import FOLDER
from pointers import REVIEW, doc
from shellwords import git_calls, mask, runs

FOLDER_BYTES = 20 * 1024 * 1024
BOARD_WORDS = 1500


def remarks(tool: str, call: dict, command: str, cwd: str, state: dict, facts: Facts) -> list:
    """(cause, the state it was said for, the words)."""
    out = []
    if is_dispatch(tool, call):
        if state["report"] and state.get("report_at", -1) > state["recorded"]:
            out.append(("report", state["report"], f"A report came in and nothing was written to the "
                        f"plan since. Read {doc('01-protocol/sop-6-gate-record.md')}"))
        prompt = str(call.get("prompt") or "")
        kind = role_of(call) or bare(call.get("subagent_type"))
        if kind in BUILDERS | READERS:
            needed = (("MODE", r"\bMODE\s*:"), ("the tree", r"[A-Za-z]:[\\/]|(?<!\w)/\w+/"),
                      ("RETURN FORMAT", r"(?i)\breturn\b"))
            if kind in READERS:  # a reviewer's brief holds no blocks; only the basics
                needed = (needed[0], needed[1], ("AREA", r"(?m)^\W*AREA\W*:"))
            lost = [n for n, p in needed if not re.search(p, prompt)]
            if lost:
                page = REVIEW if kind in READERS else "01-protocol/sop-4-delegation-template.md"
                out.append(("blocks", ",".join(lost), f"This brief has no {', '.join(lost)}. Read {doc(page)}"))
        limit = facts.number("Uncommitted files", DEFAULT_UNCOMMITTED)
        many = facts.uncommitted(cwd)
        if many > limit:
            out.append(("uncommitted", str(many // limit), f"{many} files are uncommitted (limit "
                        f"{limit}). Read {doc('05-stages/batch-build-and-check.md')}"))
    if tool == "SendMessage":
        agent = state["agents"].get(str(call.get("to") or ""))
        if agent and agent["type"] in READERS and not reread(agent["type"]) and re.search(
                r"(?i)\b(re-?review|read (it|them|the unit) again)\b", str(call.get("message") or "")[:150]):
            out.append(("reader", str(call.get("to")), f"A review wave has fresh readers: this agent "
                        f"read or built here before. Read {doc(REVIEW)}"))
    heavy = facts.project("Heavy commands")
    if command and heavy:
        def is_heavy(c):
            return any(runs(c, p) for p in heavy)
        busy = [i for i, c in state["background"].items() if is_heavy(c) and i not in command]
        if busy and is_heavy(command) and not re.search(r"(?:^|[;&|\n])\s*(until|while)\b", mask(command)):
            out.append(("heavy", busy[0], f"Heavy work already runs (task {busy[0]}). "
                        f"Read {doc('05-stages/batch-build-and-check.md')}"))
    if any(s == "commit" for s, _, _ in git_calls(command, cwd)):
        out.extend(folder(facts))
    return out


def folder(facts: Facts) -> list:
    """Is the plan's folder still as small as a run needs it?"""
    size = 0
    for top in (work(facts.home), private(facts.home)):
        for root, dirs, files in os.walk(top):
            dirs[:] = [d for d in dirs if d != "pinned"]
            for f in files:
                try:
                    size += os.path.getsize(os.path.join(root, f))
                except OSError:
                    pass
    lies = []
    if size > FOLDER_BYTES:
        lies.append(f"the folder has {size // 1048576} MB")
    words = len(facts.board().split())
    if words > BOARD_WORDS:
        lies.append(f"the Board has {words} words (limit {BOARD_WORDS})")
    if any(work(facts.home).glob("*/milestones/committed/*.md")):
        lies.append("closed milestones lie there")
    if not lies:
        return []
    return [("folder", ";".join(l.split(" has ")[0] for l in lies),
             f"{FOLDER}: {', '.join(lies)}. Read {doc('05-stages/board/board.md')}")]
