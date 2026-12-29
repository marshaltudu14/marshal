"""The check before a tool call: the gates, the decision cards, pull requests and file overlap."""

import json
import sys
from pathlib import Path

import facts as runfacts
from allowing import log
from binding import bound_run
from brief import brief_check
from claims import overlap_remark
import hooklimit
from judge import check
from names import TITLE
from prcheck import pr_check
import renew_rule
from repo import root
from shipwords import lapse, ships

def _gate_check(r: Path, payload: dict, oid: str) -> tuple[str, list[str], bool]:
    """(refusal, remarks, whether the check broke) of the workflow's gates."""
    try:
        sid = str(payload["session_id"]).strip()
        facts = runfacts.of(r, oid, sid, str(payload.get("transcript_path") or ""))
        if not facts:
            return "", [], False
        _, why, notes = check(payload, facts)
        return why, notes, False
    except Exception as error:
        log(r, "", "error", "check broke", repr(error))
        hooklimit.lapse()
        return "", [hooklimit.unchecked("guard")["systemMessage"].removeprefix(f"{TITLE}: ")], True


def _deny(why: str) -> None:
    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": why,
        }
    }))


def cmd_guard(args) -> None:
    """PreToolUse. Silent outside a run. It refuses only the kinds of allowing.KINDS; overlap and the other remarks never
    block. A hook that can block can halt all work when it misbehaves, so an error lets the call through, unless the
    call would ship something: that one is refused."""
    hooklimit.hold("")
    hooklimit.on_unchecked(None)
    try:
        payload = json.load(sys.stdin)
    except Exception:
        return
    try:
        hooklimit.on_unchecked(lambda: lapse(payload))
        forbidden = renew_rule.refusal(payload)  # before the run is looked for: it holds every session
        if forbidden:
            _deny(forbidden)
            return
        hooklimit.hold(ships(payload))  # first, and from files alone: the rest may never finish
        oid = bound_run(payload)
        if not oid:
            hooklimit.hold("")
            return
        r = root()
        refusal, notes, broke = _gate_check(r, payload, oid)
        reminder = show = None
        if not refusal:
            refusal, reminder, show = brief_check(payload)
        refusal = refusal or pr_check(payload) or (hooklimit.refusal() if broke else "")
        if refusal:
            _deny(refusal)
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
                "additionalContext": f"{TITLE}: " + "\n".join(notes[:2]),
            }
        if out:
            print(json.dumps(out))
    except (Exception, SystemExit):  # a git that is missing ends the call with SystemExit
        print(json.dumps(hooklimit.answer("guard")))
