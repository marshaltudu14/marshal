"""A run keeps the version it started with: its own copy of the steps, kinds and engine."""

import hashlib
import re
import shutil
import time
from pathlib import Path

import kinds
from layout import run_dir, run_features
from names import FOLDER, PACKAGE, RENEW, TITLE
from package import manifest, root
from project import values
from repo import root as coord
from say import die
from store import read_json, write_json

FORMAT = 1  # the newest shape of project files this engine knows
PARTS = ("core", "domains", "library", "engine")
NOT_COMMITTED = ("private/", "drafts/", "proposals/", "backup/")
PLAN = ("work/", "skills/")  # committed only where the plan is shared


def check(home: Path) -> None:
    """Stop before a run starts on a project this package cannot serve."""
    declared = values("format")
    found = re.match(r"\d+", declared[0]) if declared else None
    if found and int(found.group(0)) > FORMAT:
        die(f"this project's files are newer than the installed {TITLE}: update the package, "
            f"then start the run again")
    unknown = [k for k in kinds.declared() if k not in kinds.known()]
    if unknown:
        die(f"the project facts name the kind '{unknown[0]}', which this version of {TITLE} does not"
            f"have (it has: {', '.join(kinds.known()) or 'none'}). The run does not start: update the "
            f"package or correct the 'kinds:' line.")


def ignore(home: Path) -> None:
    """Keep what is private, and work that is not shared, out of commits."""
    folder = home / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    shared = values("Plan shared")
    ours = list(NOT_COMMITTED) + ([] if shared and shared[0].lower().startswith("yes") else list(PLAN))
    path = folder / ".gitignore"
    before = path.read_text(encoding="utf-8").splitlines() if path.is_file() else []
    lines = ours + [l for l in before if l not in (*NOT_COMMITTED, *PLAN)]
    if lines != before:
        path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))


def _engine_mark() -> str:
    mark = hashlib.sha256()
    for path in sorted((root() / "engine").rglob("*")):
        if path.is_file() and "__pycache__" not in path.parts:
            mark.update(path.name.encode() + path.read_bytes().replace(b"\r\n", b"\n"))
    return mark.hexdigest()[:12]


def _changes(version: str) -> list[str]:
    """Said on the first run on a new version."""
    seen = coord() / "version"
    before = read_json(seen, None)
    current = {"version": version, "engine": _engine_mark()}
    if before == current:
        return []
    write_json(seen, current)
    if not before:
        return []
    changed = "yes" if before.get("engine") != current["engine"] else "no"
    return [f"{TITLE}: first run on version {version} (before: {before.get('version')}). "
            f"Programs that run on your computer changed: {changed}."]


def _copy(half: Path) -> None:
    shutil.rmtree(half, ignore_errors=True)
    for part in PARTS:
        if (root() / part).is_dir():
            shutil.copytree(root() / part, half / part, ignore=shutil.ignore_patterns("__pycache__"))
    for names in (root() / "name.json", root().parent / "name.json"):
        if names.is_file():  # an unbuilt tree takes its names from name.json
            shutil.copy2(names, half / "name.json")
            break


def _pin(run: Path) -> None:
    pinned = run / "pinned"
    if pinned.exists():
        return
    _copy(run / "pinned.tmp")
    (run / "pinned.tmp").replace(pinned)


def _swap(run: Path) -> None:
    """Put the new copy where the old one was; the old one stays when that cannot be done."""
    pinned, old = run / "pinned", run / "pinned.old"
    shutil.rmtree(old, ignore_errors=True)
    pinned.replace(old)
    try:
        (run / "pinned.tmp").replace(pinned)
    except OSError:
        old.replace(pinned)
        raise
    shutil.rmtree(old, ignore_errors=True)


def repin(run: Path) -> str:
    """Give an open run the installed package's copy; the version it had."""
    before = read_json(run / "run.json", {}).get("version", "unknown")
    version, tool = manifest()
    try:
        _copy(run / "pinned.tmp")
        _swap(run)
    finally:
        shutil.rmtree(run / "pinned.tmp", ignore_errors=True)
    write_json(run / "run.json", {"version": version, "tool": tool})
    return before


def kept_note(run: Path, kept: str, version: str) -> str:
    """Said while a run keeps another version than the installed one."""
    said = (f"{TITLE}: this run keeps version {kept}; the installed one is {version}. Agent definitions "
            f"follow the installed version after a restart.")
    if _sends_general_agents(run / "pinned"):
        return said + (f" This run's steps send agents that the installed version no longer has (builder, reader, "
                       f"planner): send each role's own agent, `{PACKAGE}:<role>`, with no ROLE line. To update "
                       f"this run's steps too, type `git {RENEW}` in your own terminal, then restart the session.")
    return said + f" To give the run the installed version, type `git {RENEW}` in your own terminal."


def _sends_general_agents(pinned: Path) -> bool:
    """Is the run's copy from a version that sent each role with one of three general agents?"""
    try:
        return bool(re.search(r"^RUNNERS =", (pinned / "engine" / "domains.py").read_text(encoding="utf-8"), re.M))
    except OSError:
        return False


def start(home: Path, oid: str) -> list[str]:
    """Make the run's folder and copy; the words to say about its version."""
    run = run_dir(home, oid)
    run.mkdir(parents=True, exist_ok=True)
    ignore(home)
    version, tool = manifest()
    said = _changes(version)
    fresh = not (run / "pinned").exists()
    _pin(run)
    kept = read_json(run / "run.json", None)
    if not kept or fresh:  # a run whose copy was removed gets the installed one
        write_json(run / "run.json", {"version": version, "tool": tool})
    elif kept.get("version") != version:
        said.append(kept_note(run, kept.get("version"), version))
    return said


HELD_DAYS = 7


def holds(home: Path, oid: str) -> bool:
    """Is this run still in use? A quiet heartbeat and a merged branch do not end it: a run goes on after each
    merge. It ends when it is swept, or when nothing of it is open and its Board is old."""
    board = run_dir(home, oid) / "board.md"
    try:
        recent = time.time() - board.stat().st_mtime < HELD_DAYS * 86400
    except OSError:
        return False
    return recent or bool(run_features(home, oid, unclaimed=False))


def close(home: Path, oid: str) -> None:
    for name in ("pinned", "pinned.tmp", "pinned.old"):
        shutil.rmtree(run_dir(home, oid) / name, ignore_errors=True)
