"""Code reaches the base only through a green review wave with its readers, and only a run is held."""

import json
import os
import time
import unittest

from harness import FOLDER, Case, Repo, Transcript, posix

READ_ALL = "PARTS : orders: read\nNOT READ : none\nVERDICT : PASS"


class Landing(Case):
    def setup_run(self, name="lg", base="develop"):
        repo = Repo(self.base, name, {"app.py": "a\n", f"{FOLDER}/project.md": f"Base branch: {base}\n"
                                                                               "Release branches: main\n"})
        repo.git("checkout", "-q", "-b", base)
        remote = self.base / f"{name}.git"
        repo.git("init", "-q", "--bare", str(remote))
        repo.git("remote", "add", "origin", str(remote))
        repo.git("push", "-q", "origin", "main", base)
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("app.py", "b\n")
        repo.commit("work")
        repo.git("checkout", "-q", base)
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        return repo, run

    def run_it(self, repo, command, sid="s"):
        return repo.hook("Bash", sid, {"command": command})

    def test_merge_and_push_wait_for_the_wave(self):
        repo, run = self.setup_run()
        for command in ("git merge feat/x", "git merge --no-ff -m done feat/x", "git pull origin feat/x",
                        "git checkout develop && git merge feat/x", "git push origin feat/x:develop",
                        "python lane.py gh pr merge feat/x"):
            self.has(command, self.run_it(repo, command), '"deny"')
            self.ok(self.run_it(repo, command, sid="someone-else") == "", "not held outside the run", command)
        for command in ("git merge origin/main", "git merge --abort", "git push origin feat/x",
                        "git push origin develop", "echo gh pr merge feat/x"):
            self.hasnt(command, self.run_it(repo, command), '"deny"')
        repo.git("checkout", "-q", "feat/x")
        self.hasnt("the base into a feature", self.run_it(repo, "git merge develop"), '"deny"')
        repo.says("rounds", "init", "x", "--branch", "feat/x", me=run)
        code, out = repo.orch("rounds", "record", "x", "--clean", "--readers", "backend security P1 P2",
                              "--not-read", "the server")
        self.ok(code != 0, "something unread is not green", out)
        repo.orch("rounds", "record", "x", "--clean", "--readers", "backend security P1 P2", "--not-read", "none")
        repo.git("checkout", "-q", "develop")
        self.hasnt("reviewed, it merges", self.run_it(repo, "git merge feat/x"), '"deny"')
        repo.git("merge", "-q", "--no-ff", "-m", "m", "feat/x")
        self.hasnt("and pushes", self.run_it(repo, "git push origin develop"), '"deny"')
        repo.write("app.py", "direct\n")
        repo.commit("straight onto the base")
        self.has("unread code on the base is not pushed", self.run_it(repo, "git push origin develop"),
                 "no green review wave read")
        self.finish()

    def test_a_green_record_needs_complete_readers(self):
        repo, run = self.setup_run("rd")
        repo.says("rounds", "init", "x", "--branch", "feat/x", me=run)
        said = Transcript(self.base / "t.jsonl")

        def record(*extra):
            command = 'sh l rounds record x --clean --readers "backend security P1 P2" --not-read none'
            return repo.hook("Bash", "s", {"command": command + "".join(extra)},
                             transcript_path=posix(said.path))

        def reader(ident, kind, report=READ_ALL):
            said.agent(ident, f"marshal:{kind}")
            said.add({"type": "queue-operation", "operation": "enqueue", "content":
                      f"<task-notification><task-id>{ident}</task-id><result>{report}</result></task-notification>"})

        self.has("nobody was sent", record(), "no complete reading")
        reader("aaaaaaaa1", "backend-reviewer", "PARTS : x\nNOT READ : the server\nVERDICT : PASS")
        reader("aaaaaaaa2", "business-validator")
        reader("aaaaaaaa3", "business-validator")
        self.has("a partial code reading does not count", record(), "a code reader")
        reader("aaaaaaaa4", "backend-reviewer")
        self.hasnt("complete readers", record(), '"deny"')
        self.has("the crossing wants the ux reader", record(" --unit crossing"), "ux-reviewer")
        said.use("Bash", {"command": "orch rounds record x --faults 1"})
        self.has("after a fault the readers are fresh", record(), "no complete reading")
        self.finish()

    def test_a_wave_or_waiver_is_not_written_by_hand(self):
        repo, run = self.setup_run("wv")
        repo.says("rounds", "init", "x", "--branch", "feat/x", me=run)
        ledger = repo.path / FOLDER / "work" / "x" / "reviews" / "ledger.md"
        out = repo.hook("Edit", "s", {"file_path": posix(ledger), "old_string": "Waiver: none",
                                      "new_string": "Waiver: skip it, today"})
        self.has("waiver", out, "only the user waives")
        out = repo.hook("Write", "s", {"file_path": posix(ledger.parent / "2026-01-01-wave-001-feature.md"),
                                       "content": "kind: wave\n"})
        self.has("wave file", out, "never written by hand")
        self.finish()


class Held(Case):
    def test_a_run_between_merges_is_not_reaped(self):
        repo = Repo(self.base, "hd")
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "NOW: x\n")
        repo.says("register", "--branch", "main", me=run)
        repo.write(f".git/orchestration/heartbeat/{run}.json", json.dumps({"epoch": time.time() - 3600}))
        self.has("held", repo.says("reap", "main"), "HELD")
        repo.hook("Bash", "s", {"command": "echo"})
        repo.says("stopcheck", stdin=json.dumps({"session_id": "s", "transcript_path": ""}))
        repo.says("reap", "main", "--apply")
        self.ok((repo.coord / "sessions" / f"{run}.json").is_file(), "session kept")
        old = time.time() - 30 * 86400
        os.utime(repo.path / FOLDER / "private" / "runs" / run / "board.md", (old, old))
        repo.says("reap", "main", "--apply")
        self.ok(not (repo.coord / "sessions" / f"{run}.json").exists(), "a finished old run is reaped")
        self.finish()


if __name__ == "__main__":
    unittest.main()
