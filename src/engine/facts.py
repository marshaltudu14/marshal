"""What is on disk about one run."""

from __future__ import annotations

import os
import re
import subprocess
import time
from pathlib import Path

import gitfiles
from layout import names_feature, norm, open_milestones, portfolio, run_dir, run_features, work
from package import core
from project import values
from repo import home
from rounds import wave_owed
from transcript import NOW

STALE_AGENT_SECONDS = 900


class Facts:
    """What is on disk. `project` reads one line of the project facts."""

    def __init__(self, coord: Path, top: Path, oid: str, project=values, sid: str = "", transcript: str = ""):
        self.coord, self.home, self.oid, self.project = coord, top, oid, project
        self.sid, self.transcript = re.sub(r"[^A-Za-z0-9]", "", sid), transcript
        self.run = run_dir(top, oid)
        self.work = work(top)
        self.steps = core()

    def number(self, key: str, default: int) -> int:
        found = self.project(key)
        m = re.match(r"\s*(\d+)", found[0]) if found else None
        return int(m.group(1)) if m else default

    def text(self, path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        except OSError:
            return ""

    def board(self) -> str:
        return self.text(self.run / "board.md")

    def features(self) -> list[Path]:
        """The open features this run answers for."""
        return run_features(self.home, self.oid)

    def idle_features(self) -> set[str]:
        """Feature folders the board calls paused, parked, queued or on hold."""
        rows = [r for r in self.board().split("\n") if r.startswith("|")]
        idle = set()
        for d in self.features():
            for row in rows:
                if names_feature(row, d.name) and any(
                        re.match(r"\W*(paused|parked|queued|on hold|held)\b", c.strip(), re.I)
                        for c in row.split("|")):
                    idle.add(d.name)
        return idle

    def milestones(self) -> list[Path]:
        """Open milestones of the features that are not idle, newest first."""
        idle = self.idle_features()
        found = [p for f in self.features() if f.name not in idle for p in open_milestones(f)]
        return sorted(found, key=lambda p: -p.stat().st_mtime)

    def current_feature(self) -> Path | None:
        """The board's FEATURE line, else the first Portfolio row that is not idle."""
        board, idle = self.board(), self.idle_features()
        found = re.search(r"^FEATURE:[ \t]*`?([\w.-]+)", board, re.M)
        if found and (self.work / found.group(1)).is_dir():
            return self.work / found.group(1)
        live = [f for f in self.features() if f.name not in idle]
        for cell in portfolio(board):
            for folder in live:
                if names_feature(cell, folder.name):
                    return folder
        return None

    def has_resume(self) -> bool:
        return (self.steps / "RESUME.md").is_file()

    def step_file(self) -> str:
        """The file the NOW line names, as a path under the steps; "" when there is none."""
        m = NOW.search(self.board())
        if not m:
            return ""
        step = m.group(1).replace("\\", "/")
        step = re.sub(r"^.*workflows/orchestrate/|^(?:.*/)?core/|^(?:\.\./)+", "", step)
        return step if (self.steps / step).is_file() else ""

    def agent_alive(self, ident: str, agent: dict) -> bool:
        """A running agent writes its own transcript; a silent one is over."""
        if not self.transcript:
            return True
        t = Path(self.transcript)
        try:
            age = time.time() - (t.parent / t.stem / "subagents" / f"agent-{ident}.jsonl").stat().st_mtime
        except OSError:
            age = time.time() - agent.get("ts", 0)
        return age < STALE_AGENT_SECONDS

    def uncommitted(self, cwd: str) -> int:
        try:
            out = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=cwd or None,
                                 capture_output=True, timeout=0.5, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return 0
        return len(out.stdout.splitlines())

    def current_branch(self, cwd: str) -> str:
        try:
            out = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=cwd or None,
                                 capture_output=True, text=True, timeout=0.5, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return gitfiles.branch(cwd or os.getcwd())
        return out.stdout.strip()

    def in_repository(self, directory: str) -> bool:
        """Does `directory` belong to this repository, in any of its trees?"""
        try:
            out = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=directory,
                                 capture_output=True, text=True, timeout=0.5, check=False)
        except (OSError, subprocess.TimeoutExpired):
            return gitfiles.common(directory) == self.coord.parent.resolve()
        if out.returncode != 0:
            return False
        common = Path(out.stdout.strip())
        common = common if common.is_absolute() else Path(directory) / common
        return common.resolve() == self.coord.parent.resolve()

    def trees(self) -> list[str]:
        """The home checkout and its worktrees, each as a normed folder."""
        if not hasattr(self, "_roots"):
            self._roots = [norm(str(self.home)).rstrip("/") + "/"]
            for link in self.coord.parent.glob("worktrees/*/gitdir"):
                self._roots.append(norm(str(Path(self.text(link).strip()).parent)).rstrip("/") + "/")
        return self._roots

    def in_trees(self, path: str) -> bool:
        """Does a file lie in the home checkout or one of its worktrees?"""
        roots = self.trees()
        path = norm(path)
        return any(path.startswith(root) for root in roots) and "/.git/" not in path and "/node_modules/" not in path

    def relative(self, path: str) -> str:
        """A path of one of the trees as its repository names it, lower case."""
        path = norm(path)
        self.in_trees(path)
        inside = [path[len(root):] for root in self._roots if path.startswith(root)]
        return min(inside, key=len) if inside else path

    def wave_owed(self, feature: str) -> str:
        """The units of a feature whose review wave is not green."""
        return wave_owed(self.work / feature)


def of(coord: Path, oid: str, sid: str = "", transcript: str = "") -> Facts | None:
    """The facts of a run that exists, else None."""
    top = home()
    if not top or not oid or not run_dir(top, oid).is_dir():
        return None
    return Facts(coord, top, oid, values, sid, transcript)
