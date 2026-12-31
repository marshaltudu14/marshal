"""Temporary repositories, the engine called as its launcher calls it, and made-up session transcripts."""

import contextlib
import io
import itertools
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENGINE = ROOT / "src" / "engine"
CORE = ROOT / "src" / "core"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ENGINE))

import main as engine  # noqa: E402
from names import COMMAND, FOLDER  # noqa: E402

checks = 0

# Each command is its own process in real use, and message ids and heartbeats carry its number.
# The made-up numbers are never killed: a sweep kills the pid it finds in a heartbeat.
FIRST_PID = 10_000_000
_pids = itertools.count(FIRST_PID)
_kill, _own_pid = os.kill, os.getpid()
os.kill = lambda pid, sig: None if pid >= FIRST_PID or pid == _own_pid else _kill(pid, sig)


def posix(path) -> str:
    return str(path).replace("\\", "/")


def _remove(function, path, _):
    os.chmod(path, stat.S_IWRITE)
    function(path)


class Repo:
    def __init__(self, base: Path, name: str, files: dict | None = None):
        self.path = base / name
        self.path.mkdir()
        self.here = posix(self.path)
        self.git("init", "-q", "-b", "main")
        for key, value in (("user.email", "t@t.t"), ("user.name", "T"), ("core.autocrlf", "false")):
            self.git("config", key, value)
        self.write("f.txt", "x\n")
        for name_, text in (files or {}).items():
            self.write(name_, text)
        self.commit("base")

    def git(self, *args) -> str:
        return subprocess.run(["git", *args], cwd=self.path, capture_output=True, text=True, check=False).stdout

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-qm", message)

    def write(self, name: str, text: str) -> Path:
        path = self.path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def read(self, name: str) -> str:
        return (self.path / name).read_text(encoding="utf-8")

    def replace(self, name: str, old: str, new: str) -> None:
        self.write(name, self.read(name).replace(old, new))

    @property
    def coord(self) -> Path:
        return self.path / ".git" / "orchestration"

    def orch(self, *args, stdin: str = "", me: str = "", cwd: Path | None = None,
             sid: str = "") -> tuple[int, str]:
        """(exit code, everything printed) of one command, as `orch_id=<me> orch <args>` in the repository,
        from the session `sid` or, without one, a person's terminal."""
        out = io.StringIO()
        before, was_in, was_me = os.getcwd(), sys.stdin, os.environ.pop("ORCH_ID", None)
        session = os.environ.pop("CLAUDE_CODE_SESSION_ID", None)  # the tests may run inside one
        if sid:
            os.environ["CLAUDE_CODE_SESSION_ID"] = sid
        real_pid, number = os.getpid, next(_pids)
        os.getpid = lambda: number
        if me:
            os.environ["ORCH_ID"] = me
        os.chdir(cwd or self.path)
        sys.stdin = io.StringIO(stdin)
        code = 0
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                try:
                    engine.main([str(a) for a in args])
                except SystemExit as stop:
                    code = stop.code if isinstance(stop.code, int) else 1
        finally:
            os.getpid = real_pid
            os.chdir(before)
            sys.stdin = was_in
            os.environ.pop("ORCH_ID", None)
            os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
            if session is not None:
                os.environ["CLAUDE_CODE_SESSION_ID"] = session
            if was_me is not None:
                os.environ["ORCH_ID"] = was_me
        return code, out.getvalue()

    def says(self, *args, **kw) -> str:
        return self.orch(*args, **kw)[1]

    def init(self, slug: str, me: str = "") -> str:
        return self.says("init", slug, me=me).strip().splitlines()[-1]

    def hook(self, tool: str, sid: str, call: dict, **more) -> str:
        cwd = more.pop("cwd", self.here)
        payload = {"tool_name": tool, "session_id": sid, "cwd": cwd, "tool_input": call, **more}
        return self.says("guard", stdin=json.dumps(payload))


