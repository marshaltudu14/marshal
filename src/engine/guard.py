"""The check before a tool call: the gates, the decision cards, pull requests and file overlap."""

import json
import sys
from pathlib import Path

import facts as runfacts
from allowing import log
from brief import brief_check
from claims import overlap_remark
from judge import check
from layout import RUN_BOARD
from names import COMMAND, FOLDER
from oldcopy import holds
from prcheck import pr_check
from repo import home, root
from sessions import sid_file

def held(payload: dict) -> bool:
    """Does this package hold anything in this project? Nothing is created in one it does not."""
    top = home()
    if not top or not (top / FOLDER).is_dir():
        return False
    sid = str(payload.get("session_id") or "").strip()
    bound = ""
    if sid and sid_file(root(), sid).exists():
        bound = sid_file(root(), sid).read_text(encoding="utf-8").strip()
    return not holds(top, bound)
def _bind_by_board(r: Path, payload: dict, sid: str) -> None:
    """A session that writes a run's board runs that run: bind it, so the gates hold it."""
    if payload.get("agent_id") or payload.get("tool_name") not in ("Edit", "Write") or sid_file(r, sid).exists():
        return
    path = str((payload.get("tool_input") or {}).get("file_path") or "").replace("\\", "/")
    found = RUN_BOARD.search(path)
    if found:
        sid_file(r, sid).write_text(found.group(1), encoding="utf-8")
def _gate_check(r: Path, payload: dict) -> tuple[str, list[str]]:
    """(refusal, remarks) of the workflow's gates, for a session bound to a run."""
    try:
        sid = str(payload.get("session_id") or "").strip()
        if sid:
            _bind_by_board(r, payload, sid)
        if not sid or not sid_file(r, sid).exists():
            return "", []
        oid = sid_file(r, sid).read_text(encoding="utf-8").strip()
        facts = runfacts.of(r, oid, sid, str(payload.get("transcript_path") or ""))
        if not facts:
            return "", []
        _, why, notes = check(payload, facts)
        return why, notes
    except Exception as error:
        log(r, "", "error", "let through", repr(error))
        return "", []


def cmd_guard(args) -> None:
    """PreToolUse. It refuses only the kinds of allowing.KINDS; overlap and the other remarks never
    block. A hook that can block can halt all work when it misbehaves, so every error lets the call through."""
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    try:
        if not held(payload):
            return
        r = root()
        refusal, notes = _gate_check(r, payload)
        reminder = show = None
        if not refusal:
            refusal, reminder, show = brief_check(payload)
        refusal = refusal or pr_check(payload)
        if refusal:
            print(json.dumps({
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": refusal,
                }
            }))
            return
        if reminder:
            notes.append(reminder)
        if not payload.get("agent_id"):
            overlap = overlap_remark(r, str((payload.get("tool_input") or {}).get("file_path") or ""),
                               str(payload.get("session_id") or ""))
            if overlap:
                notes.append(overlap)
        out = {}
        if show:
            out["systemMessage"] = show
        if notes:
            out["hookSpecificOutput"] = {
                "hookEventName": "PreToolUse",
                "additionalContext": f"{COMMAND.upper()}: " + "\n".join(notes[:2]),
            }
        if out:
            print(json.dumps(out))
    except Exception:
        return
