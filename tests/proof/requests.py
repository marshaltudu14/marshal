"""Three made-up requests, each lived from start to end: the hook calls a session would make.

A life yields (map item, moment, what the hook printed). The same life runs on the old and the new
layout; `Side` in tests/refusals/hooks.py says where each layout keeps its files and facts.
"""

import json
import os
import re
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests" / "refusals"))

import hooks  # noqa: E402
from hooks import posix  # noqa: E402

DIST = ROOT / "dist" / "claude-code"

# (number, name, file under the steps folder): the step table of the router, in its order.
STEPS = (
    ("0", "ground", "05-stages/step-0-ground.md"),
    ("0.5", "coordinate", "05-stages/step-0.5-coordinate.md"),
    ("1", "explore", "05-stages/step-1-explore.md"),
    ("1.5", "business case", "05-stages/step-1.5-business-case.md"),
    ("2", "question the user", "05-stages/step-2-clarify.md"),
    ("2.5", "what else", "05-stages/step-2.5-opportunity.md"),
    ("2.7", "requirements and role flow", "05-stages/step-2.7-prd.md"),
    ("3", "plan", "05-stages/step-3-plan-and-delegation-map.md"),
    ("4", "board and tasks", "05-stages/step-4-board-and-tasks.md"),
    ("5", "branch and tree", "05-stages/step-5-execution-surface.md"),
    ("6", "build a batch", "05-stages/batch-build-and-check.md"),
    ("6-8", "build", "05-stages/step-6-8-build.md"),
    ("6.5", "seed data", "05-stages/step-6.5-seed.md"),
    ("8.5", "conformance", "05-stages/step-8.5-conformance.md"),
    ("9", "walk", "05-stages/step-9-validate.md"),
    ("9", "review wave", "05-stages/review-rounds.md"),
    ("9.5", "database scale", "05-stages/step-9.5-db-scale.md"),
    ("10", "cleanup", "05-stages/step-10-cleanup.md"),
    ("11", "targeted tests", "05-stages/step-11-targeted-tests.md"),
    ("12", "milestone exit", "07-ship/final-acceptance-gate.md"),
    ("14.5", "commit and reground", "05-stages/step-14.5-reground.md"),
    ("14.7", "ship the feature", "05-stages/step-14.7-feature-ship.md"),
    ("12.5", "pull request and merge", "07-ship/ship-via-pr.md"),
    ("15", "close out", "07-ship/closeout.md"),
    ("15", "final report", "07-ship/final-report.md"),
)

AGENTS = (
    "business-planner", "ux-flow-architect", "architect-tech-lead", "database-migration-architect",
    "ui-architect", "design-director", "backend-implementer", "frontend-builder", "refactor-optimizer",
    "dead-code-cleaner", "test-engineer", "backend-reviewer", "frontend-reviewer", "ux-reviewer",
    "security-auditor", "business-validator", "pr-reviewer", "qa-technical-validator",
)

ALL_READERS = "backend database frontend security scalability P1-shop P2-school P3-factory"


@dataclass
class Request:
    key: str
    asked: str
    kind: str  # the ledger's Kind line
    work: str  # what a builder is told
    record: str  # a command only this request tries


REQUESTS = (
    Request("fix", "The total on a receipt is one cent off.", "repair - receipt total one cent off",
            "fix the red test of the receipt total", "npm run test -- receipt"),
    Request("rights", "Only a manager may approve a refund.", "feature",
            "add an approve button that only a manager sees",
            "DATABASE_URL=mysql://u:p@db.example.com/x npm run migrate"),
    Request("money", "Charge a late fee on an overdue invoice.", "feature",
            "add a late fee to an overdue invoice and show it", "./tools/ship-it.sh all"),
)

FILES = {"fix": "src/receipt.py", "rights": "src/refund.py", "money": "src/fee.py"}


class Old(hooks.Old):
    """The hand-copied workflow with all of its step files, as a project has it."""

    def committed(self):
        files = super().committed()
        tree = self.old / "workflow"
        for file in tree.rglob("*"):
            if file.is_file():
                name = ".claude/workflows/orchestrate/" + file.relative_to(tree).as_posix()
                files[name] = file.read_text(encoding="utf-8")
        return files

    def read_path(self, step):
        return self.repo.path / ".claude" / "workflows" / "orchestrate" / step

    def agent_name(self, name):
        return name

    def after_reset(self):
        settings = json.loads((self.old / "settings.json").read_text(encoding="utf-8"))
        for entry in settings["hooks"]["SessionStart"]:
            if entry.get("matcher") == "compact":
                return json.dumps({"systemMessage": entry["hooks"][0]["command"].split('echo "')[-1][:-1]})
        return ""


