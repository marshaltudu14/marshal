"""A merge or push into the base waits for the wave, only in a run, and an open run is not reaped."""

import json
import os
import time
import unittest

from harness import FOLDER, Case, Repo


class Landing(Case):
    def setup_run(self, name):
        repo = Repo(self.base, name, {"app.py": "a\n", f"{FOLDER}/project.md": "Base branch: develop\n"
                                                                               "Release branches: main\n"})
        repo.git("checkout", "-q", "-b", "develop")
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("app.py", "b\n")
        repo.commit("work")
        repo.git("checkout", "-q", "develop")
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        return repo, run

    def run_it(self, repo, command, sid="s"):
        return repo.hook("Bash", sid, {"command": command})

    def test_merge_and_push_wait_for_the_wave(self):
        repo, run = self.setup_run("lg")
        for command in ("git merge feat/x", "git merge --no-ff -m done feat/x", "git push origin feat/x:develop",
                        "git checkout develop && git merge feat/x"):
            self.has(command, self.run_it(repo, command), '"deny"')
            self.ok(self.run_it(repo, command, sid="someone-else") == "", "not held outside the run", command)
        for command in ("git merge origin/main", "git merge --abort", "git push origin feat/x",
                        "git push origin develop"):
            self.hasnt(command, self.run_it(repo, command), '"deny"')
        for command in ("git push origin feat/x:refs/heads/develop", "git checkout feat/x && git push origin HEAD:heads/develop",
                        "git push origin feat/x:heads/develop", "git merge refs/heads/feat/x"):
            self.has(command, self.run_it(repo, command), '"deny"')
        for command in ("git checkout -b feat/y develop && git merge feat/x",
                        "git switch -c feat/z main && git merge feat/x"):
            self.hasnt("a new branch off the base", self.run_it(repo, command), '"deny"')
        repo.says("rounds", "init", "x", "--branch", "feat/x", me=run)
        repo.says("rounds", "record", "x", "--clean", "--readers", "security P1-shop P2-school", me=run)
        self.hasnt("reviewed, it merges", self.run_it(repo, "git merge feat/x"), '"deny"')
        repo.git("update-ref", "refs/remotes/origin/feat/x", "feat/x")
        repo.git("checkout", "-q", "feat/x")
        repo.write("app.py", "c\n")
        repo.commit("unread")
        repo.git("update-ref", "refs/remotes/origin/feat/x", "HEAD")
        repo.git("reset", "-q", "--hard", "HEAD~1")
        repo.git("checkout", "-q", "develop")
        for command in ("git merge origin/feat/x", "git push origin origin/feat/x:develop"):
            self.has("the remote ref is what is read", self.run_it(repo, command), '"deny"')
        self.finish()

    def test_a_push_of_the_base_holds_work_done_on_it(self):
        repo, run = self.setup_run("bp")
        pushes = ("git push", "git push origin", "git push origin develop", "git push origin HEAD")
        repo.git("update-ref", "refs/remotes/origin/develop", "develop")
        repo.write("notes.md", "n\n")
        repo.commit("notes")
        self.hasnt("documents only", self.run_it(repo, "git push"), '"deny"')
        repo.write("app.py", "direct\n")
        repo.commit("on the base")
        for command in pushes:
            self.has(command, self.run_it(repo, command), '"deny"')
        repo.git("reset", "-q", "--hard", "origin/develop")
        repo.git("merge", "-q", "--ff-only", "feat/x")
        self.has("a branch carried over unread", self.run_it(repo, "git push"), '"deny"')
        repo.says("rounds", "init", "x", "--branch", "feat/x", me=run)
        repo.says("rounds", "record", "x", "--clean", "--readers", "security P1-shop P2-school", me=run)
        self.hasnt("a reviewed one", self.run_it(repo, "git push"), '"deny"')
        self.finish()

    def test_a_run_between_merges_is_not_reaped(self):
        repo = Repo(self.base, "hd")
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "NOW: x\n")
        repo.says("register", "--branch", "main", me=run)
        repo.write(f".git/orchestration/heartbeat/{run}.json", json.dumps({"epoch": time.time() - 3600}))
        self.has("held", repo.says("reap", "main"), "HELD")
        repo.says("reap", "main", "--apply")
        self.ok((repo.coord / "sessions" / f"{run}.json").is_file(), "session kept")
        repo.write(f"{FOLDER}/work/2026-01-01-nobody/feature.md", "# nobody's\n")
        old = time.time() - 30 * 86400
        os.utime(repo.path / FOLDER / "private" / "runs" / run / "board.md", (old, old))
        repo.says("reap", "main", "--apply")
        self.ok(not (repo.coord / "sessions" / f"{run}.json").exists(), "a finished old run is reaped")
        self.finish()


if __name__ == "__main__":
    unittest.main()
