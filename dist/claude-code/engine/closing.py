"""A gate or a milestone closes only with its record and its page looks."""

from __future__ import annotations

import re
from pathlib import Path

from edits import written
import study
from facts import Facts
from kinds import surfaces
from layout import done_text, head, is_record, norm
from lesson_files import folders
from pointers import doc
from shellwords import mask

MILESTONE = "05-stages/artifacts/milestone-file.md"

_TICK = re.compile(r"^\s*- \[[xX]\]\s+(M\d+\w*)-(CHECK|G\d+[\w-]*)\b(.*)$", re.M)
# A gate is known by its words; run files use the numbers for other things too.
_GATES = (("batch", r"batch check"), ("walk", r"QA walk"), ("scale", r"scale pass"),
          ("wave", r"green review|review wave"))


def lesson_owed(finding: str, facts: Facts) -> str:
    """Why a finding may not close: it says neither which lesson holds the fault nor why none does."""
    found = re.search(r"^lesson:[ \t]*(.*?)[ \t\r]*$", finding[:4000], re.M | re.I)
    value = found.group(1).strip("`") if found else ""
    if re.match(r"none\b\W+\w", value, re.I):
        return ""
    name = norm(value).rsplit("/", 1)[-1]
    name = name if name.endswith(".md") else name + ".md"
    if value and any(p.name.lower() == name for folder in folders(facts.home) for p in folder.glob("*.md")):
        return ""
    return ("add the line 'lesson: <file under lessons/>' to its head, or 'lesson: none, <why>' when the "
            "fault cannot happen again. orch lesson new writes a lesson.")


def closing(tool: str, call: dict, cwd: str, facts: Facts) -> tuple[list, list[str]]:
    """(gate lines newly ticked, milestones newly closed) by this call."""
    ticks, closed = [], []
    if tool in ("Edit", "Write"):
        path = norm(call.get("file_path") or "")
        if not is_record(path):
            return ticks, closed
        before = facts.text(Path(call["file_path"]))
        after = written(tool, call, before)
        if "/milestones/" in path:
            if done_text(after) and not done_text(before):
                closed.append((milestone_of(call["file_path"]), Path(call["file_path"]).parent.parent))
            had = {m.group(1, 2) for m in _TICK.finditer(before)}
            opened = {(m.group(1), m.group(2)): m.group(3)
                      for m in re.finditer(r"^\s*- \[ \]\s+(M\d+\w*)-(CHECK|G\d+[\w-]*)\b(.*)$", before, re.M)}
            for m in _TICK.finditer(after):
                if m.group(1, 2) in had:
                    continue
                words = opened.get(m.group(1, 2), m.group(3))
                gate = "batch" if m.group(2) == "CHECK" else next(
                    (name for name, pattern in _GATES if re.search(pattern, words, re.I)), "")
                if gate:
                    ticks.append((m.group(0), m.group(1), m.group(2), gate, after, Path(call["file_path"])))
        elif path.endswith("/plan.md"):
            def done(text):
                return set(re.findall(r"^\|\s*(M\d+\w*)\s*\|(?:.*\|)?\s*committed\b", text, re.M | re.I))
            closed = [(m, Path(call["file_path"]).parent) for m in sorted(done(after) - done(before))]
    elif tool in ("Bash", "PowerShell"):
        command = str(call.get("command") or "")
        if re.search(r"(?:^|[;&|\n])\s*(rm|git rm|mv|Remove-Item|Move-Item)\b", mask(command)):
            for m in re.finditer(r"([\w./\\:-]*milestones[/\\](?:[\w.-]*?-)?(M\d+\w*)\.md)", command):
                closed.append((m.group(2), None))
    return ticks, closed


def milestone_of(path: str) -> str:
    """The milestone a file is for; "" when its name does not say, which holds every page."""
    found = re.search(r"(?:^|-)(M\d+\w*)\.md$", Path(path).name)
    return found.group(1) if found else ""
