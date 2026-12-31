"""A command that ships is refused when it could not be checked; every other step goes through."""

import json
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from unittest import mock

from harness import ENGINE, FOLDER, Case, Repo

import judge
import merging
import prcheck

# Every other program hangs, git too: nothing that asks one can finish.
STUCK = ("import subprocess, sys, time; sys.path.insert(0, sys.argv[1]); "
         "subprocess.run = lambda *a, **k: time.sleep(60); import hooklimit, main; "
         "hooklimit.SECONDS = 0.5; sys.argv = ['main.py', 'guard']; main.main()")

SHIPS = ("npm publish", "cd . && vercel --prod", "gh release create v1", "git push origin main",
         "git push", "git push -u origin HEAD", "git push origin v1.2.0", "git push origin stable",
         "gh pr merge topic --squash", "gh api -X PUT repos/o/r/pulls/4/merge", "./ship-it now")
ORDINARY = ("echo hi", "git push origin topic", "npm publish --dry-run", "git commit -m 'npm publish'",
            "gh pr view 4")


class Unchecked(Case):
    def repo(self, name: str, bound: bool = True) -> Repo:
        repo = Repo(self.base, name, {f"{FOLDER}/project.md":
                                      "Base branch: main\nRelease branches: stable\nRelease commands: ship-it\n"})
        run = repo.init(name)
        if bound:
            repo.says("bind", "sid", run, me=run)
        return repo

    def stuck(self, repo: Repo, command: str, sid: str = "sid") -> str:
        payload = {"tool_name": "Bash", "session_id": sid, "cwd": repo.here, "tool_input": {"command": command}}
        done = subprocess.run([sys.executable, "-B", "-c", STUCK, str(ENGINE)], cwd=repo.path, text=True,
                              input=json.dumps(payload), capture_output=True, timeout=30, check=False)
        return done.stdout

    def each(self, repo: Repo, commands):
        """Side by side: each waits out its time limit."""
        with ThreadPoolExecutor(8) as pool:
            return zip(commands, list(pool.map(lambda command: self.stuck(repo, command), commands)))

    def test_what_ships_is_refused_when_the_check_does_not_finish(self):
        repo = self.repo("sh")
        for command, out in self.each(repo, SHIPS):
            said = json.loads(out).get("hookSpecificOutput", {})
            self.ok(said.get("permissionDecision") == "deny", f"{command} is refused", out)
            why = said.get("permissionDecisionReason", "")
            self.has(f"{command} says why", why, "could not be checked")
            self.has(f"{command} says where the way on stands", why, "enforcement.md")
        self.finish()

    def test_a_check_out_of_time_says_so_and_keeps_the_allowance(self):
        repo = self.repo("kt")
        oid = next(repo.coord.glob("sessions/*.json")).stem
        row = {"kind": "release", "reason": "yes, release it now", "by": oid, "at": int(time.time()), "for": ""}
        (repo.coord / "allow.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        out = self.stuck(repo, "npm publish")
        self.has("the real reason", out, "not done in 0.5 seconds")
        self.has("the allowance stays", (repo.coord / "allow.jsonl").read_text(encoding="utf-8"), "release it")
        self.finish()

    def test_an_ordinary_step_goes_through(self):
        repo = self.repo("or")
        repo.git("switch", "-qc", "topic")
        for command, out in self.each(repo, ORDINARY + ("git push",)):
            self.has(f"{command} is said to be unchecked", out, "not checked")
            self.hasnt(f"{command} is not refused", out, "deny")
        self.finish()

    def test_a_worktree_is_read_by_its_own_branch(self):
        repo = self.repo("wt")
        repo.git("worktree", "add", "-q", "-b", "topic", str(self.base / "tree"))
        out = self.stuck(repo, f"cd '{(self.base / 'tree').as_posix()}' && git push")
        self.hasnt("a push of the worktree's topic branch", out, "deny")
        self.finish()

    def test_nothing_is_refused_outside_a_run(self):
        repo = self.repo("no", bound=False)
        self.hasnt("an unbound session", self.stuck(repo, "npm publish"), "deny")
        self.finish()

    def test_what_ships_is_refused_when_the_check_breaks(self):
        repo = self.repo("br")
        with mock.patch.object(judge, "touched", side_effect=RuntimeError("boom")):
            self.has("a publish", repo.hook("Bash", "sid", {"command": "npm publish"}), "deny")
        approved = {"reviewDecision": "APPROVED",
                    "latestReviews": [{"state": "APPROVED", "author": {"login": "p"}}]}
        with mock.patch.object(merging, "view", return_value=approved):
            with mock.patch.object(prcheck, "rounds_verdict", side_effect=RuntimeError("boom")):
                self.has("an approved merge whose review wave cannot be read",
                         repo.hook("Bash", "sid", {"command": "gh pr merge topic"}), "could not be checked")
                self.hasnt("opening one is no merge",
                           repo.hook("Bash", "sid", {"command": "gh pr create"}), "deny")
        self.finish()

    def test_a_git_too_slow_to_name_the_branch_holds_the_push(self):
        repo = self.repo("to")
        real = subprocess.run

        def slow(args, **kw):
            if kw.get("timeout") == 0.5:
                raise subprocess.TimeoutExpired(args, 0.5)
            return real(args, **kw)

        with mock.patch.object(subprocess, "run", slow):
            out = repo.hook("Bash", "sid", {"command": "git push"})
        self.has("the push of main", out, "a push to the release branch main")
        self.finish()

    def test_a_renewal_that_could_not_be_checked_is_refused(self):
        repo = self.repo("rn")
        command = "script -c 'git marshal-renew' log"
        said = json.loads(self.stuck(repo, command)).get("hookSpecificOutput", {})
        self.ok(said.get("permissionDecision") == "deny", "a check out of time", said)
        with mock.patch("guard.bound_run", side_effect=RuntimeError("boom")):
            self.has("a check that breaks", repo.hook("Bash", "sid", {"command": command}), '"deny"')
        self.finish()

    def test_a_refused_step_keeps_the_word_when_the_gates_broke(self):
        repo = self.repo("kw")
        repo.git("switch", "-qc", "topic")
        repo.write("app.py", "b\n")
        repo.commit("work")
        oid = next(repo.coord.glob("sessions/*.json")).stem
        row = {"kind": "release", "reason": "yes, release it now", "by": oid, "at": int(time.time()), "for": ""}
        (repo.coord / "allow.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
        with mock.patch.object(judge, "touched", side_effect=RuntimeError("boom")):
            self.has("refused for its review", repo.hook("Bash", "sid", {"command": "gh pr create"}), '"deny"')
        self.has("the word stays", (repo.coord / "allow.jsonl").read_text(encoding="utf-8"), "release it")
        self.finish()


if __name__ == "__main__":
    unittest.main()
