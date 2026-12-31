"""One way to green, honest for every reader, and ordinary command spellings held."""

import json
import unittest

from harness import FOLDER, Case, Repo, Transcript, posix

from shellwords import gh_calls, git_calls

READ_ALL = "PARTS : all: read\nNOT READ : none\nVERDICT : PASS"
THREE = ("backend-reviewer", "business-validator", "business-validator")


class Base(Case):
    def setup_run(self, facts="Base branch: develop\nRelease branches: main\n", name="op"):
        repo = Repo(self.base, name, {"app.py": "a\n", "other.py": "o\n", f"{FOLDER}/project.md": facts})
        repo.git("checkout", "-q", "-b", "develop")
        remote = self.base / f"{name}.git"
        repo.git("init", "-q", "--bare", str(remote))
        repo.git("remote", "add", "origin", str(remote))
        repo.git("push", "-q", "origin", "main", "develop")
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("app.py", "b\n")
        repo.commit("work")
        repo.git("checkout", "-q", "develop")
        run = repo.init("a")
        repo.says("bind", "s", run, me=run)
        repo.says("rounds", "init", "x", "--branch", "feat/x", me=run)
        self.said = Transcript(self.base / f"{name}.jsonl")
        self.number = 0
        return repo, run

    def hook(self, repo, tool, call, **more):
        return repo.hook(tool, "s", call, transcript_path=posix(self.said.path), **more)

    def sh(self, repo, command):
        return self.hook(repo, "Bash", {"command": command})

    def send(self, repo, kinds=THREE, report=READ_ALL, area="x"):
        for kind in kinds:
            self.number += 1
            ident = f"bbbbbbbb{self.number:04d}"
            self.said.reader(repo, ident, kind, area)
            self.said.handback(ident, report)

    def record(self, repo, *extra, sid="s"):
        self.sh(repo, "echo")
        return repo.orch("rounds", "record", "x", "--clean", *extra, sid=sid)


