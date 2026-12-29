"""A hook that cannot finish says so: the tool drops a slow hook without a word. A step that ships is refused."""

from __future__ import annotations

import contextlib
import json
import os
import sys
import threading

from names import TITLE

SECONDS = 7.0  # the tool gives a hook 10, and the launcher takes its share of them
_EVENTS = {"guard": "PreToolUse", "stopcheck": "Stop", "session-start": "SessionStart", "after-reset": "SessionStart"}
_WORDS = {
    "PreToolUse": "this step was not checked, because the check did not finish. If it removes, closes or ships "
                  "something, look at what it did.",
    "Stop": "the check for open work did not finish, so this turn was not checked. Run `orch state` to see "
            "what is open.",
    "SessionStart": "the start of this session was not checked. Run `orch state` to see where the work stands.",
}


_held = ""  # what the step at hand would ship: it does not pass unchecked


def hold(what: str) -> None:
    global _held
    _held = what


_lapse = None  # drops the permissions a step that was not checked might have used


def on_unchecked(lapse_) -> None:
    global _lapse
    _lapse = lapse_


def lapse() -> None:
    if _lapse:
        with contextlib.suppress(Exception):
            _lapse()


def refusal() -> str:
    """Why the step at hand is refused when it could not be checked; "" when it may pass."""
    if not _held:
        return ""
    return (f"{TITLE}: this is {_held}, and it could not be checked, so it is refused. Run the command again, and record "
            f"the user's word again if it asks for it. If it is refused again, ask the user to run it in their own terminal.")


def answer(command: str) -> dict:
    """What a hook says when it could not check."""
    if command == "guard":
        lapse()
    why = refusal() if command == "guard" else ""
    if not why:
        return unchecked(command)
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": why}}


def unchecked(command: str) -> dict:
    """What a hook answers when it could not check: it blocks nothing."""
    event = _EVENTS[command]
    words = f"{TITLE}: {_WORDS[event]}"
    out = {"systemMessage": words}
    if event != "Stop":  # there a word to the agent would keep the turn going
        out["hookSpecificOutput"] = {"hookEventName": event, "additionalContext": words}
    return out


def _give_up(command: str, out) -> None:
    out.write(json.dumps(answer(command)) + "\n")
    out.flush()
    os._exit(0)  # the work may be waiting on another program, so nothing else ends it


@contextlib.contextmanager
def limited(command: str):
    """Run a hook against its time; other commands take as long as they need."""
    if command not in _EVENTS:
        yield
        return
    timer = threading.Timer(SECONDS, _give_up, (command, sys.stdout))
    timer.daemon = True
    timer.start()
    try:
        yield
    finally:
        timer.cancel()
