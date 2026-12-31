"""The file is read before its step is acted on: after a context reset, and at each new step."""

import re
from pathlib import Path

from agents import is_dispatch
from facts import Facts
from layout import is_record, norm, show
from pointers import doc
from shellwords import git_calls, mask
from transcript import was_read

def _target(path: Path, facts: Facts) -> str:
    return norm(show(path, facts.home))
def unread(tool: str, call: dict, command: str, cwd: str, state: dict, facts: Facts) -> str:
    """After a context reset the run is read from disk before anything is done."""
    if state["comp"] < 0 or not facts.has_resume():
        return ""
    if tool in ("Edit", "Write", "NotebookEdit"):
        path = norm(call.get("file_path") or call.get("notebook_path") or "")
        if is_record(path):
            return ""
        if not path.startswith(norm(str(facts.home)).rstrip("/") + "/"):
            parent = Path(call.get("file_path") or call.get("notebook_path") or "").parent
            while not parent.is_dir() and parent != parent.parent:
                parent = parent.parent
            if not facts.in_repository(str(parent)):
                return ""
    elif not is_dispatch(tool, call) and not any(
            s in ("commit", "push", "merge") for s, _, w in git_calls(command, cwd) if facts.in_repository(w)):
        return ""
    since, missing = state["comp"], []
    resume = facts.steps / "RESUME.md"
    if not was_read(state, _target(resume, facts), since):
        missing.append(show(resume, facts.home))
    board = facts.run / "board.md"
    if board.is_file() and not was_read(state, f"{facts.oid.lower()}/board.md", since):
        missing.append(show(board, facts.home))
    open_ms = facts.milestones()
    if open_ms and not any(was_read(state, norm(p.relative_to(facts.work.parent).as_posix()), since)
                           for p in open_ms):
        missing.append(show(open_ms[0], facts.home))
    if not missing:
        return ""
    return (f"The context was compacted and these were not read since: {', '.join(missing)}. "
            f"Read them, and {doc('01-protocol/sop-7-context-compaction.md')}")
def step_owed(tool: str, call: dict, command: str, cwd: str, state: dict, facts: Facts,
              closes: bool) -> tuple[str, str]:
    """(the step's file, "costly" or "plain") when an act of the step comes before its file."""
    step = facts.step_file()
    if not step:
        return "", ""
    pr = re.search(r"\bgh(?:\.exe)?\s+pr\s+(create|merge)\b", mask(command))
    if is_dispatch(tool, call) or pr or closes:
        weight = "costly"
    elif any(s == "commit" for s, _, _ in git_calls(command, cwd)) or (
            tool == "Edit" and "- [x]" in str(call.get("new_string") or "")):
        weight = "plain"
    else:
        return "", ""
    # Read since the step before this one began: it may be read just before NOW is changed.
    nows = state["nows"]
    since = max(state["comp"], nows[-2][1] if len(nows) > 1 else 0)
    path = facts.steps / step
    if was_read(state, _target(path, facts), since) or (
            state["truncated"] and state["comp"] < 0 and len(nows) < 2):
        return "", ""
    return show(path, facts.home), weight
