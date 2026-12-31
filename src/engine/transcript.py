"""What happened in a session, read from its transcript on from where the last call stopped."""

from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

from agents import BUILDERS, READERS, bare
from layout import is_record, norm
from sent import area_of
from shellwords import shell_reads

SCAN_BACK_BYTES = 128 * 1024 * 1024
SCAN_FIRST_BYTES = 16 * 1024 * 1024
SCAN_SECONDS = 0.6
_TASK_ID = re.compile(r"<task-id>\s*([0-9A-Za-z]+)\s*</task-id>")
_AGENT_ID = re.compile(r"agentId:\s*([0-9a-f]{8,})")
_COMPLETE = re.compile(r"(?:none|nothing)[ \t.*_`]*$", re.I)
_ENDED = {"failed", "killed", "stopped"}
# A report handed back by the agent's own call; the tool indents its lines, so only the frame ends it.
_HANDBACK = re.compile(r'<agent-message from="([\w-]+)">(.*?)\n</agent-message>', re.S)
_NOT_READ = re.compile(r"^[ \t>*_`-]*NOT READ[ \t*_`]*:[ \t*_`]*([^\n]*)", re.M)
NOW = re.compile(r"^NOW:[^\n]*?([\w./-]*(?:0\d|[\w-]+)/[\w./-]+\.md)", re.M)
_WANTED = (b'"tool_use"', b'"tool_result"', b"compact_boundary", b"<task-id>", b"<agent-message", b'"type":"file"')


def new_scan() -> dict:
    return {"offset": -1, "comp": -1, "truncated": False, "reads": {}, "pending": {},
            "agents": {}, "nows": [], "report": "", "recorded": -1, "background": {}, "faulted": -1}


def feed(state: dict, line: bytes, at: int, ts: float = 0.0) -> None:
    """Take one transcript line into the state."""
    if not any(w in line for w in _WANTED):
        return
    if b'"type":"api-request-blob"' in line:
        return
    try:
        rec = json.loads(line)
    except ValueError:
        return
    kind = rec.get("type")
    if rec.get("isSidechain"):
        return
    if kind == "system":
        if rec.get("subtype") == "compact_boundary":
            state["comp"], state["comp_time"] = at, str(rec.get("timestamp") or "")
        return
    if kind == "queue-operation":
        _text(state, str(rec.get("content") or ""), at)
        return
    if kind == "attachment":
        a = rec.get("attachment") or {}
        if a.get("type") == "file":
            state["reads"][norm(a.get("filename") or "")] = at
        elif a.get("type") == "queued_command":
            _text(state, str(a.get("prompt") or ""), at)
        return
    content = (rec.get("message") or {}).get("content")
    if isinstance(content, str):
        _text(state, content, at)
        return
    for block in content or []:
        if not isinstance(block, dict):
            continue
        if kind == "assistant" and block.get("type") == "tool_use":
            _use(state, block, at)
        elif kind == "user" and block.get("type") == "tool_result":
            _result(state, block, rec.get("toolUseResult"), at, ts)


def _text(state: dict, text: str, at: int) -> None:
    """What the tool itself puts in the record: a report handed back, or a task's notification."""
    if "[Subagent hand-back]" in text:
        for ident, body in _HANDBACK.findall(text):
            agent = state["agents"].get(ident)
            if agent and "[Subagent hand-back]" in body:
                _coverage(agent, body.split("The report follows:", 1)[-1])
                _finished(state, ident, agent, at)
    if "<task-notification>" in text:
        _done(state, text, at)


def _done(state: dict, text: str, at: int) -> None:
    for note in text.split("<task-notification>"):
        status = re.search(r"<status>(\w+)</status>", note)
        result = re.search(r"<result>(.*?)(?:</result>|$)", note, re.S)
        for ident in _TASK_ID.findall(note):
            agent = state["agents"].get(ident)
            if agent and status and status.group(1) in _ENDED:
                _ended(agent)
            elif agent and result and not re.search(
                    r"was delivered to you as a message|has not reported yet", result.group(1)):
                _coverage(agent, result.group(1))
            if agent:
                _finished(state, ident, agent, at)
            state["background"].pop(ident, None)


def _finished(state: dict, ident: str, agent: dict, at: int) -> None:
    if not agent["done"]:
        agent["done"] = True
        if agent["type"] in BUILDERS | READERS:
            state["report"] = f"{ident}@{at}"
            state["report_at"] = at


def _ended(agent: dict) -> None:
    """Stopped or failed before a complete report: what it read does not count."""
    if agent.get("partial") is not False:
        agent["partial"] = agent["stopped"] = True


def _coverage(agent: dict, report: str) -> None:
    """Did the report say, on a line of its own, that all of its unit was read?"""
    lines = _NOT_READ.findall(report)
    unread = [line.strip() for line in lines if not _COMPLETE.match(line.strip())]
    agent["partial"] = not lines or bool(unread)
    agent["line"] = unread[0][:80] if unread else ""
    agent.pop("stopped", None)


