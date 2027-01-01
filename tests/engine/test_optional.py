"""The package works only inside a run: a session bound to an open run. Outside one, no hook says a word."""

import json
import os
import shutil
import subprocess
import unittest

from harness import FOLDER, ROOT, Case, Repo, Transcript, posix
from names import COMMAND

FACTS = "Base branch: main\nRelease commands: ship-it\n"
SH = shutil.which("sh")


class Optional(Case):
    def project(self):
        repo = Repo(self.base, f"p{len(list(self.base.iterdir()))}", {f"{FOLDER}/project.md": FACTS})
        repo.tx = Transcript(repo.path / ".git" / "t.jsonl")
        return repo

    def bind(self, repo, sid="sid"):
        run = repo.init("a")
        repo.says("bind", sid, run, me=run)
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "# BOARD\nNOW: building\n| f | active |\n")
        repo.write(f"{FOLDER}/work/f/milestones/f-M01.md", "- [ ] M01-T01 open work\n")
        return run

    def hooks(self, repo, sid):
        """Everything each hook says to a session that asks for the things a run refuses."""
        repo.git("checkout", "-q", "-B", "feat/x")
        repo.write("code.py", "x = 1\n")
        repo.commit("code")
        more = {"transcript_path": posix(repo.tx.path)}
        payload = json.dumps({"session_id": sid, **more})
        return [repo.hook("Bash", sid, {"command": "git push origin main"}, **more),
                repo.hook("Bash", sid, {"command": "gh pr create --fill"}, **more),
                repo.hook("Bash", sid, {"command": "gh pr merge feat/x"}, **more),
                repo.hook("Agent", sid, {"subagent_type": "backend-implementer", "prompt": "add a page"}, **more),
                repo.hook("Edit", sid, {"file_path": f"{repo.here}/code.py", "old_string": "1",
                                        "new_string": "2"}, **more),
                repo.says("stopcheck", stdin=payload),
                repo.says("session-start", stdin=payload),
                repo.says("after-reset", stdin=payload)]

    def test_a_committed_folder_alone_holds_nothing(self):
        repo = self.project()
        self.ok(self.hooks(repo, "plain") == [""] * 8, "silent", self.hooks(repo, "plain"))
        self.ok(not repo.coord.exists(), "and nothing is created", repo.coord)
        self.finish()

    def test_another_sessions_run_holds_only_its_own_session(self):
        repo = self.project()
        run = self.bind(repo)
        out = self.hooks(repo, "plain")
        self.ok(out == [""] * 8, "the other session hears nothing", out)
        held = {"command": f"rm -rf {FOLDER}/private/runs/{run}/pinned"}
        self.has("the run's session is held", repo.hook("Bash", "sid", held), "deny")
        repo.tx.add({"type": "user", "message": {"content": "hi"}})
        self.has("and its stop", repo.says("stopcheck", stdin=json.dumps(
            {"session_id": "sid", "transcript_path": posix(repo.tx.path)})), "block")
        self.finish()

    def test_a_closed_run_holds_nothing(self):
        repo = self.project()
        run = self.bind(repo)
        repo.says("sweep", run, "main", me=run)
        out = self.hooks(repo, "sid")
        self.ok(out == [""] * 8, "silent after the run is closed", out)
        self.finish()

    def test_leaving_on_the_users_word(self):
        repo = self.project()
        run = self.bind(repo)
        push = lambda: repo.hook("Bash", "sid", {"command": f"rm -rf {FOLDER}/private/runs/{run}/pinned"},
                                 transcript_path=posix(repo.tx.path))
        repo.says("allow", "leave", f"leave {COMMAND}", me=run)
        self.has("not on the lead's own word", push(), "deny")
        repo.tx.add({"type": "user", "message": {"content": f"leave {COMMAND} for now"}})
        out = push()
        self.ok(out == "", "on the user's word the session is out", out)
        board = f"{repo.here}/{FOLDER}/private/runs/{run}/board.md"
        repo.hook("Edit", "sid", {"file_path": board, "old_string": "a", "new_string": "b"})
        self.ok(push() == "", "writing the board does not take it back", push())
        repo.says("init", run)
        repo.hook("Edit", "sid", {"file_path": board, "old_string": "a", "new_string": "b"})
        self.has("taking the run up again does", push(), "deny")
        self.finish()

    def test_the_command_as_typed_is_the_users_word(self):
        repo = self.project()
        run = self.bind(repo)
        repo.tx.add({"type": "user", "message": {"content":
            f"<command-name>/{COMMAND}</command-name><command-args>leave</command-args>"}})
        repo.says("allow", "leave", "leave", me=run)
        out = repo.says("stopcheck", stdin=json.dumps({"session_id": "sid",
                                                       "transcript_path": posix(repo.tx.path)}))
        self.ok(out == "", "the stop is free", out)
        self.finish()

    @unittest.skipUnless(SH, "no sh")
    def test_the_launcher_leaves_before_python_without_a_run(self):
        repo = self.project()
        tools = self.base / "none"
        tools.mkdir()

        def launch(hook, cwd):
            return subprocess.run([SH, posix(ROOT / "src" / "engine" / "launch"), hook], cwd=cwd, input="{}",
                                  env=dict(os.environ, PATH=str(tools)), capture_output=True, text=True)

        for hook in ("guard", "stopcheck", "session-start", "after-reset"):
            done = launch(hook, repo.path)
            self.ok((done.returncode, done.stdout, done.stderr) == (0, "", ""), f"{hook} is silent", done)
        self.bind(repo)
        repo.git("worktree", "add", "-q", posix(self.base / "wt"), "-b", "feat/w")
        (self.base / "wt" / "sub").mkdir()
        for place in (repo.path, self.base / "wt" / "sub"):
            self.has(f"with a run open the engine is started from {place.name}",
                     launch("session-start", place).stdout, "Python")
        self.finish()


if __name__ == "__main__":
    unittest.main()
