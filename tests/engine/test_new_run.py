"""The first calls of a new run: its heartbeat starts, and what happened before it holds nothing."""

import json
import time
import unittest
from unittest import mock

from harness import FOLDER, Case, Repo, Transcript, posix

import lifecycle  # noqa: E402  (the harness puts the engine on the path)


def stamp(offset: int) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(time.time() + offset))


class NewRun(Case):
    def project(self):
        return Repo(self.base, "nr", {f"{FOLDER}/project.md": "Base branch: main\n", "src/a.py": "a\n"})

    def test_the_first_heartbeat_needs_no_exported_id(self):
        repo = self.project()
        run = repo.init("nr")
        with mock.patch.object(lifecycle, "subprocess") as process:
            code, out = repo.orch("bind", "sid")
            self.ok(code == 0, "a run that never beat binds", out)
            code, out = repo.orch("heartbeat", "start")
            self.ok(code == 0 and process.Popen.called, "and its heartbeat starts", out)
        (repo.coord / "heartbeat" / f"{run}.json").write_text(json.dumps({"epoch": 1, "pid": 0}),
                                                               encoding="utf-8")
        code, out = repo.orch("heartbeat", "start")
        self.ok(code != 0, "a run that stopped beating is not taken up by the directory alone", out)
        self.has("and the way is said", out, "ORCH_ID=")
        self.finish()

    def test_beside_a_live_session_the_id_is_asked_for(self):
        repo = self.project()
        other = repo.init("other")
        repo.says("heartbeat", "beat", me=other)
        run = repo.init("nr", me=other)
        with mock.patch.object(lifecycle, "subprocess") as process:
            code, out = repo.orch("heartbeat", "start")
            self.ok(code != 0 and not process.Popen.called, "refused", out)
            self.has("with the way to say who", out, "ORCH_ID=")
            code, out = repo.orch("heartbeat", "start", me=run)
            self.ok(code == 0, "and it starts when said", out)
        self.finish()

    def test_a_compaction_before_the_run_holds_nothing(self):
        repo = self.project()
        tx = Transcript(repo.path / ".git" / "t.jsonl")
        tx.add({"type": "system", "subtype": "compact_boundary", "timestamp": stamp(-3600)})
        run = repo.init("nr")
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "# BOARD\nNOW: building\n")
        repo.says("bind", "sid", run, me=run)

        def commit():
            return repo.hook("Bash", "sid", {"command": "git commit -am x"}, transcript_path=posix(tx.path))

        self.hasnt("the first commit of a new run", commit(), "compacted")
        tx.add({"type": "system", "subtype": "compact_boundary", "timestamp": stamp(5)})
        self.has("a compaction during the run still holds", commit(), "compacted")
        self.finish()


if __name__ == "__main__":
    unittest.main()
