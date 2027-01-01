"""Regressions for what changed with the package: agent names, kept versions, reading limits, record files."""

import json
import unittest
from pathlib import Path
from unittest import mock

from harness import CORE, FOLDER, Case, Repo, Transcript, posix

import kinds
from agents import bare


def bound(case, name="p", files=None, slug="run"):
    """A repository with one run that the session "sid" runs."""
    repo = Repo(case.base, name, files)
    run = repo.init(slug)
    repo.says("bind", "sid", run, me=run)
    return repo, run


class Names(Case):
    def test_only_our_prefix_is_removed(self):
        for given, meant in (("explore", "explore"), ("marshal:Explore", "explore"),
                             ("marshal-backend-implementer", "backend-implementer"),
                             ("other:backend-implementer", "other:backend-implementer"),
                             ("marshalx-explore", "marshalx-explore")):
            self.ok(bare(given) == meant, f"{given} is {meant}", bare(given))
        repo, _ = bound(self)
        call = {"description": "d", "prompt": "add a page that exports"}
        for kind, refused in (("backend-implementer", True), ("marshal:backend-implementer", True),
                              ("marshal-frontend-builder", True), ("other:backend-implementer", False)):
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
        repo.write(f"{FOLDER}/work/f/milestones/f-M01.md", "# M01\n- [x] M01-T01 a\n")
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

    def test_a_project_without_a_screen_is_looked_at_as_it_is_used(self):
        package = self.base / "package" / "domains" / "service"
        package.mkdir(parents=True)
        (package / "domain.json").write_text('{"surfaces": []}', encoding="utf-8")
        head = "| page | use | touched by | waits for |\n|---|---|---|---|\n"
        with mock.patch.object(kinds, "root", lambda: self.base / "package"):
            for number, facts in enumerate(("kinds: service\n", "kinds: []\n")):
                repo, _ = bound(self, f"n{number}", {f"{FOLDER}/project.md": facts}, f"r{number}")
                repo.write(f"{FOLDER}/work/f/pages.md", head + "| sum |  | M01 | - |\n")
                repo.write(f"{FOLDER}/work/f/milestones/f-M01.md", "# M01\n- [x] M01-T01 a\n")
                self.has("a use not looked at holds the milestone", self.done(repo), "sum")
                repo.replace(f"{FOLDER}/work/f/pages.md", "| sum |  |", "| sum | batch 1 |")
                self.hasnt("looked at, it closes, and no web or phone look is owed", self.done(repo), '"deny"')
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
        self.ok(out == "", "and the package is silent there", out)
        run = repo.init("new")
        repo.says("bind", "sid", run, me=run)
        out = repo.says("session-start", stdin=json.dumps({"session_id": "sid"}))
        self.has("a run of the package says the old copy is there", out, "hand-copied workflow")
        own = {"command": f"rm -rf {FOLDER}/private/runs/{run}/pinned"}
        self.has("a run of the package is held by it", repo.hook("Bash", "sid", own), '"deny"')
        self.finish()


class Starting(Case):
    def test_what_is_kept_out_of_commits(self):
        repo = Repo(self.base, "p")
        repo.init("a")
        lines = repo.read(f"{FOLDER}/.gitignore").split()
        self.ok(lines == ["private/", "drafts/", "proposals/", "backup/", "work/", "skills/"],
                "not shared: work and skills too", lines)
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

    def test_after_a_reset_every_features_open_milestones_are_named(self):
        repo, run = bound(self)
        for feature, name, text in (("g", "g-M01", "# M01\n- [ ] M01-T01 a\n"),
                                    ("g", "g-M02", "state: done\n\n# M02\n"),
                                    ("h", "h-M01", "# M01\n")):
            repo.write(f"{FOLDER}/work/{feature}/milestones/{name}.md", text)
            repo.write(f"{FOLDER}/work/{feature}/feature.md", f"run: {run}\n")
        board = f"{FOLDER}/private/runs/{run}/board.md"
        repo.write(board, "NOW: building\nFEATURE: h\n## Portfolio\n| h | active |\n| g | queued |\n")
        out = repo.says("after-reset", stdin=json.dumps({"session_id": "sid"}))
        context = json.loads(out)["hookSpecificOutput"]["additionalContext"]
        self.has("the list is among what is read", context, "private/index/milestones.md")
        listed = repo.read(f"{FOLDER}/private/index/milestones.md")
        self.has("a queued feature's open milestone", listed, "work/g/milestones/g-M01.md")
        self.has("the current feature's", listed, "work/h/milestones/h-M01.md")
        self.hasnt("not a closed one", listed, "g-M02")
        self.finish()


if __name__ == "__main__":
    unittest.main()
