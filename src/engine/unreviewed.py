"""The code on a long-lived branch that no green review wave read, told from the ledgers' records."""

from __future__ import annotations

from codestate import document_paths, is_document
from ledger import changed_at, ledgers, read_ledger
from pointers import REVIEW, doc
from project import base_ref
from repo import git
from rounds import rounds_verdict

_COMPARED = 20  # reviewed tips whose files are compared, newest first


def _exists(ref: str) -> bool:
    return git("rev-parse", "--verify", "--quiet", ref + "^{commit}") is not None


def _commits(source: str, known: list[str]) -> dict[str, set[str]]:
    """{commit: its code files} on `source` beyond `known`. A merge commit counts what it adds beyond a plain
    merge of its parents: a conflict resolution, or an edit made while merging."""
    log = ["log", "--no-renames", "--name-only", "--format=%x00%h"]
    rest = [source, "--not", *known]
    out = git(*log, "--diff-merges=remerge", *rest)
    if out is None:  # a git older than 2.36
        out = git(*log, "--diff-merges=dense-combined", *rest)
    extra, found = document_paths(), {}
    for block in (out or "").split("\0"):
        commit, _, files = block.partition("\n")
        code = {f for f in files.split("\n") if f and not is_document(f, extra)}
        if code:
            found[commit.strip()] = code
    return found


def _reviewed_tips(found: dict, lasting: set[str]) -> list[str]:
    """Commits a green wave covers: those the ledgers recorded, and green branches holding one of `found`."""
    every = [read_ledger(p) for p in sorted(ledgers(), key=changed_at, reverse=True)]
    holding = set()
    for commit in found:
        refs = git("for-each-ref", "--contains", commit, "--format=%(refname)", "refs/heads", "refs/remotes") or ""
        for ref in refs.split():
            holding.add(ref.removeprefix("refs/heads/").removeprefix("refs/remotes/").removeprefix("origin/"))
    tips = []
    for led in every:
        since = []
        for row in led["rows"]:
            since = [] if row["result"] != "CLEAN" else [*since, row["tip"]]
        tips += [t for t in reversed(since) if t and _exists(t)]
        branch = led["branch"]
        if branch in holding and branch not in lasting and rounds_verdict(branch, known=every) is None:
            tips += [r for r in (branch, f"origin/{branch}") if _exists(r)]
    return tips


def _same_as_reviewed(source: str, found: dict, tips: list[str]) -> dict:
    """Without the files that stand as a reviewed branch left them: it was squashed or picked."""
    base = base_ref()
    for tip in tips[:_COMPARED]:
        fork = git("merge-base", base, tip) if base else None
        changed = set((git("diff", "--name-only", "--no-renames", fork, tip) or "").split("\n")) if fork else set()
        read = {f for f in set().union(*found.values()) & changed
                if git("rev-parse", "--verify", "--quiet", f"{source}:{f}")
                == git("rev-parse", "--verify", "--quiet", f"{tip}:{f}")}
        found = {commit: files - read for commit, files in found.items() if files - read}
        if not found:
            break
    return found


def unread(source: str, lasting: set[str]) -> str | None:
    """Why this long-lived branch may not be pushed, or None."""
    remotes = (git("remote") or "").split()
    published = [f"{r}/{n}" for r in remotes for n in sorted(lasting) if _exists(f"{r}/{n}")]
    if not published or not _exists(source):
        return None
    found = _commits(source, published)
    if not found:
        return None
    tips = _reviewed_tips(found, lasting)
    if tips:
        found = _commits(source, [*published, *tips])
    if found:
        found = _same_as_reviewed(source, found, tips)
    if not found:
        return None
    return (f"This push carries code that no green review wave read ({', '.join(list(found)[:5])}). "
            f"Read {doc(REVIEW)}")