def _use(state: dict, block: dict, at: int) -> None:
    name, call, ident = block.get("name"), block.get("input") or {}, block.get("id")
    if name == "Read":
        state["pending"][ident] = ["read", [norm(call.get("file_path") or "")]]
    elif name in ("Bash", "PowerShell"):
        command = str(call.get("command") or "")
        files = shell_reads(command)
        if files:
            state["pending"][ident] = ["read", files]
        elif call.get("run_in_background"):
            state["pending"][ident] = ["shell", command[:300]]
    elif name in ("Agent", "Task"):
        state["pending"][ident] = ["agent", [bare(call.get("subagent_type")), area_of(call.get("prompt")), ident]]
    elif name == "SendMessage":
        state["pending"][ident] = ["send", str(call.get("to") or "")]
    elif name == "TaskStop":
        a = state["agents"].get(str(call.get("task_id") or ""))
        if a:
            a["done"] = True
            _ended(a)
        state["background"].pop(str(call.get("task_id") or ""), None)
    elif name in ("Edit", "Write"):
        path = norm(call.get("file_path") or "")
        if is_record(path):
            state["recorded"] = at
            if path.endswith("/board.md"):
                m = NOW.search(str(call.get("new_string") or call.get("content") or ""))
                if m and (not state["nows"] or state["nows"][-1][0] != norm(m.group(1))):
                    state["nows"] = (state["nows"] + [[norm(m.group(1)), at]])[-2:]


def _result(state: dict, block: dict, result, at: int, ts: float) -> None:
    waiting = state["pending"].pop(block.get("tool_use_id"), None)
    if not waiting or block.get("is_error"):
        return
    what, value = waiting
    text = block.get("content")
    if isinstance(text, list):
        text = "\n".join(str(i.get("text", "")) for i in text if isinstance(i, dict))
    text = str(text or "")
    result = result if isinstance(result, dict) else {}
    if what == "read":
        for path in value:
            state["reads"][path] = at
    elif what == "agent":
        found = _AGENT_ID.search(text)
        ident = result.get("agentId") or (found.group(1) if found else None)
        if ident:
            running = bool(result.get("isAsync")) or "Async agent launched" in text
            kind, area, sent = value
            state["agents"][ident] = {"type": kind, "area": area, "call": sent, "done": not running,
                                      "ts": ts, "at": at}
            if not running:
                _coverage(state["agents"][ident], text)
    elif what == "send":
        ident = result.get("resumedAgentId")
        if ident:
            before = state["agents"].get(ident, {})
            state["agents"][ident] = {**before, "type": before.get("type", ""), "done": False, "ts": ts}
            state["agents"][ident].pop("partial", None)
    elif what == "shell":
        m = re.search(r"running in background with ID:\s*([0-9A-Za-z]{6,})", text)
        ident = result.get("backgroundTaskId") or (m.group(1) if m else None)
        if ident:
            state["background"][ident] = value


def _first_offset(path: str, size: int) -> tuple[int, bool]:
    """Where to begin: the last compaction, read from the end; else a tail."""
    mark, step = b'"subtype":"compact_boundary"', 4 * 1024 * 1024
    with open(path, "rb") as fh:
        end, carry = size, b""
        while end > 0 and size - end < SCAN_BACK_BYTES:
            start = max(0, end - step)
            fh.seek(start)
            chunk = fh.read(end - start) + carry
            hit = chunk.rfind(mark)
            while hit >= 0:
                line_start = chunk.rfind(b"\n", 0, hit) + 1
                if line_start or not start:
                    line_end = chunk.find(b"\n", hit)
                    try:
                        rec = json.loads(chunk[line_start:line_end if line_end >= 0 else None])
                        if rec.get("subtype") == "compact_boundary":
                            return start + line_start, False
                    except ValueError:
                        pass
                hit = chunk.rfind(mark, 0, hit)
            carry = chunk[:chunk.find(b"\n") + 1] if start else b""
            end = start
        if size <= SCAN_FIRST_BYTES:
            return 0, False
        fh.seek(size - SCAN_FIRST_BYTES)
        fh.readline()
        return fh.tell(), True


def scan(transcript: str, cache: Path) -> dict | None:
    """The state of a transcript; None when it could not be read to its end."""
    try:
        size = os.path.getsize(transcript)
    except (OSError, TypeError):
        return None
    try:
        state = json.loads(cache.read_text(encoding="utf-8"))
        if state.get("path") != transcript or state["offset"] > size:
            state = new_scan()
    except (OSError, ValueError, KeyError):
        state = new_scan()
    state["path"] = transcript
    if state["offset"] < 0:
        state["offset"], state["truncated"] = _first_offset(transcript, size)
    deadline = time.monotonic() + SCAN_SECONDS
    at, complete, n = state["offset"], True, 0
    with open(transcript, "rb") as fh:
        fh.seek(at)
        for line in fh:
            if not line.endswith(b"\n"):
                break
            feed(state, line, at, time.time())
            at += len(line)
            n += 1
            if not n % 500 and time.monotonic() > deadline:
                complete = False
                break
    state["offset"] = at
    state["pending"] = dict(list(state["pending"].items())[-50:])
    state["reads"] = dict(sorted(state["reads"].items(), key=lambda i: i[1])[-300:])
    cache.write_text(json.dumps(state), encoding="utf-8")
    return state if complete else None


def was_read(state: dict, target: str, since: int) -> bool:
    """Was a file ending in `target` read at or after `since`?"""
    target = target.lstrip("./")
    return any(at >= since and (p.endswith(target) or ("/" in p and target.endswith("/" + p)))
               for p, at in state["reads"].items())
