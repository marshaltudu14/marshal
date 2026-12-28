"""No single line releases a gate: `state: done`, `run:` and the removal of a record are held while
something is owed."""

import shutil
import unittest

from harness import FOLDER, Case, Repo, posix

F = f"{FOLDER}/work/f"
FEATURE = f"{F}/feature.md"
MILESTONE = f"{F}/milestones/f-M01.md"
CLOSED = "state: done\n\n# M01\n- [x] M01-CHECK batch check BATCH 1: PASS\n- [x] M01-G01 QA walk QA M01: PASS\n"
WAVE = ("kind: wave\nn: 1\nscope: feature\ncode: abc\nreaders: security\nfaults: {faults}\n"
        "at: 2026-01-0{day}T00:00:00Z\nresult: {result}\n")
FINDING = "state: open\nkind: finding\nscope: feature\nseverity: MAJOR\n\n# the total is wrong\n"


class Releasing(Case):
    def project(self):
        """A run with one feature that owes nothing."""
        repo = Repo(self.base, f"p{len(list(self.base.iterdir()))}")
        run = repo.init("a")
        repo.says("bind", "sid", run, me=run)
        repo.write(FEATURE, f"state: open\nrun: {run}\n\n# f\n")
        repo.write(MILESTONE, CLOSED)
        repo.run = run
        return repo

    def edit(self, repo, name, old, new, **more):
        return repo.hook("Edit", "sid", {"file_path": f"{repo.here}/{name}", "old_string": old,
                                         "new_string": new}, **more)

    def close(self, repo, **more):
        return self.edit(repo, FEATURE, "state: open", "state: done", **more)

    def sh(self, repo, command, **more):
        return repo.hook("Bash", "sid", {"command": command}, **more)

    def owe(self, repo, what):
        if what == "open milestone":
            repo.write(f"{F}/milestones/f-M02.md", "# M02\n- [ ] M02-T01 a\n")
        elif what == "walk record":
            repo.write(MILESTONE, CLOSED.replace(" QA M01: PASS", ""))
        elif what == "batch check":
            repo.write(MILESTONE, CLOSED.replace("- [x] M01-CHECK", "- [ ] M01-CHECK"))
        elif what == "review wave":
            repo.write(f"{F}/reviews/ledger.md", "Branch: feat/x\nKind: feature\nWaiver: none\n")
        elif what == "review ledger":
            repo.write(f"{F}/plan.md", "| M01 | committed | 1a2b3c4..5d6e7f8 |\n")
        elif what == "page look":
            repo.write(f"{F}/pages.md", "| page | web | phone | touched by | waits for |\n"
                                        "|---|---|---|---|---|\n| /a |  | n/a | M01 | - |\n")
        elif what == "finding":
            repo.write(f"{F}/reviews/2026-01-01-total.md", FINDING)
        elif what == "security finding":
            repo.write(f"{FOLDER}/private/findings/f/2026-01-01-key.md", FINDING)

    def test_each_thing_owed_holds_the_feature(self):
        for what, named in (("open milestone", "M02"), ("walk record", "M01-G01"), ("batch check", "M01-CHECK"),
                            ("review wave", "review wave"), ("review ledger", "review"), ("page look", "/a"),
                            ("finding", "total.md"), ("security finding", "key.md")):
            repo = self.project()
            self.owe(repo, what)
            out = self.close(repo)
            self.has(f"{what}: refused", out, '"deny"')
            self.has(f"{what}: named", out, named)
        self.finish()

    def test_a_clean_feature_closes_and_a_dropped_one_is_remarked(self):
        repo = self.project()
        repo.write(f"{F}/reviews/ledger.md", "Branch: feat/x\nKind: feature\nWaiver: none\n")
        repo.write(f"{F}/reviews/2026-01-01-wave-001-feature.md", WAVE.format(faults=0, day=1, result="CLEAN"))
        out = self.close(repo)
        self.ok(out == "", "a clean feature closes without a word", out)
        out = self.sh(repo, f"rm -rf {F}")
        self.ok(out == "", "and its folder may be removed", out)
        self.owe(repo, "open milestone")
        out = self.edit(repo, FEATURE, "state: open", "state: done\ndropped: no longer wanted, 2026-12-28")
        self.hasnt("dropped on the user's word passes", out, '"deny"')
        self.has("and is said", out, "dropped")
        self.has("with what it leaves", out, "M02")
        repo = self.project()
        self.owe(repo, "open milestone")
        for line in ("dropped:", "dropped: <the user's words, date>"):
            out = self.edit(repo, FEATURE, "state: open", f"state: done\n{line}")
            self.has(f"{line!r} drops nothing", out, '"deny"')
        self.finish()

    def test_every_way_of_writing_and_removing(self):
        repo = self.project()
        self.owe(repo, "open milestone")
        head = repo.read(FEATURE)
        out = repo.hook("Write", "sid", {"file_path": f"{repo.here}/{FEATURE}",
                                         "content": head.replace("state: open", "state: done")})
        self.has("by Write", out, '"deny"')
        self.has("by an agent", self.close(repo, agent_id="h1"), '"deny"')
        self.has("run removed", self.edit(repo, FEATURE, f"run: {repo.run}\n", ""), '"deny"')
        self.has("run changed", self.edit(repo, FEATURE, repo.run, "ORCH-other-0000"), '"deny"')
        self.hasnt("the rest of the head and the body are written", self.edit(repo, FEATURE, "# f", "# feature"),
                   '"deny"')
        for command in (
                f"rm {FEATURE}", f"rm -rf {F}", f"rm -r {FOLDER}/work", f"rm -rf {FOLDER}",
                f"rm -rf {FOLDER}/work/*", f"cd {F} && rm feature.md", f"mv {F} /tmp/gone",
                f"mv {FEATURE} {F}/old.md", f"git clean -fdx", f"echo 'state: done' > {FEATURE}",
                f"sed -i '1s/open/done/' {FEATURE}", f"cp /tmp/done.md {FEATURE}",
                f"Remove-Item -Recurse -Force {F}", f"f={FEATURE}; rm $f",
                f"rm -r {F}/reviews {F}/milestones", f"find {F} -delete",
                f"python -c \"import shutil; shutil.rmtree('{F}')\"",
                f"python - <<'E'\nfrom pathlib import Path\nPath('{FEATURE}').write_text('state: done')\nE"):
            self.has(command, self.sh(repo, command), '"deny"')
        for command in (f"cat {FEATURE}", f"ls {F}", "rm -rf build", f"grep -r done {F}",
                        f"cp {FEATURE} /tmp/copy.md", f"rm {MILESTONE}.bak"):
            self.hasnt(command, self.sh(repo, command), '"deny"')
        self.finish()

    def test_records_of_a_review_are_not_removed_while_owed(self):
        repo = self.project()
        repo.write(f"{F}/reviews/ledger.md", "Branch: feat/x\nKind: feature\nWaiver: none\n")
        repo.write(f"{F}/reviews/2026-01-01-wave-001-feature.md", WAVE.format(faults=0, day=1, result="CLEAN"))
        repo.write(f"{F}/reviews/2026-01-02-wave-002-feature.md", WAVE.format(faults=1, day=2, result="FAULTS"))
        for name in ("2026-01-02-wave-002-feature.md", "ledger.md"):
            self.has(name, self.sh(repo, f"rm {F}/reviews/{name}"), '"deny"')
        repo.write(f"{F}/reviews/2026-01-03-mended.md", FINDING.replace("open", "done"))
        self.hasnt("a mended finding is removed", self.sh(repo, f"rm {F}/reviews/2026-01-03-mended.md"),
                   '"deny"')
        self.finish()

    def test_the_other_things_closed_by_one_line(self):
        repo = self.project()
        repo.write(MILESTONE, "# M01\n- [ ] M01-T01 a\n- [ ] M01-G01 QA walk\n")

        def done(name, **more):
            return self.edit(repo, name, "state: open" if "state: open" in repo.read(name) else "# ",
                             "state: done" if "state: open" in repo.read(name) else "state: done\n\n# ", **more)

        out = done(MILESTONE)
        self.has("a milestone with open boxes is not closed", out, '"deny"')
        self.has("and they are named", out, "M01-T01")
        out = self.sh(repo, f"sed -i '1i state: done' {MILESTONE}")
        self.has("nor by script", out, '"deny"')
        repo.write(MILESTONE, "# M01\n- [x] M01-T01 a\n- [x] M01-G01 QA walk\n")
        self.has("nor ticked without its record", done(MILESTONE), '"deny"')
        repo.write(MILESTONE, "# M01\n- [x] M01-T01 a\n- [x] M01-G01 QA walk N/A, nothing to reach\n")
        self.hasnt("with every box earned it closes", done(MILESTONE), '"deny"')

        finding, later = f"{F}/reviews/2026-01-01-total.md", f"{F}/reviews/2026-01-02-other.md"
        for name in (finding, later):
            repo.write(name, "lesson: none, a slip in one sum\n" + FINDING)
        out = done(finding)
        self.hasnt("a finding is closed", out, '"deny"')
        self.has("and said, with no clean wave since", out, "total.md")
        repo.write(f"{F}/reviews/ledger.md", "Branch: feat/x\nKind: feature\nWaiver: none\n")
        repo.write(f"{F}/reviews/2026-01-05-wave-001-feature.md", WAVE.format(faults=0, day=5, result="CLEAN"))
        out = done(later)
        self.ok(out == "", "a clean wave after it earns the close", out)
        for name in (f"{FOLDER}/work/briefs/2026-01-01-a.md", f"{FOLDER}/work/decisions/2026-01-01-b.md"):
            repo.write(name, "state: open\n\n# one\n")
            out = done(name)
            self.hasnt(f"{name} is closed", out, '"deny"')
            self.has(f"{name} is said", out, "closed")
        self.finish()


if __name__ == "__main__":
    unittest.main()
