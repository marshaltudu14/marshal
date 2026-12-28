"""A hook that cannot finish says so: the tool drops a slow hook without a word."""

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


def unchecked(command: str) -> dict:
    """What a hook answers when it could not check: it blocks nothing."""
    event = _EVENTS[command]
    words = f"{TITLE}: {_WORDS[event]}"
    out = {"systemMessage": words}
    if event != "Stop":  # there a word to the agent would keep the turn going
        out["hookSpecificOutput"] = {"hookEventName": event, "additionalContext": words}
    return out


def _give_up(command: str, out) -> None:
    out.write(json.dumps(unchecked(command)) + "\n")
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