def unlooked(folder: Path, milestone: str, facts: Facts) -> list[str]:
    """Pages of pages.md that a closing milestone touched, or any, with no look.

    | page | <one column per surface> | touched by | waits for |
    An empty surface cell is a look owed, and so is a surface of the project with no column; `n/a`
    says the page has no such surface. A page that waits for a later milestone only has to open, so it
    holds nothing.
    """
    wanted = surfaces(tuple(re.findall(r"[a-z0-9-]+", head(folder / "feature.md", "domains"))))
    owed, columns = [], ["page", "web", "phone", "touched by", "waits for"]
    for line in facts.text(folder / "pages.md").split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.strip().startswith("|"):
            continue
        if cells[0].lower() == "page":
            columns = [c.lower() for c in cells]
            continue
        if len(cells) != len(columns) or not cells[0].strip("-: ") or "touched by" not in columns:
            continue
        row = dict(zip(columns, cells))
        later = set(re.findall(r"M\d+\w*", row.get("waits for", "")))
        if milestone:
            if milestone not in re.findall(r"M\d+\w*", row["touched by"]) or later - {milestone}:
                continue
        looked_at = columns[1:columns.index("touched by")]
        if any(not row.get(surface) for surface in set(wanted) | set(looked_at)):
            owed.append(row["page"])
    return owed


def _study_owed(tool: str, call: dict, milestone: str, folder: Path | None, facts: Facts) -> str:
    found = [folder] if folder else [d for d in facts.features() if any((d / "milestones").glob(f"*{milestone}.md"))]
    for feature in found:
        text = facts.board() + "".join(facts.text(p) for p in (feature / "milestones").glob(f"*{milestone}.md"))
        if tool in ("Edit", "Write"):
            path = Path(str(call.get("file_path") or ""))
            text += "\n" + written(tool, call, facts.text(path))
        why = study.owed(feature, milestone, text)
        if why:
            return f"{milestone} cannot close: {why}. Read {doc('05-stages/study.md')}"
    return ""


def close_refusal(tool: str, call: dict, cwd: str, facts: Facts) -> tuple[str, str]:
    """(why a gate or milestone may not be closed, a remark)."""
    ticks, closed = closing(tool, call, cwd, facts)
    for line, ms, ident, gate, after, path in ticks:
        if re.search(r"\bN/A\b", line):
            continue
        record, name = {"batch": (r"BATCH\s+\S+\s*:\s*PASS", "BATCH <n>: PASS"),
                        "walk": (rf"QA\s+{ms}\s*:\s*(PASS|N/A)", f"QA {ms}: PASS"),
                        "scale": (rf"SCALE\s+{ms}\s*:", f"SCALE {ms}:")}.get(gate, ("", ""))
        if record and not re.search(record, after + "\n" + facts.board()):
            return (f"{ms}-{ident} is ticked without its record, the line '{name} ...' in the milestone file "
                    f"or the Board. Read {doc(MILESTONE)}"), ""
        if gate == "wave":
            owed = facts.wave_owed(path.parent.parent.name) or ", ".join(
                unlooked(path.parent.parent, "", facts)[:4])
            if owed:
                return (f"{ms}-{ident} is ticked while a review wave or a page look is owed: {owed[:120]}. "
                        f"Read {doc(MILESTONE)}"), ""
    for milestone, folder in closed:
        why = _study_owed(tool, call, milestone, folder, facts)
        if why:
            return why, ""
        folders = [folder] if folder else [d for d in facts.features() if (d / "pages.md").is_file()]
        for f in folders:
            owed = unlooked(f, milestone, facts)
            if owed:
                return (f"{milestone} cannot close: no look is recorded for {', '.join(owed[:4])} in "
                        f"{f.name}/pages.md. Read {doc(MILESTONE)}"), ""
        if folder and not (folder / "pages.md").is_file():
            return "", f"{folder.name} has no pages.md, so no page look is held for {milestone}."
    return "", ""
