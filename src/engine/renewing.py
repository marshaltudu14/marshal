"""A person renews the copy each open run keeps, from the installed package: `git <package>-renew`."""

from __future__ import annotations

import atterminal
import runs
from layout import private
from names import FOLDER, PACKAGE
from package import manifest
from repo import git, home
from say import die

ALIAS = f"{PACKAGE}-renew"
WORD = "renew-pins"  # the engine command the alias runs
# Git runs this with its own shell, so one line serves every shell a person types in.
_CALL = f'!sh "$(git rev-parse --git-common-dir)/orchestration/launch" {WORD}'


def offer() -> None:
    """Give this repository the short command."""
    if git("config", "--local", "--get", f"alias.{ALIAS}") != _CALL:
        git("config", "--local", f"alias.{ALIAS}", _CALL)


def cmd_renew(args) -> None:
    if not atterminal.at_terminal():
        die(f"only a person renews a run's copy of the checks: type `git {ALIAS}` in your own terminal, "
            f"in the project folder. It does not run from a script or an agent.")
    top = home()
    held = sorted(p.parent for p in (private(top) / "runs").glob("*/pinned")) if top else []
    if not held:
        print("Nothing to renew: no open run here has its own copy.")
        return
    runs.check(top)
    version = manifest()[0]
    print(f"Renewing from the installed version {version}:")
    failed = False
    for run in held:
        try:
            before = runs.repin(run)
        except OSError:
            failed = True
            print(f"  not renewed: {run.name} (its files are in use; close its session and type it again)")
        else:
            print(f"  {run.name}: {before} -> {version}")
    if failed:
        raise SystemExit(1)
