"""The skills an agent of this project may read: the project's own first, then ours."""

from __future__ import annotations

import re
from pathlib import Path

import kinds
from agents import bare
import domains
from indexes import fitted
from layout import project_file, show
from names import FOLDER
from package import limits, root
from repo import home

PROJECT_FOLDERS = (f"{FOLDER}/skills", ".claude/skills", ".agents/skills")  # the first one wins
_FACT = re.compile(r"^[-* ]*skill[ \t]+([a-z0-9-]+)[ \t]*:[ \t]*(.+?)[ \t\r]*$", re.M | re.I)
DESCRIPTION = 200


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def front(text: str) -> tuple[dict, dict]:
    """(fields, metadata) of a SKILL.md; a value folded over lines is joined."""
    head = re.match(r"\ufeff?---\n(.*?)\n---", text, re.S)
    fields, meta, parent, key = {}, {}, "", ""
    for line in head.group(1).split("\n") if head else []:
        top = re.match(r"([\w-]+):[ \t]*(.*)$", line)
        sub = re.match(r"[ \t]+([\w-]+):[ \t]*(.*)$", line)
        if top:
            parent, key = top.group(1), ""
            fields[parent] = top.group(2)
        elif parent == "metadata" and sub:
            key = sub.group(1)
            meta[key] = sub.group(2)
        elif parent == "metadata" and key:
            meta[key] += " " + line.strip()
        elif parent and parent != "metadata":
            fields[parent] += " " + line.strip()

    def plain(value: str) -> str:
        return re.sub(r"^[>|][+-]?(?:\s+|$)", "", value.strip()).strip().strip("\"'")

    return {k: plain(v) for k, v in fields.items()}, {k: plain(v) for k, v in meta.items()}


def _names(value: str) -> list[str]:
    return re.findall(r"\*|[a-z0-9][a-z0-9-]*", value.lower())


def found(top: Path) -> tuple[dict, list[str]]:
    """({id: (SKILL.md, ours)}, what is wrong) before any filtering. An id is taken by the first place."""
    taken, wrong = {}, []
    for ident, value in _FACT.findall(_read(project_file(top))):
        ident, value = ident.lower(), value.strip("`\"' ")
        if value.lower() == "none":
            taken[ident] = None
            continue
        path = top / value
        path = path / "SKILL.md" if path.is_dir() else path
        taken[ident] = (path, False) if path.is_file() else None
        if not path.is_file():
            wrong.append(f"skill {ident}: the project facts name {value}, which is not there. "
                         f"Correct the line.")
    places = [(top / folder, False) for folder in PROJECT_FOLDERS] + [(root() / "library", True)]
    for folder, ours in places:
        for path in sorted(folder.glob("*/SKILL.md")):
            taken.setdefault(path.parent.name.lower(), (path, ours))
    return {ident: place for ident, place in taken.items() if place}, wrong


def _of_kinds() -> tuple[list[str] | None, set[str]]:
    """(the project's kinds, or None when nothing says them; the skills those kinds name)."""
    declared = kinds.declared()
    if not declared and not kinds.says_none():
        return None, set()
    named = set()
    for kind in declared:
        named.update(kinds.manifest_of(kind).get("skills", []))
    return declared, named


def listed(top: Path, agent: str = "") -> tuple[list[str], list[str]]:
    """(one line per skill, what is wrong) for this project and, when named, this agent."""
    taken, wrong = found(top)
    declared, named = _of_kinds()
    role = domains.find(bare(agent)) if agent else None
    if role:  # a domain's role reads its domain's skills, whatever kinds the project declares
        named = set(named) | set(domains.manifest(role.parent.parent.name).get("skills", []))
    lines = []
    for ident, (path, ours) in sorted(taken.items()):
        fields, meta = front(_read(path))
        users, wanted = _names(meta.get("agents", "")), _names(meta.get("kinds", ""))
        if agent and users and bare(agent) not in users:
            continue
        if declared is not None and "*" not in wanted and ident not in named:
            if (wanted or ours) and not set(wanted) & set(declared):
                continue
        lines.append(f"{ident} | {fields.get('description', '')[:DESCRIPTION]} | {show(path, top)}")
    return lines, wrong


def cmd_skills(args) -> None:
    top = home()
    if not top:
        return
    lines, wrong = listed(top, args.agent or "")
    text = "".join(w + "\n" for w in wrong)
    text += fitted(lines, limits()["files"]["skillsIndex"], f"{FOLDER}/skills/ and the library")
    print(text, end="")