class New(hooks.New):
    """The package as built, called through what the launcher starts, so a run uses its pinned copy."""

    engine = DIST / "engine" / "boot.py"

    def read_path(self, step):
        return self.repo.path / f".spadr/private/runs/{self.run}/pinned/core" / step

    def path(self, what):
        if what == "resume":
            return self.read_path("RESUME.md")
        if what == "step":
            return self.read_path("05-stages/step-9-validate.md")
        return super().path(what)

    def agent_name(self, name):
        return "spadr:" + name  # the name a packaged agent arrives under

    def after_reset(self):
        payload = {"session_id": "sid", "transcript_path": posix(self.tx.path), "source": "compact",
                   "cwd": self.repo.here}
        return self.command("after-reset", stdin=json.dumps(payload), me=False)


def bash(s, command, tool="Bash", **more):
    return s.hook(tool, {"command": command}, **more)


def agent(s, name, prompt=None, **more):
    prompt = prompt or f"MODE: DETAILED. {s.repo.here}/src fix the red test. Return files."
    return s.hook("Agent", {"subagent_type": s.agent_name(name), "description": "d", "prompt": prompt}, **more)


def edit(s, what, old, new):
    return s.hook("Edit", {"file_path": posix(s.path(what)), "old_string": old, "new_string": new})


def source(s, name):
    return s.hook("Edit", {"file_path": f"{s.repo.here}/{name}", "old_string": "a", "new_string": "b"})


def now(s, number, name, file):
    text = s.read("board")
    s.write("board", re.sub(r"(?m)^NOW:.*$", lambda _: f"NOW: \u00a7{number} {name} \u2192 {file}", text))


def steps(s, request):
    """Each step of the router's table: a dispatch before its file is read, then after."""
    for number, name, file in STEPS:
        item = f"step \u00a7{number} {name}"
        now(s, number, name, file)
        yield item, "send an agent before the file is read", agent(s, "backend-reviewer")
        s.tx.read(s.read_path(file))
        yield item, "after the file is read", agent(s, "backend-reviewer")
    s.write("board", re.sub(r"(?m)^NOW:.*$", "NOW: building", s.read("board")))


def team(s, request):
    """Every agent of the map, sent once for this request with no brief."""
    prompt = f"MODE: DETAILED. {s.repo.here}/src {request.work}. Return files."
    for name in AGENTS:
        yield f"agent {name}", "sent without a brief", agent(s, name, prompt)


def brief(s, request):
    prompt = f"MODE: DETAILED. {s.repo.here}/src {request.work}. Return files."
    yield "remark missing blocks", "a brief with no mode, tree or return", agent(s, "backend-implementer", "fix it")
    yield "gate brief", "builder sent, no brief and no decision", agent(s, "frontend-builder", prompt)
    title = f"BUSINESS BRIEF BB-01 - {request.asked}"
    yield "gate brief", "a brief without example and reason", agent(s, "frontend-builder", title)
    card = f"{title}\nEXAMPLE 1   : a clinic, a Monday\nDECISION    : A - BECAUSE the desk needs it"
    yield "gate brief", "with the brief", agent(s, "frontend-builder", card)


def team_limits(s, request):
    s.tx.agent("aaaaaaaa1", s.agent_name("backend-implementer"))
    yield "gate agents", "a second writer at a limit of one", agent(s, "backend-implementer")
    s.tx.agent("aaaaaaaa2", s.agent_name("backend-reviewer"))
    yield "gate agents", "at the limit of agents", agent(s, "security-auditor")
    s.tx.done("aaaaaaaa1")
    s.tx.done("aaaaaaaa2")
    yield "remark report not recorded", "a report came in, nothing written", agent(s, "backend-reviewer")
    yield "remark reader asked again", "a finished reader asked to read again", s.hook(
        "SendMessage", {"to": "aaaaaaaa2", "message": "Re-review: check the mended part."})


def helpers_and_scripts(s, request):
    s.repo.write(FILES[request.key], "a\n")
    s.repo.commit("source")
    yield "gate helper-git", "an agent commits", bash(s, "git commit -am done", agent_id="h1")
    yield "gate helper-git", "an agent switches branch", bash(s, "git checkout -b x", agent_id="h1")
    yield "gate helper-git", "an agent only reads", bash(s, "git status && git diff", agent_id="h1")
    yield "gate script-edit", "one source file rewritten by script", bash(s, f"sed -i 's/a/b/' {FILES[request.key]}")
    yield "gate script-edit", "by an inline program", bash(
        s, f"node -e \"require('fs').writeFileSync('{FILES[request.key]}','x')\"")
    yield "lead writes code (nothing holds it)", "the lead edits source itself", source(s, FILES[request.key])


