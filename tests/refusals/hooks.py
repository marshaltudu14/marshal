"""One made-up project in either layout, and one hook of either engine called on it as a tool would.

Old layout: the hand-copied workflow (.claude/...). New layout: the package (.<folder>/...). A session
names its files by what they are; each side says where they lie and what a review record looks like.
"""

import io
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "engine"))
from harness import CORE, FOLDER, Repo, Transcript, posix  # noqa: E402

FACTS = ("Base branch: main\nRelease branches: release\nRelease commands: ship-it\\.sh\n"
         "Heavy commands: build-all\nAgents at once: 2\nWriting agents: 1\nUncommitted files: 3\n")
BOARD = ("# BOARD\nNOW: building\n\n| Feature | Status |\n|---|---|\n| f | active |\n")
MILESTONE = "- [ ] M01-T01 a\n- [ ] M01-CHECK batch check\n- [ ] M01-G01 QA walk\n- [ ] M01-G02 green review\n"


class Side:
    """What both layouts share. `old` is the folder of the old orch.py and gates.py."""

    def __init__(self, old: Path | None = None):
        self.base = Path(os.path.realpath(tempfile.mkdtemp(prefix="replay-")))
        self.old = old
        self.repo = Repo(self.base, "r", {"src/a.py": "a\n", **self.committed()})
        self.tx = Transcript(self.repo.path / ".git" / "t.jsonl")
        self.run = self.init()
        self.command("heartbeat", "beat")
        self.write("board", BOARD)
        self.write("milestone", MILESTONE)
        self.command("bind", "sid", self.run)

    def close(self):
        def writable(function, path, _):
            os.chmod(path, stat.S_IWRITE)
            function(path)
        shutil.rmtree(self.base, onerror=writable)

    # the files of a run
    def path(self, what: str) -> Path:
        return self.repo.path / self.where(what)

    def write(self, what: str, text: str) -> None:
        self.repo.write(self.where(what), text)

    def read(self, what: str) -> str:
        return self.repo.read(self.where(what))

    # the engine
    def command(self, *args, stdin="", me=True) -> str:
        env = {k: v for k, v in os.environ.items() if k != "ORCH_ID"}
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        env["PYTHONIOENCODING"] = "utf-8"
        if me and getattr(self, "run", ""):
            env["ORCH_ID"] = self.run
        done = subprocess.run([sys.executable, str(self.engine), *args], cwd=self.repo.path, env=env,
                              input=stdin, capture_output=True, text=True, encoding="utf-8")
        return done.stdout + done.stderr

    def init(self) -> str:
        return self.command("init", "rp").strip().splitlines()[-1]

    def hook(self, tool: str, call: dict, sid="sid", **more) -> str:
        payload = {"tool_name": tool, "session_id": sid, "cwd": self.repo.here,
                   "transcript_path": posix(self.tx.path), "tool_input": call, **more}
        return self.command("guard", stdin=json.dumps(payload), me=False)

    def stop(self, sid="sid", **more) -> str:
        payload = {"session_id": sid, "transcript_path": posix(self.tx.path), **more}
        return self.command("stopcheck", stdin=json.dumps(payload), me=False)


class Old(Side):
    name = "old"

    def __init__(self, old: Path):
        self.engine = old / "orch.py"
        super().__init__(old)

    def committed(self):
        return {".claude/orchestrate.project.md": FACTS, ".gitignore": ".claude/orch/\n",
                ".claude/workflows/orchestrate/RESUME.md": "resume\n",
                ".claude/workflows/orchestrate/05-stages/step-9-validate.md": "step\n"}

    def where(self, what):
        run = f".claude/orch/{getattr(self, 'run', '')}"
        return {"facts": ".claude/orchestrate.project.md", "board": f"{run}/BOARD.md",
                "plan": f"{run}/f/PLAN.md", "pages": f"{run}/f/PAGES.md",
                "milestone": f"{run}/f/milestones/f-M01.md", "ledger": f"{run}/f/REVIEWS.md",
                "resume": ".claude/workflows/orchestrate/RESUME.md",
                "step": ".claude/workflows/orchestrate/05-stages/step-9-validate.md",
                "closed": f"{run}/f/milestones/committed/c.md", "brief": f"{run}/BRIEFS.md"}[what]

    def break_ledger(self):
        text = self.read("ledger")
        self.write("ledger", re.sub(r"(?m)^\| 1 \|.*CLEAN \|$", "| 1 | half a row", text, count=1))


class New(Side):
    name = "new"
    engine = ROOT / "src" / "engine" / "main.py"

    def committed(self):
        return {f"{FOLDER}/project.md": FACTS,
                f"{FOLDER}/.gitignore": "private/\ndrafts/\nproposals/\nbackup/\nwork/\n"}

    def where(self, what):
        run = f"{FOLDER}/private/runs/{getattr(self, 'run', '')}"
        work = f"{FOLDER}/work/f"
        return {"facts": f"{FOLDER}/project.md", "board": f"{run}/board.md", "plan": f"{work}/plan.md",
                "pages": f"{work}/pages.md", "milestone": f"{work}/milestones/f-M01.md",
                "ledger": f"{work}/reviews/ledger.md", "resume": posix(CORE / "RESUME.md"),
                "step": posix(CORE / "05-stages" / "step-9-validate.md"),
                "closed": f"{work}/milestones/committed/c.md", "brief": f"{FOLDER}/work/briefs/b.md"}[what]

    def path(self, what):
        return Path(self.where(what)) if what in ("resume", "step") else super().path(what)

    def break_ledger(self):
        (self.path("ledger").parent / "2001-01-01-wave-900-feature.md").write_text(
            "kind: wave\nn: 1\n", encoding="utf-8")
