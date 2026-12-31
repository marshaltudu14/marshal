"""A green review wave before a pull request, units with a crossing, and the owed review at a stop
(sections 19, 19b and 20 of the old suite)."""

import json
import unittest
from unittest import mock

from harness import FOLDER, Case, Repo, Transcript, posix

import merging

ALL = "backend database frontend security scalability P1-shop P2-school P3-factory"


class Reviews(Case):
    def test_the_other_ways_gh_is_typed_are_read(self):
        repo = Repo(self.base, "sp", {"app.py": "a\n"})
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("app.py", "b\n")
        repo.commit("work")
        run = repo.init("sp")
        repo.says("bind", "s", run, me=run)
        for command in ("gh pr new --fill", "gh -R o/r pr create", "gh pr -R o/r create",
                        "gh -R o/r pr merge feat/x", "gh pr --repo=o/r merge feat/x"):
            self.has(command, repo.hook("Bash", "s", {"command": command}), '"deny"')
        for command in ("gh -R o/r pr merge 3", "gh pr -R o/r merge 3"):
            self.ok(merging.merge_act(command, "", ask=lambda args, cwd: None), command + " needs a person")
        self.finish()

    def test_a_merge_is_asked_about_the_pull_request_it_names(self):
        for command, named in (("gh pr merge --squash feat/x", "feat/x"), ("gh pr merge feat/x --squash", "feat/x"),
                               ("gh pr merge -t 'a title' feat/x", "feat/x"), ("gh pr merge -R o/r -d 7", "7")):
            asked = []
            merging.merge_act(command, "", ask=lambda args, cwd: asked.append(args))
            self.ok(asked and asked[0][:1] == [named], command, asked)
        self.finish()

    def test_a_release_refusal_names_the_review_that_is_owed(self):
        repo = Repo(self.base, "ow")
        run = repo.init("ow")
        repo.says("bind", "s", run, me=run)
        repo.git("checkout", "-q", "-b", "feat/x")
        repo.write("app.py", "b\n")
        repo.commit("work")
        repo.write(f"{FOLDER}/work/pay/feature.md", "# pay\n")
        repo.says("rounds", "init", "pay", "--branch", "feat/x", me=run)
        repo.git("checkout", "-q", "main")
        out = repo.hook("Bash", "s", {"command": "git push origin main"})
        self.has("held for the user's word", out, "needs the user's word")
        self.has("and says what is owed", out, "review of pay is not finished")
        self.finish()

    def test_waves_ledger_units_and_stop(self):
        repo = Repo(self.base, "rv", {"app.py": "a\nb\nc\nd\ne\nf\ng\nh\n", "docs/d.md": "d\n"})
        orch, says, git = repo.orch, repo.says, repo.git
        git("checkout", "-q", "-b", "feat/pay")
        repo.replace("app.py", "b\n", "B\n")
        repo.commit("work")
        run = repo.init("rv")
        says("heartbeat", "beat", me=run)
        says("bind", "s", run, me=run)
        person = {"state": "APPROVED", "author": {"login": "maria"}}
        approved = mock.patch.object(merging, "view", lambda args, cwd: {
            "reviewDecision": "APPROVED", "latestReviews": [person]})
        approved.start()  # so that only the wave is in question below
        self.addCleanup(approved.stop)

        def pr(command, tool="Bash", cwd=None):
            return repo.hook(tool, "s", {"command": command}, **({"cwd": cwd} if cwd else {}))

        def record(feature, *args, readers=ALL):
            return orch("rounds", "record", feature, "--readers", readers, *args)

        out = pr("gh pr create --fill")
        self.has("a branch without a ledger is refused", out, '"deny"')
        self.has("and told how to begin", out, "rounds init")
        self.has("from PowerShell too", pr("gh pr create --fill", "PowerShell"), '"deny"')
        code, out = orch("rounds", "init", "pay", "--branch", "feat/pay", me=run)
        self.ok(code == 0, "rounds init writes a ledger", out)
        ledger = f"{FOLDER}/work/pay/reviews/ledger.md"
        self.ok((repo.path / ledger).is_file(), "ledger is in the feature folder")
        out = pr("gh pr create --fill")
        self.has("no wave is refused", out, "needs a green review wave")
        self.has("names the file", out, "ledger.md")
        self.ok(record("pay", "--clean", readers="backend security P1-shop")[0] != 0,
                "a green wave with one business reader is refused")
        self.ok(record("pay", "--clean", readers="backend P1-shop P2-school")[0] != 0,
                "a green wave without security is refused")
        self.ok(record("pay", "--clean", "--carried", "security P2-school", readers="backend P1-shop")[0] != 0,
                "the first wave carries nothing over")
        record("pay", "--clean")
        self.hasnt("one green wave is allowed", pr("gh pr create --fill"), "deny")
        self.hasnt("merge is allowed by branch name", pr("gh pr merge feat/pay --merge"), "deny")
        self.has("merge by number asks for the branch", pr("gh pr merge 12"), "name the branch")
        with open(repo.path / "docs/d.md", "a", encoding="utf-8") as fh:
            fh.write("more\n")
        repo.commit("docs")
        self.hasnt("a later document change is allowed", pr("gh pr create --fill"), "deny")
        git("checkout", "-q", "main")
        repo.replace("app.py", "g\n", "G\n")
        repo.commit("base moves in the same file")
        git("checkout", "-q", "feat/pay")
        git("merge", "-q", "--no-edit", "main")
        self.hasnt("a plain merge of the base is allowed", pr("gh pr create --fill"), "deny")
        repo.write("app.py", repo.read("app.py") + "z\n")
        repo.commit("later")
        self.has("a later code change is refused", pr("gh pr create --fill"), "needs a green review wave")
        out = pr('git commit -m "then gh pr create"')
        self.hasnt("a command that only mentions it is left alone", out, "deny")
        self.has("after cd and with --head", pr("cd . && gh pr create --head feat/pay"), '"deny"')
        record("pay", "--clean")
        record("pay", "--faults", "2")
        self.has("a fault opens the review again", says("rounds", "show", "pay"), "needs a green review wave")
        self.ok(record("pay", "--clean", "--carried", "security P1 P2", readers="backend")[0] != 0,
                "a wave after a repair has a fresh business reader")
        record("pay", "--clean", "--carried", "security P2-school", readers="backend P1-shop")
        self.has("a wave of some angles is green with the rest carried over",
                 says("rounds", "show", "pay"), "pay: green")
        waves = "".join(p.read_text(encoding="utf-8") for p in (repo.path / ledger).parent.glob("*-wave-*.md"))
        self.has("the ledger names what was carried over", waves, "carried: security P2-school")
        says("rounds", "reset", "pay", "owner found a fault")
        self.has("a fault outside a wave opens it as well",
                 says("rounds", "show", "pay"), "needs a green review wave")
        record("pay", "--clean", "--milestone", "M01")
        self.has("a milestone wave does not count for the feature",
                 says("rounds", "show", "pay"), "needs a green review wave")
        repo.replace(ledger, "Kind: feature", "Kind: repair - production stopped")
        record("pay", "--clean", readers="backend")
        self.hasnt("a single repair names only the angles it touches", pr("gh pr create --fill"), "deny")
        repo.replace(ledger, "Kind: repair - production stopped", "Kind: feature")
        repo.replace(ledger, "Waiver: none", "Waiver: owner said ship it, 2001-01-01")
        self.hasnt("a recorded owner decision is allowed", pr("gh pr create --fill"), "deny")
        repo.replace(ledger, "Waiver: owner said ship it, 2001-01-01", "Waiver: none")
        kept = repo.read(ledger)
        broken = repo.write(f"{FOLDER}/work/pay/reviews/2001-01-01-wave-900-feature.md", "kind: wave\nn: 1\n")
        out = pr("gh pr create --fill")
        self.has("a broken ledger is refused in words", out, "cannot be read")
        self.hasnt("without a crash", out, "Traceback")
        broken.unlink()
        self.ok(pr("ls -la") == "", "other commands are untouched")
        git("checkout", "-q", "-b", "notes", "main")
        repo.write("docs/d.md", repo.read("docs/d.md") + "n\n")
        repo.commit("n")
        self.hasnt("a documents-only branch needs no wave", pr("gh pr create --fill"), "deny")
        git("checkout", "-q", "main")
        self.hasnt("the base branch itself is not a feature", pr("gh pr create --fill"), "deny")

        # 19b units and the crossing
        git("checkout", "-q", "-b", "feat/big", "main")
        for name in ("inv/a.py", "rol/b.py", "shared/s.py"):
            repo.write(name, "1\n")
        git("add", "inv", "rol", "shared")
        git("commit", "-qm", "big")
        orch("rounds", "init", "big", "--branch", "feat/big", me=run)
        repo.replace(f"{FOLDER}/work/big/reviews/ledger.md", "Waiver: none",
                     "Waiver: none\nUnit: invite = inv/*, shared/*\nUnit: roles = rol/*, shared/*")
        self.ok(record("big", "--clean")[0] != 0, "a green wave of a feature with units names its unit")
        for unit in ("invite", "roles"):
            record("big", "--unit", unit, "--clean")
        self.has("green units without the crossing are refused", pr("gh pr create --fill"), "crossing")
        self.ok(record("big", "--unit", "crossing", "--clean", readers="P1-a")[0] != 0,
                "the crossing has two business readers")
        record("big", "--unit", "crossing", "--clean", readers="P1-a P3-c ux")
        self.hasnt("green units and crossing are allowed", pr("gh pr create --fill"), "deny")
        repo.write("inv/a.py", "1\n2\n")
        repo.commit("fix")
        out = says("rounds", "show", "big")
        self.has("a repair reopens the touched unit", out, "invite open")
        self.has("and leaves the other", out, "roles green")
        self.has("and reopens the crossing", out, "crossing open")
        repo.write("shared/s.py", "1\n2\n")
        repo.commit("shared")
        self.has("shared code reopens every unit that holds it", says("rounds", "show", "big"), "roles open")
        self.ok(record("big", "--unit", "crossing", "--faults", "1", readers="P1-a P3-b")[0] != 0,
                "a fault in the crossing names its units")
        record("big", "--unit", "roles", "--clean")
        record("big", "--unit", "crossing,roles", "--faults", "1", readers="P1-a P3-b")
        self.has("a crossing fault reopens its unit", says("rounds", "show", "big"), "roles open")
        repo.write("orphan.py", "1\n")
        git("add", "orphan.py")
        git("commit", "-qm", "orphan")
        self.has("a changed file in no unit is refused", pr("gh pr create --fill"), "orphan.py")
        git("checkout", "-q", "main")
        for path in sorted((repo.path / FOLDER / "work" / "big").rglob("*"), reverse=True):
            path.rmdir() if path.is_dir() else path.unlink()
        (repo.path / FOLDER / "work" / "big").rmdir()

        # 20 the stop hook names a feature whose review is owed
        git("checkout", "-q", "feat/pay")
        repo.write(ledger, kept)
        says("rounds", "reset", "pay", "a fault was found")
        (repo.path / FOLDER / "work" / "pay" / "milestones").mkdir(exist_ok=True)
        repo.write(f"{FOLDER}/work/pay/plan.md", "| M01 | committed | 1a2b3c4..5d6e7f8 |\n")
        says("bind", "rv-sid", run)
        tx = Transcript(self.base / "t.jsonl")
        tx.add({"type": "user", "message": {"content": "hi"}})
        payload = json.dumps({"session_id": "rv-sid", "transcript_path": posix(tx.path)})
        out = says("stopcheck", stdin=payload)
        self.has("an owed review blocks the stop", out, "review wave")
        self.has("and names the feature", out, "pay")
        repo.write(f"{FOLDER}/work/zzq/reviews/ledger.md", kept)
        repo.write(f"{FOLDER}/work/zzq/plan.md", "| M01 | committed | 1a2b3c4..5d6e7f8 |\n")
        self.has("a committed plan with no recorded wave is owed", says("stopcheck", stdin=payload), "zzq")
        self.finish()


if __name__ == "__main__":
    unittest.main()
