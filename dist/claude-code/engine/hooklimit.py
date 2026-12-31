"""A hook that cannot finish says so: the tool drops a slow hook without a word. A step that ships is refused."""

from __future__ import annotations

import contextlib
import json
import os
import sys
import threading
from pathlib import Path

from names import RENEW, TITLE
from package import core, manifest, root
from pointers import ENFORCEMENT

SECONDS = 7.0  # the tool gives a hook 10, and the launcher takes its share of them
_EVENTS = {"guard": "PreToolUse", "stopcheck": "Stop", "session-start": "SessionStart", "after-reset": "SessionStart"}
_WORDS = {
    "PreToolUse": "this step was not checked, because the check did not finish. If it removes, closes or ships "
                  "something, look at what it did, and run `orch state`.",
    "Stop": "the check for open work did not finish, so this turn was not checked. Run `orch state` to see what "
            "is open.",
    "SessionStart": "the start of this session was not checked. Run `orch state` before going on.",
}


def _see() -> str:
    """The pointer every one of these ends with; told from the package alone, as git may be what failed."""
    return f" Read {(core() / ENFORCEMENT).as_posix()}"


_held = ""  # what the step at hand would ship: it does not pass unchecked
_outside = False  # this session is known to be in no run: nothing is said to it


def quiet_outside(payload: dict) -> None:
    global _outside
    from shipwords import in_run  # it reads files only, so it cannot hang
    _outside = not in_run(payload)


def hold(what: str) -> None:
    global _held
    _held = what


_lapse = None  # drops the permissions a step that passed unchecked might have used
_keep = None  # gives back the permissions a step refused as unchecked had taken


def on_unchecked(lapse_, keep=None) -> None:
    global _lapse, _keep
    _lapse, _keep = lapse_, keep


def settle(refused: str) -> None:
    """A step that did not run used no permission; one that passed unchecked may have."""
    act = _keep if refused else _lapse
    if act:
        with contextlib.suppress(Exception):
            act()


def _older() -> str:
    """What to do when the run's own copy checks and another version is installed; "" otherwise."""
    at = os.environ.get("ORCH_INSTALLED")  # set by the launcher that starts a run's copy
    if not at:
        return ""
    try:
        kept = json.loads((root().parent / "run.json").read_text(encoding="utf-8"))["version"]
        installed = manifest(Path(at).parent)[0]
    except (OSError, ValueError, KeyError, TypeError):
        return ""
    if kept == installed:
        return ""
    return (f" This run keeps the checks of version {kept} and {installed} is installed, which may not fail here: "
            f"the user can renew the run's copy by typing `git {RENEW}` in their own terminal (start or resume a "
            f"session first if git does not know it).")


def refusal(cause: str) -> str:
    """Why the step at hand is refused when it could not be checked; "" when it may pass."""
    if not _held:
        return ""
    return (f"{TITLE}: this is {_held}, and it could not be checked: {cause}. So it is refused; a recorded word of "
            f"the user is kept.{_older()}{_see()}")


def broke(error: BaseException) -> str:
    return f"the check stopped on an error ({type(error).__name__}: {str(error)[:120]})"


def answer(command: str, cause: str) -> dict:
    """What a hook says when it could not check; nothing to a session outside a run."""
    if _outside:
        return {}
    why = refusal(cause) if command == "guard" else ""
    if command == "guard":
        settle(why)
    if not why:
        return unchecked(command)
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": why}}


def unchecked(command: str) -> dict:
    """What a hook answers when it could not check: it blocks nothing."""
    event = _EVENTS[command]
    words = f"{TITLE}: {_WORDS[event]}{_see()}"
    out = {"systemMessage": words}
    if event != "Stop":  # there a word to the agent would keep the turn going
        out["hookSpecificOutput"] = {"hookEventName": event, "additionalContext": words}
    return out


def _give_up(command: str, out) -> None:
    said = answer(command, f"the check was not done in {SECONDS:g} seconds")
    if said:
        out.write(json.dumps(said) + "\n")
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
