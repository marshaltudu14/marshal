"""What is said when a session starts or its context is reset, and how the lead calls the engine."""

import json
import sys
from pathlib import Path

import facts as runfacts
import hooklimit
import indexes
from binding import bound_run
from layout import show
from names import COMMAND, RENEW, TITLE
from oldcopy import wired
from package import core, manifest, root
from reading import report
from renewing import offer
from repo import common_dir, home, root as coord
from store import read_json

COMPACTED = ("The context was just compacted. Before you answer, dispatch, or edit anything, read "
             "{resume} and follow it exactly. The summary is an account of what happened, never the "
             "procedure. If no orchestration run is in progress, RESUME.md says so and you can carry "
             "on normally.")


def shim() -> Path:
    """A launcher at one place in every repository, so that the call to the engine never moves."""
    launcher = (root() / "engine" / "launch").as_posix()
    path = coord() / "launch"
    text = f'#!/bin/sh\nexec sh "{launcher}" "$@"\n'
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.write_bytes(text.encode("utf-8"))
    offer()
    return path


def cmd_install(args) -> None:
    print(f"installed -> {shim()}")
    print("every worktree of this repo can now run:")
    print('  sh "$(git rev-parse --git-common-dir)/orchestration/launch" <command>')


def _say(context: list[str], shown: list[str]) -> None:
    out = {}
    if context:
        out["hookSpecificOutput"] = {"hookEventName": "SessionStart",
                                     "additionalContext": "\n".join(context)}
    if shown:
        out["systemMessage"] = "\n".join(shown)
    if out:
        print(json.dumps(out))


def _payload() -> dict:
    try:
        return json.load(sys.stdin)
    except ValueError:
        return {}


def cmd_session_start(args) -> None:
    """SessionStart at startup and resume. It speaks only to a session in a run, and never stops one."""
    try:
        payload = _payload()
        hooklimit.quiet_outside(payload)
        oid = bound_run(payload)
        if not oid:
            common = common_dir()
            if common and (common / "orchestration" / "launch").is_file():
                shim()  # after an update the person's command must reach the new package
            return
        top = home()
        facts = runfacts.of(coord(), oid)
        context, shown = [], []
        if wired(top):
            shown.append(f"{TITLE}: this project still has the hand-copied workflow. Its own hooks "
                         f"hold every run started with it; {TITLE} holds only runs started here. "
                         f"Switch between runs, never during one.")
        context.append(f"In this project `orch` and `{COMMAND}` commands run as: "
                       f'sh "{shim().as_posix()}" <command>')
        current = facts.current_feature()
        indexes.write(top, current.name if current else "")
        kept = read_json(facts.run / "run.json", {})
        version = manifest()[0]
        if kept and kept.get("version") != version:
            shown.append(f"{TITLE}: this run keeps version {kept.get('version')}; the installed one "
                         f"is {version}. Agent definitions follow the installed version. The user renews the "
                        f"run's copy by typing `git {RENEW}` in their own terminal.")
        _say(context + shown, shown)
    except (Exception, SystemExit):
        return


def cmd_after_reset(args) -> None:
    """SessionStart after a compaction: what to read, and how large it is."""
    try:
        payload = _payload()
        hooklimit.quiet_outside(payload)
        oid = bound_run(payload)
        if not oid:
            return
        top = home()
        facts = runfacts.of(coord(), oid)
        steps = facts.steps if facts else core()
        context = [COMPACTED.format(resume=show(steps / "RESUME.md", top))]
        if facts:
            context += ["Read, in this order (bytes, file):", *report(facts)[0]]
        _say(context, [])
    except (Exception, SystemExit):
        return
