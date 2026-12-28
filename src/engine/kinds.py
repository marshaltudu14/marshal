"""The kinds of the project, and what the package knows about each."""

import json
import re

from layout import project_file
from package import root
from repo import home

TODAY = ["web", "phone"]  # the page looks owed while nothing says which surfaces a project has
USE = "use"  # the one column of a project without a screen


def _facts() -> str:
    top = home()
    try:
        return project_file(top).read_text(encoding="utf-8", errors="replace") if top else ""
    except OSError:
        return ""


def says_none() -> bool:
    return bool(re.search(r"^kinds:[ \t]*\[[ \t]*\]", _facts(), re.M))


def declared() -> list[str]:
    """The `kinds:` of the project facts, written in one line or as a list."""
    text = _facts()
    found = re.search(r"^kinds:[ \t]*(.*)$((?:\r?\n[ \t]*-[ \t]+.*$)*)", text, re.M)
    if not found:
        return []
    values = found.group(1).strip().strip("[]").split(",")
    values += re.findall(r"^[ \t]*-[ \t]+(.*)$", found.group(2), re.M)
    listed = (v.strip().strip("\"'`") for v in values)
    return [v for v in listed if v and v.lower() != "unknown"]


def known() -> list[str]:
    return sorted(p.parent.name for p in (root() / "kinds").glob("*/kind.json"))


def manifest_of(name: str) -> dict:
    """The kind.json of one kind; empty when it cannot be read."""
    try:
        return json.loads((root() / "kinds" / name / "kind.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def surfaces() -> list[str]:
    """What is looked at: the surfaces of the project's kinds. A project whose kinds have no screen, or
    that no kind fits (`kinds: []`), is looked at as its user uses it."""
    names, out = declared(), []
    if not names:
        return [USE] if says_none() else TODAY
    for name in names:
        try:
            listed = json.loads((root() / "kinds" / name / "kind.json").read_text(encoding="utf-8"))["surfaces"]
        except (OSError, ValueError, KeyError):
            listed = TODAY
        for item in listed:
            item = str(item.get("id", "") if isinstance(item, dict) else item).lower()
            if item and item not in out:
                out.append(item)
    return out or [USE]
