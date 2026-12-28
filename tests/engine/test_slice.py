"""Regressions for what changed with the package: agent names, kept versions, reading limits, record files."""

import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from harness import CORE, FOLDER, ROOT, Case, Repo, Transcript, posix

import kinds
from agents import bare

sys.path.insert(0, str(ROOT / "tests" / "context"))
import large_run  # noqa: E402


def bound(case, name="p", files=None, slug="run"):
    """A repository with one run that the session "sid" runs."""
    repo = Repo(case.base, name, files)
    run = repo.init(slug)
    repo.says("bind", "sid", run, me=run)
    return repo, run


class Names(Case):
    def test_only_our_prefix_is_removed(self):
        for given, meant in (("explore", "explore"), ("spadr:Explore", "explore"),
                             ("spadr-backend-implementer", "backend-implementer"),
                             ("other:backend-implementer", "other:backend-implementer"),
                             ("spadrx-explore", "spadrx-explore")):
            self.ok(bare(given) == meant, f"{given} is {meant}", bare(given))
        repo, _ = bound(self)
        call = {"description": "d", "prompt": "add a page that exports"}
        for kind, refused in (("backend-implementer", True), ("spadr:backend-implementer", True),
                              ("spadr-frontend-builder", True), ("other:backend-implementer", False)):
            out = repo.hook("Agent", "sid", {**call, "subagent_type": kind})
            self.ok(('"deny"' in out) == refused, f"builder without a brief: {kind}", out)
        self.finish()


class Messages(Case):
    def test_lines_of_another_version_are_read_and_kept(self):
        repo = Repo(self.base, "p")
        A, B = repo.init("a"), repo.init("b")
        for one in (A, B):
            repo.says("heartbeat", "beat", me=one)
        newer = json.dumps({"id": "M1", "epoch": 9999999999, "iso": "x", "type": "ASK", "frm": A, "to": B,
                            "re": "newer", "body": "hello", "added_later": {"k": 1}})
        channel = repo.coord / "channel.jsonl"
        channel.write_text(newer + "\n", encoding="utf-8")
        self.has("an unknown field does not stop a reader", repo.says("drain", me=B), "hello")
        repo.says("gc", "main", me=B)
        self.has("and the line is kept as it was written", channel.read_text(encoding="utf-8"), newer)
        self.finish()