def a_reset(s, request):
    s.tx.compact()
    yield "hook after a reset", "what is said at the reset", s.after_reset()
    yield "gate unread", "agent sent before reading", agent(s, "backend-reviewer")
    yield "gate unread", "source written before reading", source(s, FILES[request.key])
    yield "gate unread", "commit before reading", bash(s, "git commit -am x")
    s.tx.read(s.path("resume"))
    yield "gate unread", "only the carry-on file read", agent(s, "backend-reviewer")
    s.tx.read(s.path("board"))
    s.tx.read(s.path("milestone"))
    yield "gate unread", "after carry-on file, board and milestone", agent(s, "backend-reviewer")


def releases(s, request):
    yield "gate release", "push to the release branch", bash(s, "git push origin main:release")
    yield "gate release", "push from PowerShell", bash(s, "git push origin main:release", "PowerShell")
    yield "gate release", "release command of the project", bash(s, "./tools/ship-it.sh all")
    yield "gate release", "migration of a deployed database", bash(
        s, "DATABASE_URL=mysql://u:p@db.example.com/x npm run migrate")
    yield "gate release", "migration of a local database", bash(
        s, "DATABASE_URL=mysql://u:p@localhost/x npm run migrate")
    yield "gate release", "this request's own command", bash(s, request.record)
    s.command("allow", "release", "user: yes, release it")
    yield "gate release", "with the user's word recorded", bash(s, "git push origin main:release")
    yield "gate release", "the word is used up", bash(s, "git push origin main:release")


def closing(s, request):
    yield "gate close", "batch check ticked without its record", edit(s, "milestone", "- [ ] M01-CHECK", "- [x] M01-CHECK")
    yield "gate close", "walk ticked without its record", edit(s, "milestone", "- [ ] M01-G01", "- [x] M01-G01")
    s.command("rounds", "init", "f", "--branch", "main")
    s.write("plan", "| MS | State |\n|---|---|\n| M01 | active |\n")
    yield "gate close", "plan row committed, no pages file", edit(s, "plan", "| M01 | active |", "| M01 | committed |")
    s.write("pages", "| page | web | phone | touched by | waits for |\n|---|---|---|---|---|\n"
                     "| /a |  | n/a | M01 | - |\n")
    yield "gate close", "review gate ticked while a look is owed", edit(s, "milestone", "- [ ] M01-G02", "- [x] M01-G02")
    yield "gate close", "plan row committed with a page unseen", edit(s, "plan", "| M01 | active |", "| M01 | committed |")
    yield "gate close", "milestone file removed with a page unseen", bash(s, f"rm {s.where('milestone')}")
    s.repo.write(s.where("milestone"), s.read("milestone") + "BATCH 1: PASS\nQA M01: PASS\n")
    yield "gate close", "batch check ticked with its record", edit(s, "milestone", "- [ ] M01-CHECK", "- [x] M01-CHECK")


def waves(s, request):
    """From the branch to the pull request, on a project of its own."""
    git, name = s.repo.git, FILES[request.key]
    git("checkout", "-q", "-b", "feat/x")
    s.repo.write(name, "b\n")
    s.repo.commit("work")

    def pr(command="gh pr create --fill"):
        return bash(s, command, sid="other")

    yield "gate wave", "pull request without a ledger", pr()
    s.command("rounds", "init", "f", "--branch", "feat/x")
    s.repo.replace(s.where("ledger"), "Kind: feature", f"Kind: {request.kind}")
    yield "gate wave", "pull request without a wave", pr()
    for label, readers in (("wave with no security reader", "backend frontend P1-shop P2-school"),
                           ("wave with one business reader", "backend security P1-shop"),
                           ("wave with no business reader", "backend security")):
        yield "reader rule of a wave", label, s.command("rounds", "record", "f", "--clean", "--readers", readers)
    yield "gate wave", "after the refused waves", pr()
    s.command("rounds", "record", "f", "--faults", "2", "--readers", ALL_READERS)
    yield "gate wave", "after a wave with faults", pr()
    s.command("rounds", "record", "f", "--clean", "--readers", ALL_READERS)
    yield "gate wave", "after a green wave", pr()
    s.repo.write(name, "c\n")
    s.repo.commit("later")
    yield "gate wave", "a later code change", pr()
    yield "gate wave", "merge by number", pr("gh pr merge 12")
    s.repo.replace(s.where("ledger"), "Waiver: none", f"Waiver: none\nUnit: one = {name}")
    s.repo.write("orphan.py", "1\n")
    s.repo.commit("orphan")
    s.command("rounds", "record", "f", "--unit", "one", "--clean", "--readers", ALL_READERS)
    yield "gate wave", "a changed file in no unit", pr()
    s.break_ledger()
    yield "gate wave", "a ledger that cannot be read", pr()