class OnePath(Base):
    def test_green_has_no_option_that_skips_a_check(self):
        repo, _ = self.setup_run()
        for extra in (("--readers", "backend P1 P2"), ("--not-read", "none"), ("--carried", "security P2"),
                      ("--milestone", "M01")):
            code, out = self.record(repo, *extra)
            self.ok(code != 0 and "unrecognized" in out, extra[0], out)
        self.ok(self.record(repo)[0] != 0, "no readers")
        self.send(repo)
        code, out = self.record(repo)
        self.ok(code == 0, "the readers are enough", out)
        wave = next((repo.path / FOLDER / "work" / "x" / "reviews").glob("*-wave-*.md"))
        self.has("the record names who read", wave.read_text(encoding="utf-8"), "readers: backend-reviewer")
        self.finish()

    def test_the_refusal_says_what_was_found(self):
        repo, _ = self.setup_run()
        self.send(repo, report="NOT READ : none (all 9 pages read)")
        self.has("its own line is quoted", self.record(repo)[1], "none (all 9 pages read)")
        self.send(repo, report="VERDICT : PASS")
        self.has("a missing line is named", self.record(repo)[1], "no NOT READ line")
        self.send(repo)
        self.ok(self.record(repo)[0] == 0, "a later complete reading replaces them")
        self.finish()

    def test_a_reader_still_running_or_stopped_blocks_until_replaced(self):
        repo, _ = self.setup_run()
        self.send(repo)
        self.said.reader(repo, "cccccccc0001", "security-auditor", "x")
        self.has("running", self.record(repo)[1], "has not reported")
        self.said.use("TaskStop", {"task_id": "cccccccc0001"})
        self.has("stopped", self.record(repo)[1], "was stopped")
        self.send(repo, kinds=("security-auditor",))
        self.ok(self.record(repo)[0] == 0, "replaced")
        self.finish()

    def test_readers_sent_together_keep_their_own_mark(self):
        repo, _ = self.setup_run()
        self.send(repo)
        self.ok(len(list((repo.coord / "read").glob(".sent-*"))) == 3, "one file for each dispatch")
        self.finish()

    def test_an_area_that_is_no_unit_is_said_when_the_reader_is_sent(self):
        repo, _ = self.setup_run()
        out = self.hook(repo, "Agent", {"subagent_type": "marshal:business-validator", "prompt": "AREA: x/nope"},
                        tool_use_id="toolu_1")
        self.has("told at once", out, "will not count")
        self.finish()

    def test_a_project_without_screens_needs_no_experience_reader(self):
        for facts, needs in (("kinds: []\n", False), ("kinds: [web-app]\n", True)):
            repo, _ = self.setup_run("Base branch: develop\n" + facts, name=f"k{int(needs)}")
            ledger = f"{FOLDER}/work/x/reviews/ledger.md"
            repo.write(ledger, repo.read(ledger) + "Unit: a = a*\nUnit: b = o*\n")
            self.send(repo, area="x/crossing")
            self.sh(repo, "echo")
            code, out = repo.orch("rounds", "record", "x", "--unit", "crossing", "--clean", sid="s")
            self.ok((code != 0) == needs and (("ux-reviewer" in out) == needs), facts, out)
        self.finish()

    def test_what_skips_a_review_is_not_written_by_hand(self):
        repo, _ = self.setup_run()
        ledger = repo.path / FOLDER / "work" / "x" / "reviews" / "ledger.md"

        def edit(old, new):
            return self.hook(repo, "Edit", {"file_path": posix(ledger), "old_string": old, "new_string": new})

        for word in ("no", "n", "non", "skipped"):
            self.has(word, edit("Waiver: none", f"Waiver: {word}"), "only the user waives")
        self.has("made a repair", edit("Kind: feature", "Kind: repair - x"), "--repair")
        out = self.hook(repo, "Write", {"file_path": posix(ledger.parent / "notes.md"),
                                        "content": "kind: wave\nresult: CLEAN\n"})
        self.has("a wave under another name", out, "never written by hand")
        self.hasnt("an ordinary edit", edit("# REVIEWS x", "# REVIEWS x "), "deny")
        code, out = repo.orch("rounds", "init", "y", "--branch", "feat/y", "--repair", "production stopped",
                              me=repo.says("init", "b").strip().splitlines()[-1])
        self.ok(code == 0, "a repair is begun as one", out)
        self.has("and says why", repo.read(f"{FOLDER}/work/y/reviews/ledger.md"), "Kind: repair - production")
        self.finish()


class Spellings(Base):
    def test_ordinary_spellings_of_shipping_are_held(self):
        repo, _ = self.setup_run()
        for command in ("echo ok # don't forget\ngit merge feat/x # it's done",
                        "if true; then git merge feat/x; fi", "for b in feat/x; do git merge $b; done",
                        "git push origin \\\n  feat/x:develop", "git push origin `\n  feat/x:develop",
                        "git push origin feat/x:heads/develop", "B=develop; git push origin feat/x:$B",
                        "git push origin feat/x:$TARGET", "time git merge feat/x", "sudo git merge feat/x",
                        "env A=1 git merge feat/x", "/usr/bin/git merge feat/x",
                        "& 'C:/Program Files/Git/bin/git.exe' merge feat/x", "$out = git merge feat/x",
                        "if ($?) { git merge feat/x }", "echo $(git merge feat/x)", "git merge feat/x 2>&1",
                        "git pull origin feat/x", "gh pr create --fill --head feat/x",
                        "gh -R o/r pr merge feat/x"):
            self.has(command, self.sh(repo, command), '"deny"')
        for command in ('git commit -m "then git merge feat/x; gh pr merge"', "echo git merge feat/x",
                        "# git merge feat/x", "cat <<'E'\ngit merge feat/x\nE", "git log --grep merge",
                        "git push origin feat/x", "git push -u origin HEAD:feat/x"):
            self.hasnt(command, self.sh(repo, command), '"deny"')
        self.finish()

    def test_the_parser(self):
        calls = [(s, a) for s, a, _ in git_calls("cd sub && git -C ../x -c a=b push --force origin main >log", "/r")]
        self.ok(calls == [("push", ["--force", "origin", "main"])], "options and redirects", calls)
        where = git_calls("cd sub; git status", "/r")[0][2].replace("\\", "/")
        self.ok(where.endswith("/r/sub"), "cd is followed", where)
        self.ok([a for a, _ in gh_calls("python lane.py gh pr merge x", "/r")] == [["pr", "merge", "x"]], "lane")
        self.ok(gh_calls("grep 'gh pr merge' x; echo gh pr merge", "/r") == [], "naming runs nothing")
        self.finish()