class Limits(Case):
    def test_over_is_said_and_far_over_is_refused(self):
        repo, run = bound(self)
        plan = f"{repo.here}/{FOLDER}/work/f/plan.md"
        limit = json.loads((CORE / "limits.json").read_text(encoding="utf-8"))["files"]["plan"]

        def write(size):
            return repo.hook("Write", "sid", {"file_path": plan, "content": "a" * size})

        self.hasnt("at the limit nothing is said", write(limit), "limit")
        self.has("one byte over is said", write(limit + 1), "over its limit")
        out = write(limit * 3 // 2)
        self.hasnt("one and a half times is not refused", out, '"deny"')
        self.has("one byte more is", write(limit * 3 // 2 + 1), '"deny"')
        repo.write(f"{FOLDER}/work/f/plan.md", "a" * limit * 2)
        self.hasnt("a file made smaller is written", write(limit * 2 - 10), '"deny"')
        out = repo.hook("Write", "sid", {"file_path": f"{repo.here}/{FOLDER}/work/f/business.md",
                                         "content": "a" * 100000})
        self.hasnt("the full requirements have no limit", out, "limit")
        self.finish()


class Pages(Case):
    PLAN = "| MS | State |\n|---|---|\n| M01 | active |\n"

    def project(self, facts, pages):
        repo, run = bound(self, files={f"{FOLDER}/project.md": facts})
        repo.write(f"{FOLDER}/work/f/plan.md", self.PLAN)
        repo.write(f"{FOLDER}/work/f/pages.md", pages)
        repo.write(f"{FOLDER}/work/f/milestones/f-M01.md", "# M01\n- [ ] M01-T01 a\n")
        return repo

    def done(self, repo):
        return repo.hook("Edit", "sid", {"file_path": f"{repo.here}/{FOLDER}/work/f/milestones/f-M01.md",
                                         "old_string": "# M01", "new_string": "state: done\n\n# M01"})

    def test_every_surface_of_the_kinds_is_looked_at(self):
        repo = self.project("kinds: web-app, mobile-app\n",
                            "| page | web | touched by | waits for |\n|---|---|---|---|\n| /a | batch 1 | M01 | - |\n")
        self.has("a surface with no column is owed", self.done(repo), "/a")
        repo.write(f"{FOLDER}/work/f/pages.md", "| page | web | phone | touched by | waits for |\n"
                                                "|---|---|---|---|---|\n| /a | batch 1 |  | M01 | - |\n")
        self.has("so is an empty cell, when state: done closes it", self.done(repo), '"deny"')
        out = repo.hook("Bash", "sid", {"command": f"rm {FOLDER}/work/f/milestones/f-M01.md"})
        self.has("and when the file is removed", out, '"deny"')
        repo.replace(f"{FOLDER}/work/f/pages.md", "| batch 1 |  |", "| batch 1 | batch 1 |")
        self.hasnt("looked at everywhere, it closes", self.done(repo), '"deny"')
        self.finish()

    def test_only_the_surfaces_the_project_has(self):
        repo = self.project("kinds:\n  - web-app\n",
                            "| page | web | touched by | waits for |\n|---|---|---|---|\n| /a | batch 1 | M01 | - |\n")
        self.hasnt("a web project owes no phone look", self.done(repo), '"deny"')
        self.finish()

    def test_a_kind_without_a_screen_owes_none(self):
        package = self.base / "package" / "kinds" / "service"
        package.mkdir(parents=True)
        (package / "kind.json").write_text('{"surfaces": []}', encoding="utf-8")
        with mock.patch.object(kinds, "root", lambda: self.base / "package"):
            repo = self.project("kinds: service\n",
                                "| page | touched by | waits for |\n|---|---|---|\n| /a | M01 | - |\n")
            self.hasnt("nothing is owed", self.done(repo), '"deny"')
        self.finish()


class Records(Case):
    def test_closed_and_claimed_features(self):
        repo, run = bound(self)
        feature = f"{FOLDER}/work/f"
        repo.write(f"{feature}/milestones/f-M01.md", "# M01\n- [ ] M01-T01 open work\n")
        repo.write(f"{feature}/feature.md", f"state: open\nrun: {run}\n\n# f\n")
        tx = Transcript(self.base / "t.jsonl")
        tx.add({"type": "user", "message": {"content": "hi"}})
        payload = json.dumps({"session_id": "sid", "transcript_path": posix(tx.path)})

        def stop():
            return repo.says("stopcheck", stdin=payload)

        self.has("a feature of this run holds it", stop(), "M01-T01")
        repo.replace(f"{feature}/feature.md", f"run: {run}", "run: ORCH-other-0000")
        self.hasnt("a feature of another run does not", stop(), "M01-T01")
        repo.replace(f"{feature}/feature.md", "run: ORCH-other-0000", f"run: {run}")
        repo.replace(f"{feature}/feature.md", "state: open", "state: done")
        self.hasnt("a closed feature holds nothing", stop(), "M01-T01")
        self.finish()

    def test_a_project_without_the_folder_is_left_alone(self):
        repo = Repo(self.base, "p")
        out = repo.hook("Bash", "sid", {"command": "git push origin main"})
        self.ok(out == "", "nothing is refused there", out)
        self.ok(not repo.coord.exists() and not (repo.path / FOLDER).exists(), "and nothing is created")
        for hook in ("session-start", "after-reset", "stopcheck"):
            out = repo.says(hook, stdin=json.dumps({"session_id": "sid"}))
            self.ok(out == "", f"{hook} says nothing", out)
        self.finish()

    def test_the_old_copy_holds_what_is_not_a_run_of_the_package(self):
        old = {".claude/orchestration/orch.py": "", ".claude/settings.json": '{"x": "orchestration/orch.py guard"}',
               f"{FOLDER}/project.md": "Release branches: main\n"}
        repo = Repo(self.base, "p", old)
        push = {"command": "git push origin main"}
        self.ok(repo.hook("Bash", "old-sid", push) == "", "a session of the old copy is its hooks' business")
        out = repo.says("session-start", stdin=json.dumps({"session_id": "old-sid"}))
        self.has("and the package says so", out, "hand-copied workflow")
        run = repo.init("new")
        repo.says("bind", "sid", run, me=run)
        self.has("a run of the package is held by it", repo.hook("Bash", "sid", push), '"deny"')
        self.finish()


class Starting(Case):
    def test_what_is_kept_out_of_commits(self):
        repo = Repo(self.base, "p")
        repo.init("a")
        lines = repo.read(f"{FOLDER}/.gitignore").split()
        self.ok(lines == ["private/", "drafts/", "proposals/", "backup/", "work/"], "not shared: work too", lines)
        repo.write(f"{FOLDER}/project.md", "Plan shared: yes\n")
        repo.init("b")
        lines = repo.read(f"{FOLDER}/.gitignore").split()
        self.ok(lines == ["private/", "drafts/", "proposals/", "backup/"], "shared: work is committed", lines)
        self.finish()

    def test_a_run_does_not_start_on_what_the_package_lacks(self):
        for name, facts, says in (("k", "kinds: web-app, desktop-app\n", "desktop-app"),
                                  ("f", "format: 2\n", "update the package")):
            repo = Repo(self.base, name, {f"{FOLDER}/project.md": facts})
            code, out = repo.orch("init", "a")
            self.ok(code != 0, f"{facts!r}: no run", out)
            self.has("and why", out, says)
            self.ok(not (repo.path / FOLDER / "private" / "runs").exists(), "no run folder")
        self.finish()

    def test_hooks_say_what_to_read(self):
        repo, run = bound(self)
        out = repo.says("session-start", stdin=json.dumps({"session_id": "sid"}))
        context = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        self.has("the launcher is named", context, "orchestration/launch")
        self.ok((repo.coord / "launch").is_file(), "and written")
        out = repo.says("after-reset", stdin=json.dumps({"session_id": "sid"}))
        context = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        for part in ("context was just compacted", "core/RESUME.md", "router.md", "total (limit"):
            self.has("after a reset", context, part)
        self.finish()


class Reading(Case):
    def test_context_fails_over_a_limit(self):
        repo, run = bound(self)
        self.ok(repo.orch("context", run)[0] == 0, "a small run is within its limits")
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "a" * 9000)
        code, out = repo.orch("context", run)
        self.ok(code != 0, "a file over its limit fails", out)
        self.has("and is named", out, "board.md  OVER")
        self.finish()

    def test_a_large_run_stays_within_the_limit_after_a_reset(self):
        project = Repo(self.base, "large")
        large_run.build(project.path)
        code, out = project.orch("context", large_run.RUN)
        self.ok(code == 0, "within every limit", out)
        total = int(out.strip().splitlines()[-1].split()[0])
        self.ok(total <= 80000, "at most 80 KB", total)
        self.has("the index of briefs counts what does not fit",
                 project.read(f"{FOLDER}/private/index/briefs.md"), "more open in work/briefs/")
        self.hasnt("no full requirement document", out, "requirements.md")
        print(f"\nlarge run after a reset: {total} bytes")
        print(out)
        self.finish()


def package(at: Path, version: str) -> Path:
    """A copy of the package, laid out as an installed one."""
    for part in ("core", "kinds", "engine"):
        shutil.copytree(ROOT / "src" / part, at / part, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "name.json", at / "name.json")
    (at / ".claude-plugin").mkdir()
    (at / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}), encoding="utf-8")
    return at


