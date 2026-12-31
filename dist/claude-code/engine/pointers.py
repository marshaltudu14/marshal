"""Where a refusal or a remark sends its reader: the file of the package that covers the situation."""

from __future__ import annotations

from package import core

ENFORCEMENT = "00-core/rules/enforcement.md"
REVIEW = "05-stages/review-rounds.md"
LEDGER = "05-stages/artifacts/reviews-ledger.md"


def doc(part: str) -> str:
    """The full path of the run's pinned copy: it opens from any worktree."""
    return (core() / part).as_posix()
