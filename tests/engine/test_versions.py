"""A run keeps its version, the launcher finds Python, and the reading after a reset stays small."""

import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from harness import FOLDER, ROOT, Case, Repo, posix

sys.path.insert(0, str(ROOT / "tests" / "context"))
import large_run  # noqa: E402


def bound(case, name="p", files=None, slug="run"):
    """A repository with one run that the session "sid" runs."""
    repo = Repo(case.base, name, files)
    run = repo.init(slug)
    repo.says("bind", "sid", run, me=run)
    return repo, run


class Reading(Case):
    def test_context_fails_over_a_limit(self):
        repo, run = bound(self)
        self.ok(repo.orch("context", run)[0] == 0, "a small run is within its limits")
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "a" * 9000)
        code, out = repo.orch("context", run)
        self.ok(code != 0, "a file over its limit fails", out)
        self.has("and is named", out, "board.md  OVER")
        self.finish()

    def test_a_large_run_stays_within_the_limit_after_a_reset(self):
        project = Repo(self.base, "large")
        large_run.build(project.path)
        code, out = project.orch("context", large_run.RUN)
        self.ok(code == 0, "within every limit", out)
        total = int(out.strip().splitlines()[-1].split()[0])
        self.ok(total <= 80000, "at most 80 KB", total)
        self.has("the index of briefs counts what does not fit",
                 project.read(f"{FOLDER}/private/index/briefs.md"), "more open in work/briefs/")
        self.hasnt("no full requirement document", out, "requirements.md")
        print(f"\nlarge run after a reset: {total} bytes")
        print(out)
        self.finish()


def package(at: Path, version: str) -> Path:
    """A copy of the package, laid out as an installed one."""
    for part in ("core", "domains", "engine"):
        shutil.copytree(ROOT / "src" / part, at / part, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "name.json", at / "name.json")
    (at / ".claude-plugin").mkdir()
    (at / ".claude-plugin" / "plugin.json").write_text(json.dumps({"version": version}), encoding="utf-8")
    return at


class Versions(Case):
    def test_a_run_survives_an_update(self):
        repo, installed = Repo(self.base, "p"), package(self.base / "pkg", "1.0.0")

        def boot(*args, sid="", stdin="", command="git push origin main"):
            payload = stdin or (json.dumps({"session_id": sid, "cwd": repo.here, "tool_name": "Bash",
                                            "tool_input": {"command": command}}) if sid else "")
            done = subprocess.run([sys.executable, "-B", str(installed / "engine" / "boot.py"), *args],
                                  cwd=repo.path, input=payload, capture_output=True, text=True, encoding="utf-8")
            return done.stdout + done.stderr

        run = boot("init", "a").strip().splitlines()[-1]
        boot("bind", "sid", run)
        kept = json.loads(repo.read(f"{FOLDER}/private/runs/{run}/run.json"))
        self.ok(kept == {"version": "1.0.0", "tool": "claude-code"}, "the run records its version", kept)

        for name, said, instead in (("guard.py", 'f"{COMMAND.upper()}: "', '"UPDATED: "'),
                                    ("rounds.py", "has no review ledger", "UPDATED")):
            module = installed / "engine" / name
            module.write_text(module.read_text(encoding="utf-8").replace(said, instead), encoding="utf-8")
        (installed / ".claude-plugin" / "plugin.json").write_text('{"version": "1.1.0"}', encoding="utf-8")

        out = boot("guard", sid="sid", command=f"rm -rf {FOLDER}/private/runs/{run}/pinned")
        self.has("the run is still held", out, '"deny"')
        self.hasnt("by the engine it started with", out, "UPDATED")
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("app.py", "x\n")
        repo.git("add", "app.py")
        repo.git("commit", "-qm", "work")
        out = boot("guard", sid="nobody", command="gh pr create")
        self.ok(out == "", "a session without a run hears nothing", out)
        out = boot("session-start", stdin=json.dumps({"session_id": "sid"}))
        self.has("the difference is said", out, "keeps version 1.0.0")
        out = boot("after-reset", sid="sid")
        self.has("a reset reads the kept steps", out, "pinned/core/RESUME.md")
        out = boot("init", "b")
        self.has("the first run on a new version says it", out, "first run on version 1.1.0")
        self.has("and whether programs changed", out, "changed: yes")
        boot("sweep", run)
        self.ok(not (repo.path / FOLDER / "private" / "runs" / run / "pinned").exists(),
                "closing the run removes its copy")
        self.finish()


