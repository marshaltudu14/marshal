"""A run opened on 0.2.x, whose steps send agents that are gone, after the package is updated."""

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import unittest
from unittest import mock

from harness import FOLDER, ROOT, Case, Repo

from names import RENEW

OLD = "5a75d3f"  # 0.2.5
HAVE = subprocess.run(["git", "cat-file", "-e", OLD + "^{commit}"], cwd=ROOT, capture_output=True).returncode == 0


def lay(at, src, version):
    """An installed package: the parts of a source tree, laid out as the launcher finds them."""
    shutil.rmtree(at, ignore_errors=True)
    for part in ("core", "kinds", "domains", "library", "engine"):
        if (src / "src" / part).is_dir():
            shutil.copytree(src / "src" / part, at / part, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(src / "name.json", at / "name.json")
    (at / ".claude-plugin").mkdir()
    (at / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}), encoding="utf-8")


@unittest.skipUnless(HAVE, "the history holds no 0.2.5")
class Upgrade(Case):
    def test_an_open_0_2_run_is_told_to_renew_and_can_read_roles(self):
        old = self.base / "old"
        archive = subprocess.run(["git", "archive", OLD, "src", "name.json"], cwd=ROOT, capture_output=True,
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

        lay(installed, old, "0.2.5")
        run = boot("init", "a").strip().splitlines()[-1]
        boot("bind", "sid", run)
        pinned = repo.path / FOLDER / "private" / "runs" / run / "pinned"
        lay(installed, ROOT, "0.3.0")

        out = boot("session-start", payload=json.dumps({"session_id": "sid"}))
        self.has("the person is told what to type", out, f"git {RENEW}")
        self.has("and why", out, "no longer has")
        self.has("init of the same run says it too", boot("init", run), f"git {RENEW}")
        self.has("a runner can read its role meanwhile", boot("role", "software/backend-reviewer", run=run),
                 'name: "backend-reviewer"')
        with mock.patch("atterminal.at_terminal", return_value=True):
            repo.orch("renew-pins")
        self.ok((pinned / "domains").is_dir(), "renewed, the run has the domains")
        self.finish()


if __name__ == "__main__":
    unittest.main()