class Versions(Case):
    def test_a_run_survives_an_update(self):
        repo, installed = Repo(self.base, "p"), package(self.base / "pkg", "1.0.0")

        def boot(*args, sid="", stdin="", command="git push origin main"):
            payload = stdin or (json.dumps({"session_id": sid, "cwd": repo.here, "tool_name": "Bash",
                                            "tool_input": {"command": command}}) if sid else "")
            done = subprocess.run([sys.executable, "-B", str(installed / "engine" / "boot.py"), *args],
                                  cwd=repo.path, input=payload, capture_output=True, text=True, encoding="utf-8")
            return done.stdout + done.stderr

        run = boot("init", "a").strip().splitlines()[-1]
        boot("bind", "sid", run)
        kept = json.loads(repo.read(f"{FOLDER}/private/runs/{run}/run.json"))
        self.ok(kept == {"version": "1.0.0", "tool": "claude-code"}, "the run records its version", kept)

        for name, said, instead in (("guard.py", 'f"{COMMAND.upper()}: "', '"UPDATED: "'),
                                    ("rounds.py", "has no review ledger", "UPDATED")):
            module = installed / "engine" / name
            module.write_text(module.read_text(encoding="utf-8").replace(said, instead), encoding="utf-8")
        (installed / ".claude-plugin" / "plugin.json").write_text('{"version": "1.1.0"}', encoding="utf-8")

        out = boot("guard", sid="sid")
        self.has("the run is still held", out, '"deny"')
        self.hasnt("by the engine it started with", out, "UPDATED")
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("app.py", "x\n")
        repo.git("add", "app.py")
        repo.git("commit", "-qm", "work")
        self.has("another session gets the installed engine", boot("guard", sid="nobody", command="gh pr create"), "UPDATED")
        out = boot("session-start", stdin=json.dumps({"session_id": "sid"}))
        self.has("the difference is said", out, "keeps version 1.0.0")
        out = boot("after-reset", sid="sid")
        self.has("a reset reads the kept steps", out, "pinned/core/RESUME.md")
        out = boot("init", "b")
        self.has("the first run on a new version says it", out, "first run on version 1.1.0")
        self.has("and whether programs changed", out, "changed: yes")
        boot("sweep", run)
        self.ok(not (repo.path / FOLDER / "private" / "runs" / run / "pinned").exists(),
                "closing the run removes its copy")
        self.finish()


