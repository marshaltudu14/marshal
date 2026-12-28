"""What is said when a session starts or its context is reset, and how the lead calls the engine."""

import json
import sys
from pathlib import Path

import facts as runfacts
import indexes
from layout import show
from names import COMMAND, FOLDER, PACKAGE
from oldcopy import holds, wired
from package import core, manifest, root
from reading import report
from repo import home, root as coord
from sessions import sid_file
from store import read_json

COMPACTED = ("The context was just compacted. Before you answer, dispatch, or edit anything, read "
             "{resume} and follow it exactly. The summary is an account of what happened, never the "
             "procedure. If no orchestration run is in progress, RESUME.md says so and you can carry "
             "on normally.")


def _shim() -> Path:
    """A launcher at one place in every repository, so that the call to the engine never moves."""
    launcher = (root() / "engine" / "launch").as_posix()
    path = coord() / "launch"
    text = f'#!/bin/sh\nexec sh "{launcher}" "$@"\n'
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.write_bytes(text.encode("utf-8"))
    return path


def cmd_install(args) -> None:
    print(f"installed -> {_shim()}")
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


def _bound(payload: dict) -> str:
    sid = str(payload.get("session_id") or "")
    path = sid_file(coord(), sid) if sid else None
    return path.read_text(encoding="utf-8").strip() if path and path.exists() else ""


def cmd_session_start(args) -> None:
    """SessionStart at startup and resume. It never stops a session."""
    try:
        payload = _payload()
        top = home()
        if not top:
            return
        context, shown = [], []
        if wired(top):
            shown.append(f"{PACKAGE}: this project still has the hand-copied workflow. Its own hooks "
                         f"hold every run started with it; {PACKAGE} holds only runs started here. "
                         f"Switch between runs, never during one.")
        if (top / FOLDER).is_dir():
            facts = runfacts.of(coord(), _bound(payload))
            context.append(f"In this project `orch` and `{COMMAND}` commands run as: "
                           f'sh "{_shim().as_posix()}" <command>')
            current = facts.current_feature() if facts else None
            indexes.write(top, current.name if current else "")
            kept = read_json(facts.run / "run.json", {}) if facts else {}
            version = manifest()[0]
            if kept and kept.get("version") != version:
                shown.append(f"{PACKAGE}: this run keeps version {kept.get('version')}; the installed one "
                             f"is {version}. Agent definitions follow the installed version.")
        _say(context + shown, shown)
    except (Exception, SystemExit):
        return


def cmd_after_reset(args) -> None:
    """SessionStart after a compaction: what to read, and how large it is."""
    try:
        payload = _payload()
        top = home()
        if not top or not (top / FOLDER).is_dir():
            return
        oid = _bound(payload)
        if holds(top, oid):
            return
        facts = runfacts.of(coord(), oid)
        steps = facts.steps if facts else core()
        context = [COMPACTED.format(resume=show(steps / "RESUME.md", top))]
        if facts:
            context += ["Read, in this order (bytes, file):", *report(facts)[0]]
        _say(context, [])
    except (Exception, SystemExit):
        return