class OldCopy(Case):
    def test_a_check_of_a_run_on_an_older_copy_says_how_to_renew(self):
        repo, installed = Repo(self.base, "p"), package(self.base / "pkg", "1.0.0")

        def boot(*args, payload=""):
            done = subprocess.run([sys.executable, "-B", str(installed / "engine" / "boot.py"), *args],
                                  cwd=repo.path, input=payload, capture_output=True, text=True,
                                  encoding="utf-8", timeout=60)
            return done.stdout

        run = boot("init", "a").strip().splitlines()[-1]
        boot("bind", "sid", run)
        kept = repo.path / FOLDER / "private" / "runs" / run / "pinned" / "engine"
        for name, old, new in (("guard.py", "r = root()", '__import__("time").sleep(60)'),
                               ("hooklimit.py", "SECONDS = 7.0", "SECONDS = 1.0")):
            text = (kept / name).read_text(encoding="utf-8")
            self.ok(old in text, f"{name} can be slowed")
            (kept / name).write_text(text.replace(old, new), encoding="utf-8")
        call = json.dumps({"session_id": "sid", "cwd": repo.here, "tool_name": "Bash",
                           "tool_input": {"command": "git push origin main"}})
        out = boot("guard", payload=call)
        self.has("refused", out, '"deny"')
        self.hasnt("same version, nothing to renew", out, "renew")
        (installed / ".claude-plugin" / "plugin.json").write_text('{"version": "1.1.0"}', encoding="utf-8")
        out = boot("guard", payload=call)
        self.has("the run's version", out, "version 1.0.0")
        self.has("the installed one", out, "1.1.0")
        self.has("how to renew", out, "git marshal-renew")
        self.finish()


SH = shutil.which("sh")


@unittest.skipUnless(SH, "no POSIX sh on the PATH (on Windows: Git Bash)")
class Launcher(Case):
    def launch(self, found: dict, *args):
        tools = self.base / "-".join(["path", *found])
        tools.mkdir(exist_ok=True)
        for name, body in found.items():
            script = tools / name
            script.write_text("#!/bin/sh\n" + body, encoding="utf-8", newline="\n")
            script.chmod(0o755)
        env = {"PATH": str(tools), "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
        return subprocess.run([SH, posix(ROOT / "src" / "engine" / "launch"), *args], env=env, cwd=self.base,
                              capture_output=True, text=True, encoding="utf-8")

    def test_python_under_each_name_and_missing(self):
        real = f'"{posix(sys.executable)}"'
        works = f'exec {real} "$@"\n'
        for name, body in (("python3", works), ("python", works), ("py", f'shift\nexec {real} "$@"\n')):
            done = self.launch({name: body}, "--help")
            self.ok(done.returncode == 0 and "usage: orch" in done.stdout, f"runs with {name}",
                    done.stdout + done.stderr)
        done = self.launch({"python3": "exit 1\n", "python": works}, "--help")
        self.ok(done.returncode == 0, "one too old or broken is passed over", done.stderr)
        none = {"python3": "exit 1\n"}
        done = self.launch(none, "init", "a")
        self.ok(done.returncode != 0, "a run does not start without Python", done.stdout)
        self.has("and says why", done.stderr, "Python 3.9 or newer was not found")
        sessions = self.base / ".git" / "orchestration" / "sessions"
        sessions.mkdir(parents=True)
        (sessions / "a.json").write_text("{}", encoding="utf-8")  # a run is open
        for hook in ("session-start", "after-reset"):
            done = self.launch(none, hook)
            self.has(f"{hook} says it loudly", json.loads(done.stdout)["systemMessage"],
                     "so no step is being enforced")
        for hook in ("guard", "stopcheck"):
            done = self.launch(none, hook)
            self.ok(done.returncode == 0 and not done.stdout, f"{hook} stops no work", done.stdout)
        self.finish()

    def test_the_check_the_command_makes_first(self):
        real = f'"{posix(sys.executable)}"'
        done = self.launch({"python3": f'exec {real} "$@"\n'}, "python-check")
        self.ok(done.returncode == 0 and not done.stdout + done.stderr, "silent with Python",
                done.stdout + done.stderr)
        store = 'echo "Python was not found; run without arguments to install from the Microsoft Store"\nexit 49\n'
        done = self.launch({"python3": store, "python": store}, "python-check")
        self.ok(done.returncode != 0, "a Store stub counts as missing", done.stdout)
        self.has("and says why", done.stderr, "Python 3.9 or newer was not found")
        self.finish()


if __name__ == "__main__":
    unittest.main()
