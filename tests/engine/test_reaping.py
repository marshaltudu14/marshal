"""An open run is not reaped."""

import json
import os
import time
import unittest

from harness import FOLDER, Case, Repo


class Reaping(Case):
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

    def test_a_live_run_between_merges_is_not_told_to_sweep(self):
        repo = Repo(self.base, "lv")
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "NOW: x\n")
        repo.says("register", "--branch", "main", me=run)
        repo.says("heartbeat", "beat", me=run)
        out = repo.says("reap", "main", "--apply")
        self.has("left alone", out, "LIVE")
        self.hasnt("not called leaked", out, "LEAKED")
        self.finish()


if __name__ == "__main__":
    unittest.main()
