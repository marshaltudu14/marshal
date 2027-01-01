"""The kinds of the project: the domains its facts name by default, and what the package knows about each."""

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
    return sorted(p.parent.name for p in (root() / "domains").glob("*/domain.json"))


def manifest_of(name: str) -> dict:
    """The domain.json of one domain; empty when it cannot be read."""
    try:
        return json.loads((root() / "domains" / name / "domain.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def surfaces(taken: tuple = ()) -> list[str]:
    """What is looked at: the surfaces of the project's kinds and of the domains a feature takes. A project
    whose kinds have no screen, or that no kind fits (`kinds: []`), is looked at as its user uses it."""
    names, out = declared(), []
    if not names:
        out = [] if says_none() else list(TODAY)
    for name in dict.fromkeys([*names, *taken]):
        found = manifest_of(name)
        for item in found.get("surfaces", []) if found else TODAY if name in names else []:
            item = str(item.get("id", "") if isinstance(item, dict) else item).lower()
            if item and item not in out:
                out.append(item)
    return out or [USE]
