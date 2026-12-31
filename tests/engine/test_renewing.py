"""A person renews a run's copy of the package by typing one command; no agent can."""

import json
import shutil
import subprocess
import sys
import unittest
from unittest import mock

from harness import FOLDER, ROOT, Case, Repo

from names import PACKAGE

ALIAS = f"{PACKAGE}-renew"


def pinned(repo, run):
    return repo.path / FOLDER / "private" / "runs" / run / "pinned"


def age(repo, run):
    """Make the run's copy look as if an earlier version had made it."""
    (pinned(repo, run) / "core" / "router.md").write_text("OLD\n", encoding="utf-8")
    record = pinned(repo, run).parent / "run.json"
    record.write_text(json.dumps({"version": "0.0.1", "tool": "unknown"}), encoding="utf-8")


def router(repo, run):
    return (pinned(repo, run) / "core" / "router.md").read_text(encoding="utf-8")


def version(repo, run):
    return json.loads((pinned(repo, run).parent / "run.json").read_text(encoding="utf-8"))["version"]


class Renewing(Case):
    def renew(self, repo, **kw):
        with mock.patch("atterminal.at_terminal", return_value=True):
            return repo.orch("renew-pins", **kw)

    def test_every_open_run_takes_the_installed_copy(self):
        repo = Repo(self.base, "p")
        first, second, closed = repo.init("a"), repo.init("b"), repo.init("c")
        repo.says("sweep", closed, me=closed)
        age(repo, first)
        age(repo, second)
        code, out = self.renew(repo)
        self.ok(code == 0, "renews", out)
        for run in (first, second):
            self.ok(router(repo, run) != "OLD\n", "the copy is the installed one", out)
            self.ok(version(repo, run) == "source", "and the run records its version", version(repo, run))
            self.has("and is named with what it had", out, f"{run}: 0.0.1 -> source")
        self.ok(not pinned(repo, closed).exists(), "a closed run gets no copy")
        self.hasnt("nor is it named", out, closed)
        left = sorted(p.name for p in pinned(repo, first).parent.glob("pinned*"))
        self.ok(left == ["pinned"], "nothing is left beside it", left)
        self.finish()

    def test_with_no_run_it_says_so(self):
        code, out = self.renew(Repo(self.base, "p"))
        self.ok(code == 0, "not a fault", out)
        self.has("says it", out, "nothing to renew")
        self.finish()

    def test_a_copy_that_cannot_be_replaced_stays_whole(self):
        repo = Repo(self.base, "p")
        run = repo.init("a")
        age(repo, run)
        with mock.patch("runs._swap", side_effect=PermissionError("in use")):
            code, out = self.renew(repo)
        self.ok(code != 0, "fails", out)
        self.has("names the run", out, f"not renewed: {run}")
        self.ok(router(repo, run) == "OLD\n" and version(repo, run) == "0.0.1", "as it was", out)
        self.finish()