SH = shutil.which("sh")


@unittest.skipUnless(SH, "no POSIX sh on the PATH (on Windows: Git Bash)")
class Launcher(Case):
    def launch(self, found: dict, *args):
        tools = self.base / "-".join(["path", *found])
        tools.mkdir(exist_ok=True)
        for name, body in found.items():
            script = tools / name
            script.write_text("#!/bin/sh\n" + body, encoding="utf-8", newline="\n")
            script.chmod(0o755)
        env = {"PATH": str(tools), "SYSTEMROOT": __import__("os").environ.get("SYSTEMROOT", "")}
        return subprocess.run([SH, posix(ROOT / "src" / "engine" / "launch"), *args], env=env, cwd=self.base,
                              capture_output=True, text=True, encoding="utf-8")

    def test_python_under_each_name_and_missing(self):
        real = f'"{posix(sys.executable)}"'
        works = f'exec {real} "$@"\n'
        for name, body in (("python3", works), ("python", works), ("py", f'shift\nexec {real} "$@"\n')):
            done = self.launch({name: body}, "--help")
            self.ok(done.returncode == 0 and "usage: orch" in done.stdout, f"runs with {name}",
                    done.stdout + done.stderr)
        done = self.launch({"python3": "exit 1\n", "python": works}, "--help")
        self.ok(done.returncode == 0, "one too old or broken is passed over", done.stderr)
        none = {"python3": "exit 1\n"}
        done = self.launch(none, "init", "a")
        self.ok(done.returncode != 0, "a run does not start without Python", done.stdout)
        self.has("and says why", done.stderr, "Python 3.9 or newer was not found")
        for hook in ("session-start", "after-reset"):
            done = self.launch(none, hook)
            self.has(f"{hook} says it loudly", json.loads(done.stdout)["systemMessage"],
                     "so no step is being enforced")
        for hook in ("guard", "stopcheck"):
            done = self.launch(none, hook)
            self.ok(done.returncode == 0 and not done.stdout, f"{hook} stops no work", done.stdout)
        self.finish()


if __name__ == "__main__":
    unittest.main()
