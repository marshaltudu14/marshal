"""What one line releases: a feature, a milestone, a finding, a brief or a decision that is closed.

A closed feature is held by no gate, so nothing closes it, gives it to another run or removes its
records while it owes something.
"""

from __future__ import annotations

import re
from pathlib import Path

from closing import lesson_owed, milestone_of, unlooked
from edits import written
from facts import Facts
from layout import all_features, done_text, head, is_done, norm, open_milestones, private, show
from ledger import ROUNDS_NEEDED, clean_count, read_ledger, scope_state, scopes
from repo import git
from shelltargets import changed

_BOX = re.compile(r"^\s*- \[([ xX])\]\s+(?!<)(.*)$", re.M)
_GATE = re.compile(r"^(M\d+\w*)-(CHECK|G\d+[\w-]*)\b(.*)$")
_RECORDS = (("batch check", r"BATCH\s+\S+\s*:\s*PASS"), ("QA walk", r"QA\s+{ms}\s*:\s*(PASS|N/A)"),
            ("scale pass", r"SCALE\s+{ms}\s*:"))
_DROPPED = re.compile(r"^dropped:[ \t]*(?!<)\S.*\d{4}-\d{2}-\d{2}", re.M | re.I)


def unearned(text: str, board: str) -> list[str]:
    """What a milestone still owes: boxes not ticked, and gates ticked without their record."""
    owed = []
    for box in _BOX.finditer(text):
        ticked, line = box.group(1) != " ", box.group(2).strip()
        gate = _GATE.match(line)
        name = f"{gate.group(1)}-{gate.group(2)}" if gate else line.split()[0] if line else "a box"
        if re.search(r"\bN/A\b", line):
            continue
        if not ticked:
            owed.append(f"{name} is not ticked")
        elif gate:
            for words, record in _RECORDS:
                if re.search(words, line, re.I) and not re.search(
                        record.format(ms=gate.group(1)), text + "\n" + board):
                    owed.append(f"{name} has no record of its {words}")
    return owed


def _green(ledger: dict, scope: str) -> bool:
    """A scope with nothing left to ship is held by its last wave; other code needs a wave of its own."""
    ref = ledger["branch"]
    if git("rev-parse", "--verify", "--quiet", ref) is None:
        ref = f"origin/{ref}"
    state = scope_state(ledger, scope, ref)
    return clean_count(ledger, state or None, scope) >= ROUNDS_NEEDED[ledger["kind"]]


def _review(folder: Path) -> list[str]:
    path = folder / "reviews" / "ledger.md"
    if not path.is_file():
        plan = folder / "plan.md"
        landed = plan.is_file() and any(
            "committed" in line and re.search(r"\b[0-9a-f]{7,40}\b", line)
            for line in plan.read_text(encoding="utf-8", errors="replace").splitlines())
        return ["a review wave (it has committed work and no review ledger)"] \
            if landed or any(folder.glob("reviews/*-wave-*.md")) else []
    led = read_ledger(path)
    if led["broken"]:
        return [f"a review ledger that can be read ({led['broken'][0]})"]
    if led["waiver"]:
        return []
    open_scopes = [s for s in scopes(led) if not _green(led, s)]
    return [f"a green review wave ({', '.join(open_scopes)})"] if open_scopes else []


def _findings(folder: Path, facts: Facts) -> list[Path]:
    places = (folder / "reviews", private(facts.home) / "findings" / folder.name)
    return [p for place in places for p in sorted(place.glob("*.md"))
            if head(p, "kind").lower() == "finding" and not is_done(p)]


def owed(folder: Path, facts: Facts, enough: bool = False) -> list[str]:
    """What a feature still owes before nothing needs to hold it.

    `enough`: one reason will do, so the review, which reads the branch, is asked only when it is the
    only thing that could be owed.
    """
    out = [f"milestone {milestone_of(p.name) or p.stem} is open" for p in open_milestones(folder)]
    board = facts.board()
    for path in sorted((folder / "milestones").glob("*.md")):
        if is_done(path):
            out += unearned(facts.text(path), board)
    pages = unlooked(folder, "", facts)
    if pages:
        out.append(f"a look at {', '.join(pages[:4])}")
    out += [f"the finding {p.name}" for p in _findings(folder, facts)]
    return out if enough and out else out + _review(folder)


def _run_line(text: str) -> str:
    found = re.search(r"^run:[ \t]*(.*?)[ \t\r]*$", text[:4000], re.M | re.I)
    return found.group(1).strip("`") if found else ""


