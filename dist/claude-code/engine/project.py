"""The project facts, one 'Key: value' line each."""

from __future__ import annotations

import functools
import re

from layout import project_file
from repo import detect_base, git, home

# A line that says nothing is known or wanted is a marker, never a value.
_NOTHING = re.compile(r"\s*(?:<|`?\[(?:unknown|assumed|not found|none|n/a|tbd|todo|to be filled|\?)[^\]]*\]`?\s*$|"
                      r"(?:unknown|none|n/a|tbd|todo|-)\b\W*$|(?:n/a|does not apply),? because)", re.I)
_TAG = re.compile(r"\s*\[(?:unknown|assumed|confirmed|read)\b[^\]]*\]\s*$", re.I)


def values(key: str) -> list[str]:
    """The values of one 'Key: a, b' line of the project facts."""
    return values_in(home(), key)


def values_in(top, key: str) -> list[str]:
    """values() for a home checkout already known."""
    f = project_file(top) if top else None
    if not f or not f.is_file():
        return []
    m = re.search(rf"^[-* ]*{re.escape(key)}[ \t]*:[ \t]*(.+)$",
                  f.read_text(encoding="utf-8", errors="replace"), re.M | re.I)
    if not m or _NOTHING.match(m.group(1)):
        return []
    listed = (_TAG.sub("", v).strip().strip("`") for v in m.group(1).split(","))
    return [v for v in listed if v and not _NOTHING.match(v)]


@functools.lru_cache(maxsize=1)  # asked for every scope of a ledger; one command has one base
def base_ref() -> str | None:
    named = values("Base branch")
    if named:
        for ref in (f"origin/{named[0]}", named[0]):
            if git("rev-parse", "--verify", "--quiet", ref) is not None:
                return ref
    found = detect_base(None)
    if found:
        return found
    for ref in ("main", "master", "develop", "trunk"):
        if git("rev-parse", "--verify", "--quiet", ref) is not None:
            return ref
    return None


def long_lived(branch: str) -> bool:
    base = (base_ref() or "").removeprefix("origin/")
    return branch == base or branch in values("Base branch") + values("Release branches")
