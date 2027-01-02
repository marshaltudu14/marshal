"""A run opened on an earlier version, after the package is updated."""

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import unittest
from pathlib import Path
from unittest import mock

from harness import FOLDER, ROOT, Case, Repo

import domains
from names import PACKAGE, RENEW

OLD = "5a75d3f"  # 0.2.5: an agent per role
GENERAL = "c7bd5dd"  # 0.3.0: three general agents, sent with the role in the brief


def have(commit):
    return subprocess.run(["git", "cat-file", "-e", commit + "^{commit}"], cwd=ROOT,
                          capture_output=True).returncode == 0


def lay(at, src, version):
    """An installed package: the parts of a source tree, laid out as the launcher finds them."""
    shutil.rmtree(at, ignore_errors=True)
    for part in ("core", "kinds", "domains", "library", "engine"):
        if (src / "src" / part).is_dir():
            shutil.copytree(src / "src" / part, at / part, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(src / "name.json", at / "name.json")
    (at / ".claude-plugin").mkdir()
    (at / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}), encoding="utf-8")


class Upgrade(Case):
    def open_run(self, commit, version):
        """A run opened on an old version, after which the package here is installed."""
        old = self.base / "old"
        archive = subprocess.run(["git", "archive", commit, "src", "name.json"], cwd=ROOT, capture_output=True,
                                 check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            tar.extractall(old)
        repo, installed = Repo(self.base, "p"), self.base / "pkg"

        def boot(*args, payload="", run=""):
            done = subprocess.run([sys.executable, "-B", str(installed / "engine" / "boot.py"), *args],
                                  cwd=repo.path, input=payload, capture_output=True, text=True,
                                  encoding="utf-8", timeout=60,
                                  env=dict(os.environ, ORCH_ID=run))
            return done.stdout + done.stderr

        lay(installed, old, version)
        run = boot("init", "a").strip().splitlines()[-1]
        boot("bind", "sid", run)
        lay(installed, ROOT, "0.4.0")
        return repo, boot, run, repo.path / FOLDER / "private" / "runs" / run / "pinned"

    def started(self, boot):
        return boot("session-start", payload=json.dumps({"session_id": "sid"}))

    @unittest.skipUnless(have(OLD), "the history holds no 0.2.5")
    def test_the_agents_a_0_2_run_sends_are_there_again(self):
        repo, boot, run, pinned = self.open_run(OLD, "0.2.5")
        names = subprocess.run(["git", "ls-tree", "--name-only", OLD, "src/agents/"], cwd=ROOT,
                               capture_output=True, text=True, check=True).stdout.split()
        names = [Path(n).stem for n in names if n.endswith(".md") and not n.endswith("README.md")]
        self.ok(names and all(domains.find(n) for n in names), "every agent of 0.2.5 is a role", names)
        out = self.started(boot)
        self.hasnt("so none is said to be gone", out, "no longer has")
        self.has("the person is told what to type", out, f"git {RENEW}")
        self.has("init of the same run says it too", boot("init", run), f"git {RENEW}")
        self.has("its role can still be read", boot("role", "software/backend-reviewer", run=run),
                 'name: "backend-reviewer"')
        with mock.patch("atterminal.at_terminal", return_value=True):
            repo.orch("renew-pins")
        self.ok((pinned / "domains").is_dir(), "renewed, the run has the domains")
        self.finish()

    @unittest.skipUnless(have(GENERAL), "the history holds no 0.3.0")
    def test_a_0_3_run_keeps_its_checks_and_is_told_which_agents_to_send(self):
        repo, boot, run, pinned = self.open_run(GENERAL, "0.3.0")

        def dispatch():
            return boot("guard", payload=json.dumps({
                "session_id": "sid", "cwd": str(repo.path), "tool_name": "Agent",
                "tool_input": {"subagent_type": f"{PACKAGE}:backend-implementer", "description": "d",
                               "prompt": "Add a button that exports."}}))

        self.has("its own checks hold the named agent", dispatch(), "no business brief")
        out = self.started(boot)
        self.has("it is told", out, "no longer has")
        self.has("what to send", out, f"{PACKAGE}:<role>")
        self.has("and what to type", out, f"git {RENEW}")
        with mock.patch("atterminal.at_terminal", return_value=True):
            repo.orch("renew-pins")
        self.hasnt("renewed, nothing is gone", self.started(boot), "no longer has")
        self.has("and the checks still hold", dispatch(), "no business brief")
        self.finish()


if __name__ == "__main__":
    unittest.main()