class Terminal(Case):
    def boot(self, repo, *args, **env):
        return subprocess.run([sys.executable, "-B", str(ROOT / "src" / "engine" / "boot.py"), *args], cwd=repo.path,
                              stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8")

    def test_without_a_terminal_nothing_is_renewed(self):
        repo = Repo(self.base, "p")
        run = repo.init("a")
        age(repo, run)
        done = self.boot(repo, "renew-pins")
        self.ok(done.returncode != 0, "refused", done.stdout + done.stderr)
        self.has("and says what to do", done.stderr, f"git {ALIAS}")
        self.ok(router(repo, run) == "OLD\n", "the copy is untouched")
        self.finish()

    def test_the_installed_engine_runs_it_not_the_run_s_own(self):
        repo = Repo(self.base, "p")
        run = repo.init("a")
        (pinned(repo, run) / "engine" / "main.py").write_text("print('OLD ENGINE')\n", encoding="utf-8")
        done = self.boot(repo, "renew-pins", run)
        self.hasnt("not the pinned one", done.stdout + done.stderr, "OLD ENGINE")
        self.finish()

    def test_a_terminal_of_git_bash_on_windows_counts(self):
        from atterminal import is_pty_pipe
        for name in (r"\msys-dd50a72ab4668b33-pty0-from-master", r"\cygwin-e022582115c10879-pty12-to-master"):
            self.ok(is_pty_pipe(name), "a person's window", name)
        for name in (r"\msys-dd50a72ab4668b33-1234-pipe-0x5", r"\uv\abc", "", r"\pty0"):
            self.ok(not is_pty_pipe(name), "a program's pipe", name)
        self.finish()

    def test_git_runs_it_by_its_short_name(self):
        repo = Repo(self.base, "p")
        run = repo.init("a")
        age(repo, run)
        done = subprocess.run(["git", ALIAS], cwd=repo.path, stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, encoding="utf-8")
        self.has("the program answers", done.stderr, "your own terminal")
        self.ok(done.returncode != 0 and router(repo, run) == "OLD\n", "and refuses a program", done.stderr)
        self.finish()

    def test_a_session_start_points_the_launcher_at_the_installed_package_again(self):
        repo = Repo(self.base, "p")
        repo.init("a")
        launcher = repo.coord / "launch"
        launcher.write_text("#!/bin/sh\nexec sh \"/old/version/engine/launch\" \"$@\"\n", encoding="utf-8")
        out = repo.says("session-start", stdin=json.dumps({"session_id": "not-in-a-run"}))
        self.ok(out == "", "it says nothing outside a run", out)
        self.hasnt("and the old path is gone", launcher.read_text(encoding="utf-8"), "/old/version")
        self.finish()


class Agents(Case):
    RUNS = (
        f"git {ALIAS}",
        f"git -C . {ALIAS}",
        f"cd sub && git {ALIAS}",
        f"GIT_TRACE=1 winpty git.exe {ALIAS}",
        f"sh -c 'git {ALIAS}'",
        f'bash -lc "cd . && git {ALIAS}"',
        f'cmd //c "git {ALIAS}"',
        f'powershell -NoProfile -Command "git {ALIAS}"',
        f"& git {ALIAS}",
        f"script -qc 'git {ALIAS}' /dev/null",
        f"echo 'git {ALIAS}' | sh",
        f"bash <<'EOF'\ngit {ALIAS}\nEOF",
        f'eval "git {ALIAS}"',
        f"echo $(git {ALIAS})",
        'sh "$(git rev-parse --git-common-dir)/orchestration/launch" renew-pins',
        "L=.git/orchestration/launch; sh $L renew-pins",
        "orch renew-pins",
        "python src/engine/main.py renew-pins",
        "python -c \"import renewing; renewing.cmd_renew(None)\"",
        "python -c \"import subprocess; subprocess.run(['git', '" + ALIAS + "'])\"",
        f"git -c alias.x='!sh .git/orchestration/launch renew-pins' x",
        f"git config alias.x '!git {ALIAS}'",
        f"start git {ALIAS}",
        f'Start-Process cmd -ArgumentList "/c git {ALIAS}"',
        f"wt git {ALIAS}",
        f"""osascript -e 'tell application "Terminal" to do script "git {ALIAS}"'""",
        f"""expect -c 'spawn git {ALIAS}; expect eof'""",
    )
    READS = (
        f"grep -rn {ALIAS} README.md",
        "rg renew-pins src",
        f'git commit -m "say git {ALIAS} in the README"',
        f"git log --grep={ALIAS}",
        f"echo 'type git {ALIAS}'",
        f"cat <<'EOF' > notes.md\ngit {ALIAS}\nEOF",
        "python tests/engine/test_renewing.py",
        f"git config --get alias.{ALIAS}",
        "git diff src/engine/renewing.py",
        f'sh .git/orchestration/launch send ALL FYI "the user types git {ALIAS}"',
        f'gh pr create --body "type git {ALIAS}"',
    )

    def denied(self, repo, command, tool="Bash", sid="anyone", **more):
        return '"deny"' in repo.hook(tool, sid, {"command": command}, **more)

    def test_every_session_of_a_run_is_refused(self):
        repo = Repo(self.base, "p")
        run = repo.init("a")
        repo.says("bind", "lead", run, me=run)
        for command in self.RUNS:
            self.ok(not self.denied(repo, command), "a session outside a run is left alone", command)
            self.ok(self.denied(repo, command, sid="lead"), "in the run", command)
        self.ok(self.denied(repo, f"git {ALIAS}", tool="PowerShell", sid="lead"), "from PowerShell")
        self.ok(self.denied(repo, f"git {ALIAS}", agent_id="helper", sid="lead"), "a helper")
        out = repo.hook("Bash", "lead", {"command": f"git {ALIAS}"})
        self.has("and says who does it", out, "the user")
        self.finish()

    def test_reading_and_writing_about_it_passes(self):
        repo = Repo(self.base, "p")
        repo.init("a")
        for command in self.READS:
            out = repo.hook("Bash", "anyone", {"command": command})
            self.ok(out == "", "passes", f"{command} -> {out}")
        self.finish()

    def test_no_word_of_the_user_lets_it_pass(self):
        from allowing import KINDS
        self.ok(not any("renew" in kind for kind in KINDS), "there is no allow word", KINDS)
        self.finish()


if __name__ == "__main__":
    unittest.main()