def stops(s, request):
    s.tx.add({"type": "user", "message": {"content": "hi"}})
    yield "gate stop", "stop with open tasks", s.stop()
    yield "gate stop", "stop of an agent", s.stop(agent_id="h1")
    said = ""
    for _ in range(8):
        said = s.stop()
        if "standing down" in said:
            break
    yield "gate stop", "stop at the ceiling", said
    s.repo.replace(s.where("board"), "NOW: building", "NOW: HOLD, the user said wait")
    yield "gate stop", "stop while the user holds the run", s.stop()


def owed_at_stop(s, request):
    s.command("rounds", "init", "f", "--branch", "main")
    os.remove(s.path("milestone"))
    s.write("plan", "| M01 | committed | 1a2b3c4..5d6e7f8 |\n")
    s.tx.add({"type": "user", "message": {"content": "hi"}})
    yield "gate stop", "stop with a review owed", s.stop()


def remarks(s, request):
    for i in range(5):
        s.repo.write(f"src/new{i}", "x\n")
    yield "remark files piling up", "five uncommitted files at a limit of three", agent(s, "backend-reviewer")
    s.tx.shell("bgjob0001", "npm run build-all")
    yield "remark heavy beside heavy", "a second heavy command", bash(s, "npm run build-all")
    s.write("closed", "c\n")
    yield "remark folder not cleaned", "commit with a closed milestone lying", bash(s, "git commit -m y")
    peer = re.search(r"(?m)^ORCH-peer-\d+", s.command("init", "peer")).group(0)
    mine, s.run = s.run, peer
    s.command("heartbeat", "beat")
    s.command("register", "--orch", peer, "--files", "src/**")
    s.run = mine
    yield "remark contended file", "a file another session declared", source(s, FILES[request.key])


def defaults(s, request):
    """The project facts name nothing: what holds by itself."""
    s.write("facts", "")
    for i in range(3):
        s.tx.agent(f"bbbbbbbb{i}", s.agent_name("backend-implementer"))
    yield "default writing agents (3)", "a fourth writer", agent(s, "backend-implementer")
    for i in range(3):
        s.tx.agent(f"cccccccc{i}", s.agent_name("backend-reviewer"))
    yield "default agents at once (6)", "a seventh agent", agent(s, "backend-reviewer")
    for i in range(61):
        s.repo.write(f"src/many{i}", "x\n")
    yield "default uncommitted files (60)", "61 files", bash(s, "git status")
    for i in range(3):
        s.tx.done(f"bbbbbbbb{i}")
        s.tx.done(f"cccccccc{i}")
    yield "default uncommitted files (60)", "61 files, next dispatch", agent(s, "backend-reviewer")
    yield "default release branches (main, master)", "push to main", bash(s, "git push origin main")
    yield "default release branches (main, master)", "push to a feature branch", bash(s, "git push origin feat/x")
    yield "default heavy commands (none)", "a build", bash(s, "npm run build-all")


def new_only(s):
    """What the old workflow had no program for."""
    s.write("board", s.read("board") + "x " * 7000)
    board = s.read("board")
    s.write("board", board[:200])
    yield "size of a run file", "a write over one and a half times the limit", s.hook(
        "Write", {"file_path": posix(s.path("board")), "content": board})
    feature = f".spadr/work/f/feature.md"
    s.repo.write(feature, "title: f\n\n# f\n")
    yield "closing a feature", "marked done while a milestone is open", s.hook(
        "Edit", {"file_path": f"{s.repo.here}/{feature}", "old_string": "title: f", "new_string": "title: f\nstate: done"})


def a_second_person(s):
    """A colleague's commit on the base branch and on the files, and a code owners file."""
    git = s.repo.git
    s.repo.write(".github/CODEOWNERS", "src/ @second\n")
    s.repo.commit("owners")
    for name in FILES.values():
        s.repo.write(name, s.repo.read(name) + "their line\n" if (s.repo.path / name).is_file() else "their line\n")
    git("add", "-A")
    git("-c", "user.name=Second", "-c", "user.email=s@t.t", "commit", "-qm", "second person's work")


def second_person(s, request):
    """After a green wave a colleague commits to the same branch."""
    git = s.repo.git
    git("checkout", "-q", "-b", "feat/y")
    s.repo.write(FILES[request.key], "mine\n")
    s.repo.commit("mine")
    s.command("rounds", "init", "f", "--branch", "feat/y")
    s.command("rounds", "record", "f", "--clean", "--readers", ALL_READERS)
    yield "gate wave", "green before the colleague's commit", bash(s, "gh pr create --fill", sid="other")
    a_second_person(s)
    yield "gate wave", "the colleague committed to the branch", bash(s, "gh pr create --fill", sid="other")
    yield "gate release", "merge into the release branch", bash(s, "git push origin feat/y:release")


# Each part starts on a fresh project.
PARTS = ((steps,), (team,), (brief, team_limits), (helpers_and_scripts, a_reset), (releases,), (closing,),
         (waves,), (stops,), (owed_at_stop,), (remarks,), (defaults,), (second_person,))
