"""Is dispatched work still running? Asked before the session is told to go on.

Three answers: the ids still in flight, none, or None when it cannot be told. The caller never
takes "cannot be told" for "none".
"""

from __future__ import annotations

import json
import os
import re
import time
from collections import OrderedDict
from pathlib import Path

from repo import root

# Matched only inside tool results and harness-written notifications, never a tool's input, so that
# a command which quotes a marker is not taken for one.

_AGENT_LAUNCH = re.compile(r"agentId:\s*([0-9a-f]{8,})")
_AGENT_RESUME = re.compile(r'"resumedAgentId"\s*:\s*"([0-9a-f]{8,})"')
_SHELL_LAUNCH = re.compile(r"running in background with ID:\s*([0-9A-Za-z]{8,})")
_MONITOR_LAUNCH = re.compile(r"Monitor started \(task\s+([0-9A-Za-z]+)")
_TASK_DONE = re.compile(r"<task-id>\s*([0-9A-Za-z]+)\s*</task-id>")
_TASK_KILLED = re.compile(r"Successfully stopped task:\s*([0-9A-Za-z]+)")
_SHELL_OUTPUT = re.compile(r"Output is being written to:\s*(\S+)")
# Running work writes all the time; a file silent for longer than this is work that has ended.
_LIVENESS_WINDOW_S = 120.0


def _heartbeat_age(ident: str, transcript_path: str, out_path: str | None) -> float | None:
    """Seconds since this id's work last wrote anything, or None if no file says."""
    candidates = []
    if out_path:
        candidates.append(Path(out_path))
    try:
        base = Path(transcript_path)
        candidates.append(base.parent / base.stem / "subagents" / f"agent-{ident}.jsonl")
    except (OSError, ValueError):
        pass
    newest = None
    for c in candidates:
        try:
            st = c.stat()
        except (OSError, ValueError):
            continue
        if st.st_size == 0:  # nothing written yet: buffered output, not a sign of death
            continue
        newest = st.st_mtime if newest is None else max(newest, st.st_mtime)
    return None if newest is None else max(0.0, time.time() - newest)


def _tool_result_text(block: dict) -> str:
    """A tool result's text as one string."""
    content = block.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and isinstance(item.get("text"), str):
                parts.append(item["text"])
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(parts)
    return ""


_TRANSCRIPT_TAIL = 6000
# The byte window holds at least _TRANSCRIPT_TAIL lines of this size; a shorter yield is not trusted.
_ASSUMED_MAX_LINE_BYTES = 4096
_TRANSCRIPT_TAIL_BYTES = _TRANSCRIPT_TAIL * _ASSUMED_MAX_LINE_BYTES
_DETECTOR_DEADLINE_SECONDS = 3.0


def _tail_lines(path: str, window_bytes: int) -> tuple[list[str], bool] | None:
    """The lines of the last `window_bytes`, and whether the start of the file was cut off.
    A cut leading line is dropped. None when the file cannot be read."""
    try:
        size = os.path.getsize(path)
        with open(path, "rb") as fh:
            if size > window_bytes:
                fh.seek(-window_bytes, os.SEEK_END)
                raw = fh.read()
                lines = raw.decode("utf-8", errors="replace").split("\n")[1:]
                truncated = True
            else:
                raw = fh.read()
                lines = raw.decode("utf-8", errors="replace").split("\n")
                truncated = False
    except OSError:
        return None
    return lines, truncated


