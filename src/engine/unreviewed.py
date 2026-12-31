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


def _git(*args: str) -> str:
    """git's answer; a call that fails leaves the push unchecked, never passed."""
    out = git("-c", "core.quotepath=false", *args)
    if out is None:
        raise RuntimeError(f"git {args[0]} failed")
    return out


def _commits(source: str, known: list[str]) -> dict[str, set[str]]:
    """{commit: its code files} on `source` beyond `known`. A merge commit counts what it adds beyond a plain
    merge of its parents: a conflict resolution, or an edit made while merging."""
    log = ["log", "--no-renames", "--name-only", "--format=%x00%H"]
    rest = [source, "--not", *known]
    out = git("-c", "core.quotepath=false", *log, "--diff-merges=remerge", *rest)
    if out is None:  # a git older than 2.36
        out = _git(*log, "--diff-merges=dense-combined", *rest)
    extra, found = document_paths(), {}
    for block in out.split("\0"):
        commit, _, files = block.partition("\n")
        code = {f for f in files.split("\n") if f and not is_document(f, extra)}
        if code:
            found[commit.strip()] = code
    return found


def _reviewed_tips(source: str, found: dict, lasting: set[str]) -> list[str]:
    """Commits a green wave covers: those the ledgers recorded, and green branches merged into `source`
    since it was published, as a rebased one is."""
    every = [read_ledger(p) for p in sorted(ledgers(), key=changed_at, reverse=True)]
    merged = _git("for-each-ref", "--merged", source, "--format=%(objectname) %(refname:short)",
                  "refs/heads", "refs/remotes")
    heads = {name.removeprefix("origin/"): commit
             for commit, _, name in (line.partition(" ") for line in merged.split("\n")) if commit in found}
    tips = []
    for led in every:
        since = []
        for row in led["rows"]:
            since = [] if row["result"] != "CLEAN" else [*since, row["tip"]]
        tips += [t for t in reversed(since) if t and _exists(t)]
        branch = led["branch"]
        if branch in heads and branch not in lasting and rounds_verdict(branch, heads[branch], every) is None:
            tips.append(heads[branch])
    return tips


def _same_as_reviewed(source: str, found: dict, tips: list[str]) -> dict:
    """Without the files that stand as a reviewed branch left them: it was squashed or picked."""
    base = base_ref()
    for tip in tips[:_COMPARED]:
        fork = git("merge-base", base, tip) if base else None
        if not fork:
            continue
        changed = set(_git("diff", "--name-only", "--no-renames", fork, tip).split("\n"))
        read = changed - set(_git("diff", "--name-only", "--no-renames", tip, source).split("\n"))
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
    tips = _reviewed_tips(source, found, lasting)
    if tips:
        found = _commits(source, [*published, *tips])
    if found:
        found = _same_as_reviewed(source, found, tips)
    if not found:
        return None
    return (f"This push carries code that no green review wave read ({', '.join(c[:9] for c in list(found)[:5])}). "
            f"Read {doc(REVIEW)}")
