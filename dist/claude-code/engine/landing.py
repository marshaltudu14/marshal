"""Refusing `git merge` and `git push` into the base or a release branch while the review wave is owed.

It reads the commands typed plainly, to catch a slip; it is not tamper-proof.
"""

from __future__ import annotations

import os

import gitfiles
from codestate import is_doc
from pointers import REVIEW, doc
from prcheck import held
from project import base_ref, long_lived, values
from repo import common_dir, git
from rounds import rounds_verdict
from shellwords import git_calls


def _on_base(base: str, remote: str, payload: dict) -> str | None:
    """Why the base may not be pushed: code on it that is not on the remote and did not come from a branch."""
    for sha in (git("rev-list", "--first-parent", "--no-merges", f"{remote}/{base}..{base}") or "").split():
        files = git("diff-tree", "--no-commit-id", "--name-only", "-r", "--root", sha) or ""
        if all(is_doc(f) for f in files.splitlines()):
            continue
        refs = git("for-each-ref", "--contains", sha, "--format=%(refname)", "refs/heads", "refs/remotes") or ""
        names = [r.removeprefix("refs/heads/") if r.startswith("refs/heads/") else r.split("/", 3)[-1]
                 for r in refs.split()]
        names = [n for n in names if n not in (base, "HEAD")]
        if any(long_lived(n) for n in names):
            continue
        if not names:
            return held(f"Commit {sha[:9]} changes code on {base} and no review wave covers it. "
                        f"Read {doc(REVIEW)}", base, payload)
        why = held(rounds_verdict(names[0]), names[0], payload)
        if why:
            return why
    return None


def landing_check(payload: dict) -> str | None:
    """The refusal, or None."""
    if payload.get("tool_name") not in ("Bash", "PowerShell"):
        return None
    command = str((payload.get("tool_input") or {}).get("command") or "")
    own = common_dir()  # before any directory is entered: only the run's repository is held
    entered: dict[str, str] = {}  # the branch each directory is on, as the command leaves it
    for sub, args, where in git_calls(command, str(payload.get("cwd") or "")):
        if sub not in ("checkout", "switch", "merge", "push") or not os.path.isdir(where) \
                or gitfiles.common(where) != own:
            continue
        os.chdir(where)
        plain = [a for a in args if not a.startswith("-")]
        if sub in ("checkout", "switch"):
            new = next((args[i + 1] for i, a in enumerate(args[:-1])
                        if a in ("-b", "-B", "-c", "-C", "--create", "--force-create")), None)
            if plain and "--" not in args:
                entered[where] = new or plain[-1]
            continue
        here = entered.get(where) or git("rev-parse", "--abbrev-ref", "HEAD") or ""
        sources = []
        if sub == "push":
            base = (base_ref() or "").removeprefix("origin/")
            bases = {base, *values("Base branch")}
            for spec in plain[1:] or ["HEAD"]:
                source, colon, target = spec.lstrip("+").partition(":")
                source = here if source == "HEAD" else source.removeprefix("refs/").removeprefix("heads/")
                target = target.removeprefix("refs/").removeprefix("heads/") if colon else source
                if not source or not long_lived(target):
                    continue
                if source in bases and source == target:
                    why = _on_base(source, (plain or ["origin"])[0], payload)
                    if why:
                        return why
                sources.append(source)
        elif long_lived(here) and not {"--abort", "--quit", "--help"} & set(args):
            sources = plain
        for source in sources:
            branch = source.removeprefix("origin/")
            why = held(rounds_verdict(branch, source), branch, payload)
            if why:
                return why
    return None