class Pushing(Base):
    def test_a_direct_change_to_a_file_with_an_unusual_name_is_not_read(self):
        repo, _ = self.setup_run()
        repo.git("checkout", "-q", "feat/x")
        repo.write("café.py", "1\n")
        repo.commit("more")
        repo.orch("rounds", "record", "x", "--clean")
        repo.git("checkout", "-q", "develop")
        repo.git("merge", "-q", "--no-ff", "-m", "m", "feat/x")
        repo.write("café.py", "slipped\n")
        repo.commit("direct")
        self.has("held", self.sh(repo, "git push origin develop"), '"deny"')
        self.finish()

    def test_two_reviewed_branches_and_a_rebased_one_may_be_pushed(self):
        repo, run = self.setup_run()
        repo.orch("rounds", "record", "x", "--clean")
        repo.git("checkout", "-q", "-b", "feat/y", "develop")
        repo.write("other.py", "y\n")
        repo.commit("y")
        repo.says("rounds", "init", "y", "--branch", "feat/y", me=run)
        repo.orch("rounds", "record", "y", "--clean")
        repo.git("checkout", "-q", "develop")
        repo.git("merge", "-q", "--no-ff", "-m", "m1", "feat/x")
        repo.git("rebase", "-q", "develop", "feat/y")
        repo.git("checkout", "-q", "develop")
        repo.git("merge", "-q", "--ff-only", "feat/y")
        self.hasnt("both were read", self.sh(repo, "git push origin develop"), '"deny"')
        self.finish()

    def test_a_step_refused_later_keeps_the_users_word(self):
        repo, run = self.setup_run()
        self.said.add({"type": "user", "message": {"content": "yes push it to main now"}})
        self.sh(repo, "git push origin feat/x:main")
        repo.says("allow", "release", "push it to main now", me=run)
        self.has("the review still holds it", self.sh(repo, "git push origin feat/x:main"), "review")
        self.has("the word is still open", repo.says("state", me=run), "release")
        self.finish()


class Blame(Base):
    def test_a_script_is_not_blamed_for_files_it_only_reads(self):
        repo, _ = self.setup_run()
        for command in ("python - <<'E'\nimport sys\ns = open('app.py').read()\nopen(sys.argv[1], 'w').write(s)\nE",
                        "python - <<'E'\nout = make()\nprint(open('app.py').read()); out.write_text('x')\nE",
                        "Set-Content -Path $out -Value (Get-Content app.py)",
                        "Get-Content app.py | Out-File -FilePath $env:TEMP/x.txt",
                        "cat app.py; sed -i 's/a/b/' $SOMEWHERE",
                        "python -m pytest; echo \"open('app.py','w')\""):
            self.hasnt(command, self.sh(repo, command), "by script")
        for command in ("Set-Content -Path app.py -Value x", "Set-Content app.py 'x'",
                        "python - <<'E'\nfiles = ['app.py', 'other.py']\nfor p in files:\n    open(p, 'w')\nE",
                        "F=app.py; sed -i 's/a/b/' $F"):
            self.has(command, self.sh(repo, command), "by script")
        self.finish()


if __name__ == "__main__":
    unittest.main()
