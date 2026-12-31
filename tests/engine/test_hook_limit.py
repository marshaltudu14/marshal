"""A hook that cannot finish lets the step through and says it was not checked."""

import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from unittest import mock

from harness import ENGINE, FOLDER, Case, Repo

import judge
import stop

# The hook's input is never closed, so the check cannot finish.
STUCK = ("import sys; sys.path.insert(0, sys.argv[1]); import hooklimit, main; "
         "hooklimit.SECONDS = 0.3; sys.argv = ['main.py', sys.argv[2]]; main.main()")


class Limit(Case):
    def test_a_hook_that_takes_too_long_says_so(self):
        repo = Repo(self.base, "hl")
        for command, event in (("guard", "PreToolUse"), ("stopcheck", None), ("after-reset", "SessionStart")):
            process = subprocess.Popen([sys.executable, "-B", "-c", STUCK, str(ENGINE), command], cwd=repo.path,
                                       stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
            try:
                code = process.wait(timeout=20)
                out = process.stdout.read()
            finally:
                process.kill()
                process.stdin.close()
                process.stdout.close()
            said = json.loads(out)
            self.ok(code == 0, f"{command} exits cleanly", code)
            self.has(f"{command} says it did not check", said["systemMessage"], "not checked")
            self.has(f"{command} says what to do, not only where to read", said["systemMessage"], "orch state")
            self.ok(said.get("hookSpecificOutput", {}).get("hookEventName") == event,
                    f"{command} speaks to the agent where it can", out)
            self.ok("decision" not in said and "permissionDecision" not in out, f"{command} blocks nothing", out)
        self.finish()

    def test_a_check_that_breaks_says_so(self):
        repo = Repo(self.base, "br", {f"{FOLDER}/project.md": "Base branch: main\n"})
        run = repo.init("br")
        repo.says("bind", "sid", run, me=run)
        with mock.patch.object(judge, "lesson_rule", side_effect=RuntimeError("boom")):
            out = repo.hook("Bash", "sid", {"command": "echo hi"})
        self.has("the step is said to be unchecked", out, "not checked")
        self.hasnt("and is not refused", out, "deny")
        self.ok(repo.hook("Bash", "sid", {"command": "echo hi"}) == "", "a sound check says nothing")
        self.finish()

    def test_a_broken_stop_check_says_nothing_outside_a_run(self):
        repo = Repo(self.base, "bs")
        said, before = io.StringIO(), os.getcwd()
        os.chdir(repo.path)
        try:
            with mock.patch.object(stop, "bound_run", side_effect=RuntimeError("boom")), \
                    mock.patch.object(sys, "stdin", io.StringIO('{"session_id": "nobody"}')), \
                    contextlib.redirect_stdout(said):
                stop.cmd_stopcheck(None)
        finally:
            os.chdir(before)
        self.ok(said.getvalue() == "", "nothing is said", said.getvalue())
        self.finish()


if __name__ == "__main__":
    unittest.main()