class Transcript:
    """A made-up session record in the shape the coding tool writes."""

    def __init__(self, path: Path):
        self.path = path
        self.path.write_text("", encoding="utf-8")

    def add(self, *records) -> None:
        with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
            for record in records:
                fh.write(json.dumps(record, separators=(",", ":")) + "\n")

    def use(self, name, inp, result="ok", extra=None, error=False) -> None:
        ident = str(time.time_ns())
        self.add({"type": "assistant", "message": {"content": [
                     {"type": "tool_use", "id": ident, "name": name, "input": inp}]}},
                 {"type": "user", "toolUseResult": extra or {}, "message": {"content": [
                     {"type": "tool_result", "tool_use_id": ident, "is_error": error, "content": result}]}})

    def compact(self):
        self.add({"type": "system", "subtype": "compact_boundary"})

    def read(self, path):
        self.use("Read", {"file_path": posix(path)})

    def denied(self, path):
        self.use("Read", {"file_path": posix(path)}, error=True)

    def attached(self, path):
        self.add({"type": "attachment", "attachment": {"type": "file", "filename": posix(path)}})

    def cat(self, command):
        self.use("Bash", {"command": command})

    def agent(self, ident, kind):
        self.use("Agent", {"subagent_type": kind, "prompt": "x"}, "Async agent launched successfully.",
                 {"agentId": ident, "isAsync": True})

    def reader(self, repo, ident, kind, area, sid="s"):
        """A reviewer is sent for an area: the guard sees the dispatch, then the record keeps it."""
        call = {"subagent_type": f"marshal:{kind}", "prompt": f"MODE: DETAILED\nAREA: {area}\nread {repo.here}"}
        use = f"toolu_{ident}"
        repo.hook("Agent", sid, call, tool_use_id=use, transcript_path=posix(self.path))
        self.add({"type": "assistant", "message": {"content": [
                     {"type": "tool_use", "id": use, "name": "Agent", "input": call}]}},
                 {"type": "user", "toolUseResult": {"agentId": ident, "isAsync": True}, "message": {"content": [
                     {"type": "tool_result", "tool_use_id": use, "content": "Async agent launched successfully."}]}})

    def notified(self, ident, result="", status="completed"):
        body = f"<result>{result}</result>" if result else ""
        self.add({"type": "queue-operation", "operation": "enqueue", "content":
                  f"<task-notification><task-id>{ident}</task-id><status>{status}</status>{body}</task-notification>"})

    def handback(self, ident, report):
        """A report handed back by the agent's own call, as the tool writes it into the lead's record."""
        lines = "\n".join("  " + line for line in report.split("\n"))
        self.add({"type": "user", "message": {"content":
                  f'Another Claude session sent a message:\n<agent-message from="{ident}">\n[Subagent hand-back] '
                  f"The report follows:\n{lines}\n</agent-message>"}})

    def done(self, ident):
        self.add({"type": "queue-operation", "operation": "enqueue",
                  "content": f"<task-notification><task-id>{ident}</task-id></task-notification>"})

    def wrote(self, path):
        self.use("Edit", {"file_path": posix(path), "old_string": "a", "new_string": "b"})

    def shell(self, ident, command):
        self.use("Bash", {"command": command, "run_in_background": True},
                 "Command running in background with ID: " + ident)


class Case(unittest.TestCase):
    """A scenario collects every failed check instead of stopping at the first."""

    def setUp(self):
        self.base = Path(os.path.realpath(tempfile.mkdtemp(prefix="engine-")))
        self.failed = []

    def tearDown(self):
        shutil.rmtree(self.base, onerror=_remove)

    def ok(self, condition, label, detail=""):
        global checks
        checks += 1
        if not condition:
            self.failed.append(f"{label} -- {str(detail)[:300]}")

    def has(self, label, text, part):
        self.ok(part.lower() in text.lower(), label, text)

    def hasnt(self, label, text, part):
        self.ok(part.lower() not in text.lower(), f"{label} (found {part!r})", text)

    def finish(self):
        self.assertEqual([], self.failed, "\n" + "\n".join(self.failed))