def work_in_flight(payload: dict, *, _deadline: float | None = None) -> list[str] | None:
    """Agents and background shells launched and not reported done: a list, [] or None.

    A launch is undone by its completion or a kill; a resumed agent is launched again, and a
    finished id is otherwise never launched twice. A monitor never ends and is left out. An id
    whose file went silent is finished; an id with no file is kept, since waiting once costs less
    than pushing a session through running work.
    """
    tp = str(payload.get("transcript_path") or "").strip()
    if not tp:
        return None

    deadline = _deadline if _deadline is not None else (
        time.monotonic() + _DETECTOR_DEADLINE_SECONDS)

    tail = _tail_lines(tp, _TRANSCRIPT_TAIL_BYTES)
    if tail is None:
        return None
    lines, truncated = tail

    if truncated:
        non_blank = sum(1 for ln in lines if ln.strip())
        if non_blank < _TRANSCRIPT_TAIL:
            try:
                observed = sum(len(ln) for ln in lines) // max(non_blank, 1)
                (root() / 'read' / '.stopcheck-window-short').write_text(
                    f'window {_TRANSCRIPT_TAIL_BYTES} bytes yielded {non_blank} '
                    f'lines, need {_TRANSCRIPT_TAIL}; observed ~{observed} '
                    f'chars/line; raise _ASSUMED_MAX_LINE_BYTES above {observed}' + '\n',
                    encoding='utf-8')
            except Exception:
                pass
            return None

    lines = lines[-_TRANSCRIPT_TAIL:]

    state: "OrderedDict[str, str]" = OrderedDict()
    out_paths: dict[str, str] = {}
    endless: set[str] = set()
    saw_any_record = False
    matchers = (
        (_AGENT_LAUNCH, "launch"),
        (_AGENT_RESUME, "launch"),
        (_SHELL_LAUNCH, "launch"),
        (_TASK_DONE, "done"),
        (_TASK_KILLED, "done"),
    )
    for raw in lines:
        if time.monotonic() > deadline:
            return None
        raw = raw.strip()
        if not raw:
            continue
        try:
            rec = json.loads(raw)
        except json.JSONDecodeError:
            continue
        saw_any_record = True

        rtype = rec.get("type") if isinstance(rec, dict) else None
        if rtype == "queue-operation":
            for m in _TASK_DONE.finditer(raw):
                ident = m.group(1)
                state[ident] = "done"
                state.move_to_end(ident)
                if len(state) > _TRANSCRIPT_TAIL:
                    state.popitem(last=False)
            continue

        message = rec.get("message") if isinstance(rec, dict) else None
        content = message.get("content") if isinstance(message, dict) else None

        if isinstance(content, str) and "<task-notification>" in content:
            for m in _TASK_DONE.finditer(content):
                ident = m.group(1)
                state[ident] = "done"
                state.move_to_end(ident)
                if len(state) > _TRANSCRIPT_TAIL:
                    state.popitem(last=False)
            continue

        if not isinstance(content, list):
            continue
        for block in content:
            if not isinstance(block, dict) or block.get("type") != "tool_result":
                continue
            text = _tool_result_text(block)
            if not text:
                continue
            for m in _MONITOR_LAUNCH.finditer(text):
                endless.add(m.group(1))
            shell_ids = [m.group(1) for m in _SHELL_LAUNCH.finditer(text)]
            if shell_ids:
                outs = [m.group(1) for m in _SHELL_OUTPUT.finditer(text)]
                for ident, out in zip(shell_ids, outs):
                    out_paths[ident] = out
            events = [
                (m.start(), kind, m.group(1))
                for pat, kind in matchers
                for m in pat.finditer(text)
            ]
            events.sort(key=lambda e: e[0])
            for _pos, kind, ident in events:
                if kind == "launch" and state.get(ident) == "done":
                    if not any(mm.group(1) == ident
                               for mm in _AGENT_RESUME.finditer(text)):
                        continue
                state[ident] = kind
                state.move_to_end(ident)
                if len(state) > _TRANSCRIPT_TAIL:
                    state.popitem(last=False)

    if not saw_any_record:
        return None

    launched = [i for i, kind in state.items() if kind == "launch" and i not in endless]

    tasks_dir = None
    for p in out_paths.values():
        try:
            tasks_dir = Path(p).parent
            break
        except (OSError, ValueError):
            continue

    alive = []
    for ident in launched:
        out = out_paths.get(ident)
        if out is None and tasks_dir is not None:
            out = str(tasks_dir / f"{ident}.output")
        age = _heartbeat_age(ident, tp, out)
        if age is None or age <= _LIVENESS_WINDOW_S:
            alive.append(ident)
    return alive
