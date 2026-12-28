"""The kinds of the project, and what the package knows about each."""

import json
import re

from layout import project_file
from package import root
from repo import home

TODAY = ["web", "phone"]  # the page looks owed while nothing says which surfaces a project has


def declared() -> list[str]:
    """The `kinds:` of the project facts, written in one line or as a list."""
    top = home()
    try:
        text = project_file(top).read_text(encoding="utf-8", errors="replace") if top else ""
    except OSError:
        return []
    found = re.search(r"^kinds:[ \t]*(.*)$((?:\r?\n[ \t]*-[ \t]+.*$)*)", text, re.M)
    if not found:
        return []
    values = found.group(1).strip().strip("[]").split(",")
    values += re.findall(r"^[ \t]*-[ \t]+(.*)$", found.group(2), re.M)
    return [v.strip().strip("\"'`") for v in values if v.strip().strip("\"'`")]


def known() -> list[str]:
    return sorted(p.parent.name for p in (root() / "kinds").glob("*/kind.json"))


def surfaces() -> list[str]:
    """The surfaces a page is looked at on: those of the project's kinds; none for a kind without a screen."""
    names, out = declared(), []
    if not names:
        return TODAY
    for name in names:
        try:
            listed = json.loads((root() / "kinds" / name / "kind.json").read_text(encoding="utf-8"))["surfaces"]
        except (OSError, ValueError, KeyError):
            listed = TODAY
        for item in listed:
            item = str(item.get("id", "") if isinstance(item, dict) else item).lower()
            if item and item not in out:
                out.append(item)
    return out
