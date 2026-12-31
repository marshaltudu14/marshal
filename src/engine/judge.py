"""One act of a session held against every rule."""

import json
import os

from allowing import drop, log, take_allow, want
from closing import close_refusal, closing
from facts import Facts
from hooklimit import unchecked
from names import TITLE
from lesson_rule import lesson_rule
from ownfiles import touched
from readers import review_record
from release import release_act, release_target
from releasing import release_rule
from remarks import remarks
from resetrules import step_owed, unread
from script_edits import MANY_FILES, script_edits
from sessions import session_path
from shellwords import changes_repository, git_calls
from sizes import size_rule
from store import read_json
from transcript import new_scan, scan

def judge(payload: dict, state: dict, facts: Facts, said: dict) -> tuple[str, str, list[str]]:
    """(kind of refusal or "", its words, remarks not said before)."""
    tool = str(payload.get("tool_name") or "")
    call = payload.get("tool_input") or {}
    cwd = str(payload.get("cwd") or "")
    command = str(call.get("command") or "") if tool in ("Bash", "PowerShell") else ""
    helper = bool(payload.get("agent_id"))

    own = touched(tool, call, command, cwd, facts.trees())
    if own:
        return "own-files", own, []

    if command:
        what = release_act(command, cwd, facts)
        if what:
            return "release", (f"This is {what}, which needs the user's word. Ask, then record it: "
                               f"orch allow release \"<what the user said>\"."), []
        named = script_edits(command, cwd, facts)
        if 0 < len(named) < MANY_FILES:
            shown = ", ".join(os.path.basename(p) for p in named[:4])
            return "script-edit", (f"This changes {shown} by script. Use Read, then Edit or Write. A script is "
                                   f"for one same change across {MANY_FILES} files or more."), []
    unproven = review_record(tool, call, command, state, facts)
    if unproven:
        return "wave", unproven, []
    full, sized = size_rule(tool, call, facts)
    if full:
        return "size", full, []
    held, released = release_rule(tool, call, command, cwd, facts)
    if held:
        return "close", held, []
    refused, learnt = lesson_rule(tool, call, command, str(payload.get("agent_id") or "lead"), facts, said)
    if refused:
        return "lesson", refused, []
    sized = learnt + sized + released
    if helper:
        for sub, args, where in git_calls(command, cwd):
            if changes_repository(sub, args) and facts.in_repository(where):
                return "helper-git", (f"Agents never change repository state, and this is git {sub}. "
                                      f"Leave the files as they are and report what is to be committed "
                                      f"or undone."), []
        return "", "", _once(sized, said)

    why = unread(tool, call, command, cwd, state, facts)
    if why:
        return "unread", why, []
    close_why, close_note = close_refusal(tool, call, cwd, facts)
    step, weight = step_owed(tool, call, command, cwd, state, facts, any(closing(tool, call, cwd, facts)))
    if weight == "costly":
        return "unread", (f"This act belongs to the step on the NOW line and its file was not read since "
                          f"the step began. Read {step}, then repeat the call."), []
    if close_why:
        return "close", close_why, []
    found = sized + remarks(tool, call, command, cwd, state, facts)
    if weight == "plain":
        found.insert(0, ("step", step, f"Read {step}: this act belongs to the step on the NOW line."))
    if close_note:
        found.append(("pages", close_note, close_note))
    return "", "", _once(found, said)


def _once(found: list, said: dict) -> list[str]:
    """The words whose cause was not said for this state yet."""
    notes = []
    for cause, mark, words in found:
        if said.get(cause) != mark:
            said[cause] = mark
            notes.append(words)
    return notes


def check(payload: dict, facts: Facts) -> tuple[str, str, list[str]]:
    """judge() with the transcript and the memory of what was said; a use of `orch allow` passes."""
    read = facts.coord / "read"
    state = scan(str(payload.get("transcript_path") or ""), read / f".scan-{facts.sid}.json")
    if state is None:
        state = dict(new_scan(), truncated=True, unknown=True)
    started = read_json(session_path(facts.coord, facts.oid), {}).get("started", "")
    if state.get("comp_time") and state["comp_time"][:19] < started[:19]:
        state = dict(state, comp=-1)  # the context was compacted before this run existed
    memory = read / f".said-{facts.sid}.json"
    try:
        said = json.loads(memory.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        said = {}
    before = dict(said)
    kind, why, notes = judge(payload, state, facts, said)
    if state.get("unknown") and kind == "unread":
        kind, why = "", ""
        notes = [unchecked("guard")["systemMessage"].removeprefix(f"{TITLE}: ")] + notes
    command, cwd = str((payload.get("tool_input") or {}).get("command") or ""), str(payload.get("cwd") or "")
    target = release_target(command, cwd, facts) if kind and command else ""
    if kind and take_allow(facts.coord, kind, facts.transcript, target if kind == "release" else ""):
        kind, why = "", ""
    elif kind == "release":
        want(facts.coord, facts.oid, kind, target)
    elif target:
        drop(facts.coord, facts.oid)
    if said != before:
        memory.write_text(json.dumps(said), encoding="utf-8")
    if kind:
        log(facts.coord, facts.oid, kind, "refused", why)
    for note in notes[:2]:
        log(facts.coord, facts.oid, "remark", "said", note)
    return kind, why, notes[:2]
