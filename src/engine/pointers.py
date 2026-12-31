"""Where a refusal or a remark sends its reader: the file of the package that covers the situation."""

from __future__ import annotations

from layout import show
from package import core
from repo import home

ENFORCEMENT = "00-core/rules/enforcement.md"
REVIEW = "05-stages/review-rounds.md"
LEDGER = "05-stages/artifacts/reviews-ledger.md"


def doc(part: str) -> str:
    """The path as this run can open it: its pinned copy, as a person would type it."""
    path = core() / part
    top = home()
    return show(path, top) if top else path.as_posix()
