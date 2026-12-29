"""A recorded permission lasts a short time, frees the one step it was asked for, and does not pile up."""

import json
import time
import unittest
from unittest import mock

from harness import FOLDER, Case, Repo, Transcript, posix

import judge

WORDS = "yes, release it now"


class Allowances(Case):
    def project(self):
        repo = Repo(self.base, f"p{len(list(self.base.iterdir()))}",
                    {f"{FOLDER}/project.md": "Base branch: main\nRelease branches: stable\n"
                                             "Release commands: ship-it\n"})
        repo.run = repo.init("a")
        repo.says("bind", "sid", repo.run, me=repo.run)
        repo.tx = Transcript(repo.path / ".git" / "t.jsonl")
        repo.tx.add({"type": "user", "message": {"content": WORDS}})
        return repo

    def sh(self, repo, command):
        return repo.hook("Bash", "sid", {"command": command}, transcript_path=posix(repo.tx.path))

    def allow(self, repo, kind="release"):
        return repo.says("allow", kind, "user: " + WORDS, me=repo.run)

    def state(self, repo):
        return repo.says("state", me=repo.run)

    def test_it_lasts_a_short_time(self):
        repo = self.project()
        now = time.time()
        with mock.patch.object(time, "time", return_value=now - 601):
            self.allow(repo)
        self.has("an old one frees nothing", self.sh(repo, "git push origin main"), "deny")
        with mock.patch.object(time, "time", return_value=now - 500):
            self.allow(repo)
        self.hasnt("a recent one does", self.sh(repo, "git push origin main"), "deny")
        self.finish()

    def test_a_new_one_replaces_the_old_and_state_shows_it(self):
        repo = self.project()
        self.hasnt("nothing open, nothing shown", self.state(repo), "allowed")
        for _ in range(3):
            self.allow(repo)
        rows = (repo.coord / "allow.jsonl").read_text(encoding="utf-8").splitlines()
        self.ok(len(rows) == 1, "one row", rows)
        self.has("state shows it", self.state(repo), "allowed   release")
        self.sh(repo, "git push origin main")
        self.hasnt("spent, it is gone", self.state(repo), "allowed")
        self.has("and frees no second step", self.sh(repo, "git push origin main"), "deny")
        self.finish()

    def test_it_frees_only_the_branch_and_repository_the_refused_command_named(self):
        repo = self.project()
        other = Repo(self.base, "other")
        for refused, different in (
                ("git push origin main", "git push origin stable"),
                ("git push origin main", "git push elsewhere main"),
                ("git push origin main", f"cd {other.here} && git push origin main"),
                ("git push origin main", "git push origin main && git push origin stable"),
                ("git push origin main", "git push origin main && npm publish"),
                ("gh pr merge topic --repo o/r", "gh pr merge topic --repo o/other"),
                ("gh pr merge topic", "gh pr merge other"),
                ("git push origin main", "npm publish")):
            self.sh(repo, refused)
            out = self.allow(repo)
            self.has(f"{refused}: the allowance says what it frees", out, "only")
            self.has(f"{different} is not freed by it", self.sh(repo, different), "deny")
            self.hasnt(f"{refused} is still freed", self.sh(repo, refused), "deny")
        self.finish()

    def test_a_step_refused_for_another_reason_drops_it(self):
        repo = self.project()
        self.allow(repo)
        with mock.patch.object(judge, "touched", return_value="not yours"):
            self.has("refused", self.sh(repo, "git push origin main"), "not yours")
        self.hasnt("and gone", self.state(repo), "allowed")
        self.allow(repo)
        with mock.patch.object(judge, "touched", return_value="not yours"):
            self.sh(repo, "echo hi")
        self.has("another step's refusal leaves it", self.state(repo), "allowed   release")
        self.finish()

    def test_a_step_that_could_not_be_checked_drops_it(self):
        for command in ("git push origin main", "DATABASE_URL=x://u:p@db.example.com/x npm run migrate"):
            repo = self.project()
            self.allow(repo)
            with mock.patch.object(judge, "lesson_rule", side_effect=RuntimeError("boom")):
                with mock.patch.object(judge, "release_act", return_value=""):
                    self.sh(repo, command)
            self.hasnt(f"{command}: gone", self.state(repo), "allowed")
        repo = self.project()
        self.allow(repo)
        with mock.patch.object(judge, "scan", side_effect=SystemExit(1)):
            self.sh(repo, "git push origin main")
        self.hasnt("a check that ended early drops it too", self.state(repo), "allowed")
        self.finish()

    def test_a_row_without_a_time_is_not_open(self):
        repo = self.project()
        repo.coord.mkdir(exist_ok=True)
        row = {"kind": "release", "reason": WORDS, "by": repo.run, "used": False}
        (repo.coord / "allow.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        self.has("refused", self.sh(repo, "git push origin main"), "deny")
        self.finish()


if __name__ == "__main__":
    unittest.main()