def _listed(items: list[str]) -> str:
    return "; ".join(items[:6]) + (f"; and {len(items) - 6} more" if len(items) > 6 else "")


def _feature(folder: Path, before: str, after: str, facts: Facts) -> tuple[str, list]:
    closes = done_text(after) and not done_text(before)
    had, has = _run_line(before), _run_line(after)
    moves = had != has and has != facts.oid and (has or had) and not done_text(before)
    if not closes and not moves:
        return "", []
    missing = owed(folder, facts)
    top = after.split("\n#")[0]
    if closes and _DROPPED.search(top):
        return "", [("dropped:" + folder.name, str(len(missing)),
                     f"{folder.name} is dropped on the user's word"
                     + (f" and leaves undone: {_listed(missing)}" if missing else "") + ". Tell the user.")]
    if not missing:
        return "", []
    if moves:
        return (f"{folder.name} still owes: {_listed(missing)}. Its 'run:' line stays until that is "
                f"done."), []
    return (f"{folder.name} cannot close, it still owes: {_listed(missing)}. Finish these, or, if the user "
            f"drops the feature, add the line 'dropped: <the user's own words, date>' to the head of "
            f"feature.md in the same edit."), []


def _finding_earned(path: Path) -> bool:
    """The last wave of its scope is green and was recorded after the finding was written."""
    scope, waves = head(path, "scope"), []
    for wave in path.parent.glob("*-wave-*.md"):
        if head(wave, "scope") == scope:
            waves.append((head(wave, "at"), wave.name, wave))
    if not path.is_file() or not waves:
        return False
    last = max(waves)[2]
    return head(last, "result") == "CLEAN" and last.stat().st_mtime >= path.stat().st_mtime


def _edited(tool: str, call: dict, facts: Facts) -> tuple[str, list]:
    path = Path(str(call.get("file_path") or ""))
    where = re.search(r"/(work|private/findings)/(.+)\.md$", norm(path.as_posix()))
    if not where or not facts.in_trees(path.as_posix()):
        return "", []
    before = facts.text(path)
    after = written(tool, call, before)
    inside = where.group(2).split("/")
    if len(inside) == 2 and inside[1] == "feature":
        return _feature(path.parent, before, after, facts)
    if not done_text(after) or done_text(before):
        return "", []
    name = show(path, facts.home)
    if "milestones" in inside:
        missing = unearned(after, facts.board())
        if missing:
            return (f"{path.name} cannot close: {_listed(missing)}. Do and tick these, or ask the user and "
                    f"record it: orch allow close \"<what the user said>\"."), []
        return "", []
    if where.group(1) == "private/findings" or head(path, "kind").lower() == "finding" \
            or (not before and re.search(r"^kind:[ \t]*finding\b", after[:4000], re.M | re.I)):
        owed_line = lesson_owed(after, facts)
        if owed_line:
            return f"{path.name} cannot close: {owed_line}", []
        if _finding_earned(path):
            return "", []
        return "", [(f"closed:{name}", "1", f"{path.name} is closed with no green review wave since: say "
                                            f"how it was mended.")]
    if inside[0] in ("briefs", "decisions"):
        return "", [(f"closed:{name}", "1", f"{path.name} is closed: tell the user which "
                                            f"{inside[0][:-1]} no longer holds.")]
    return "", []


def _run_commands(command: str, cwd: str, facts: Facts) -> str:
    """Why a shell command may not touch the records it touches."""
    records, milestones, owner = [], [], {}
    for folder in all_features(facts.home):
        mine = [folder / "feature.md", folder / "pages.md", folder / "milestones" / "*",
                *[p for p in (folder / "reviews").glob("*.md")
                  if not (is_done(p) or head(p, "kind").lower() == "not-a-fault")],
                *_findings(folder, facts)]
        records += mine
        opened = open_milestones(folder)
        milestones += opened
        owner.update({p: folder for p in [*mine, *opened]})
    for path in changed(command, cwd, records, milestones):
        missing = owed(owner[path], facts, enough=True)
        if missing:
            return (f"This command changes or removes {show(path, facts.home)} while {owner[path].name} "
                    f"still owes: {_listed(missing)}. Finish these first; a record is changed with Edit "
                    f"or Write.")
    return ""


def release_rule(tool: str, call: dict, command: str, cwd: str, facts: Facts) -> tuple[str, list]:
    """(refusal, remarks) for a call that closes, hands over or removes a record."""
    if tool in ("Edit", "Write"):
        return _edited(tool, call, facts)
    if command:
        return _run_commands(command, cwd, facts), []
    return "", []
