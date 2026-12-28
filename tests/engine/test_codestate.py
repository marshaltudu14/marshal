"""The mark of the code a branch ships, and how often the branch's difference is read for it."""

import fnmatch
import hashlib
import os
import subprocess
import unittest
from unittest import mock

from harness import FOLDER, Case, Repo

import codestate


def mark(*parts: str) -> str:
    return hashlib.sha256("".join(parts).encode()).hexdigest()[:12]


class CodeState(Case):
    def repo(self) -> Repo:
        repo = Repo(self.base, "cs", {"a.py": "a\nb\n", "b.py": "c\n", "docs/d.md": "d\n"})
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("a.py", "a\nB\n")
        repo.write("b.py", "C\n")
        repo.write("blob.bin", "\0x")
        repo.write("docs/d.md", "more\n")
        repo.commit("work")
        return repo

    def test_marks_are_those_of_the_changed_code_lines(self):
        repo = self.repo()
        a = "diff --git a/a.py b/a.py" "-b\n" "+B\n"
        b = "diff --git a/b.py b/b.py" "-c\n" "+C\n"
        blob = ("diff --git a/blob.bin b/blob.bin" "new file mode 100644"
                + repo.git("rev-parse", "feat/x:blob.bin").strip())
        run = repo.init("cs")
        repo.says("rounds", "init", "f", "--branch", "feat/x", me=run)
        ledger = f"{FOLDER}/work/f/reviews/ledger.md"
        repo.write(ledger, repo.read(ledger) + "Unit: A = a.py\nUnit: B = b.py, blob.*\nUnit: N = none/*\n")
        for unit in ("A", "B", "N"):
            repo.says("rounds", "record", "f", "--unit", unit, "--faults", "1", me=run)
        said = {}
        for wave in (repo.path / FOLDER / "work" / "f" / "reviews").glob("*-wave-*.md"):
            lines = dict(l.split(": ", 1) for l in wave.read_text(encoding="utf-8").splitlines())
            said[lines["scope"]] = lines["code"]
        self.ok(said == {"A": mark(a), "B": mark(b, blob), "N": "-"}, "each unit has its own mark", said)
        self.finish()

    def test_patterns_match_as_fnmatch_does(self):
        patterns = ["a.py", "src/*/x?.ts", "blob.*", "[ab]/*", "[!ab]*.PY", "x(y)/[[]id]/*"]
        paths = ["a.py", "A.PY", "src/q/r/x1.ts", "src\\q\\x1.ts", "blob.bin", "a/b", "c.py", "x(y)/[id]/z", "a.pyc"]
        for pattern in patterns:
            one = codestate.matching([pattern, "never"])
            for path in paths:
                self.ok(one(os.path.normcase(path)) == fnmatch.fnmatch(path, pattern), f"{pattern} on {path}")
        self.finish()

    def test_a_changed_file_in_no_unit_stops_the_pull_request(self):
        repo = self.repo()
        run = repo.init("cs")
        repo.says("bind", "s", run, me=run)
        repo.says("rounds", "init", "f", "--branch", "feat/x", me=run)
        ledger = f"{FOLDER}/work/f/reviews/ledger.md"
        repo.write(ledger, repo.read(ledger) + "Unit: A = a.py\nUnit: B = blob.*\n")
        out = repo.hook("Bash", "s", {"command": "gh pr create --fill"})
        self.has("the file nobody reads is named", out, "belong to no unit, so nobody reads them: b.py.")
        self.finish()

    def test_one_command_reads_the_difference_once_and_the_next_reads_it_anew(self):
        repo = self.repo()
        run = repo.init("cs")
        repo.says("rounds", "init", "f", "--branch", "feat/x", me=run)
        ledger = f"{FOLDER}/work/f/reviews/ledger.md"
        repo.write(ledger, repo.read(ledger) + "Unit: A = a.py\nUnit: B = b.py\nUnit: C = blob.bin\n")
        repo.says("rounds", "record", "f", "--unit", "A", "--clean", "--readers",
                  "security P1-shop P2-school", me=run)
        read, real = [], subprocess.run

        def counted(args, *more, **kw):
            if "diff" in args:
                read.append(args)
            return real(args, *more, **kw)

        with mock.patch.object(codestate.subprocess, "run", counted):
            out = repo.says("rounds", "show", "f")
            self.has("the green unit", out, "A green")
            self.ok(len(read) == 1, "read once for every unit and the lists", len(read))
            repo.write("a.py", "a\nBB\n")
            repo.commit("later")
            self.has("a later command sees the new code", repo.says("rounds", "show", "f"), "A open")
            self.ok(len(read) == 2, "and reads it once", len(read))
        self.finish()


if __name__ == "__main__":
    unittest.main()
