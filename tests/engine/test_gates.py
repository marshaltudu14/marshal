"""What the workflow calls mandatory (section 23 of the old suite)."""

import json
import os
import unittest

from harness import CORE, FOLDER, Case, Repo, Transcript, posix, sent

FACTS = ("Base branch: main\nRelease branches: release\nRelease commands: ship-it\\.sh\n"
         "Heavy commands: build-all\nUncommitted files: 3\n")
RESUME, STEP = CORE / "RESUME.md", CORE / "05-stages" / "step-9-validate.md"


class Gates(Case):
    def test_gates(self):
        repo = Repo(self.base, "gt", {"src/a.py": "a\n", f"{FOLDER}/project.md": FACTS,
                                      f"{FOLDER}/.gitignore": "private/\ndrafts/\nproposals/\nbackup/\nwork/\n"})
        orch, says, git = repo.orch, repo.says, repo.git
        here = repo.here
        G1 = repo.init("gt")
        says("heartbeat", "beat", me=G1)
        RUN, F = f"{FOLDER}/private/runs/{G1}", f"{FOLDER}/work/f"
        BOARD, M01 = f"{RUN}/board.md", f"{F}/milestones/f-M01.md"
        repo.write(BOARD, "# BOARD\nNOW: building\n\n| Feature | Status |\n|---|---|\n"
                          "| X | paused by the owner, `old/plan.md` |\n")
        repo.write(M01, "- [ ] M01-T01 a\n- [ ] M01-CHECK batch check\n- [ ] M01-G01 QA walk\n")
        repo.write(f"{FOLDER}/work/old/milestones/old-M09.md", "- [ ] M09-T01 paused work\n")
        says("bind", "gt-sid", G1)
        tx = Transcript(repo.path / ".git" / "t.jsonl")

        def call(tool, inp, sid="gt-sid", **more):
            return repo.hook(tool, sid, inp, transcript_path=posix(tx.path), **more)

        def sh(command, tool="Bash", **more):
            return call(tool, {"command": command}, **more)

        def ag(kind="backend-implementer", prompt=None, description="d"):
            return call("Agent", sent(kind, prompt or f"MODE: DETAILED. {here}/src fix the red test. Return files.",
                                      description=description))

        def ed(name, old, new, **more):
            return call("Edit", {"file_path": f"{here}/{name}", "old_string": old, "new_string": new}, **more)

        def read_all():
            tx.read(RESUME)
            tx.read(f"{here}/{BOARD}")
            tx.read(f"{here}/{M01}")

        self.hasnt("with nothing owed an agent starts", ag(), "deny")
        tx.compact()
        out = ag()
        self.has("after a compaction an agent waits for RESUME", out, '"deny"')
        self.has("and it is named", out, "RESUME.md")
        self.has("with the board", out, "board.md")
        self.has("and the active milestone", out, "f-M01.md")
        self.hasnt("not the paused one", out, "old-M09")
        self.has("a write outside the run folder waits too", ed("src/a.py", "a", "b"), '"deny"')
        self.has("a commit waits, from PowerShell", sh("git commit -am x", "PowerShell"), '"deny"')
        self.hasnt("the run folder may be written", ed(BOARD, "building", "built"), "deny")
        self.hasnt("a lookup may start", ag("Explore"), "deny")
        tx.denied(RESUME)
        self.has("a refused read is no read", ag(), "RESUME.md")
        tx.read(RESUME)
        tx.cat(f"cd {here}/{FOLDER} && cat private/runs/{G1}/board.md work/f/milestones/f-M01.md")
        self.hasnt("after the reads the same call passes", ag(), "deny")
        git("worktree", "add", "-q", posix(self.base / "gt-wt"), "-b", "feat/w")
        tx.compact()
        out = call("Edit", {"file_path": posix(self.base / "gt-wt" / "src" / "a.py"),
                            "old_string": "a", "new_string": "b"})
        self.has("a write in a worktree waits too", out, '"deny"')
        out = call("Write", {"file_path": posix(self.base / "note.txt"), "content": "b"})
        self.hasnt("a scratch file outside the repository does not", out, "deny")
        tx.attached(RESUME)
        tx.attached(f"{here}/{BOARD}")
        tx.attached(f"{here}/{M01}")
        self.hasnt("files the harness put back into the context count as read", ag(), "deny")
        tx.compact()
        self.has("the next compaction asks again", ag(), '"deny"')
        self.ok(orch("allow", "unread", "x")[0] != 0, "an exception needs a reason")
        says("allow", "unread", "emergency: production is down", me=G1)
        tx.add({"type": "user", "message": {"content": "production is down, go on"}})
        self.hasnt("a recorded exception lets one call through", ag(), "deny")
        self.has("and only one", ag(), '"deny"')
        self.has("the exception is in the log", repo.read(".git/orchestration/gates.log"), '"what": "allow"')
        read_all()

        # the step's file
        repo.replace(BOARD, "NOW: building", "NOW: \u00a79 walk \u2192 05-stages/step-9-validate.md")
        out = ag()
        self.has("a costly act names the step file that was not read", out, "step-9-validate.md")
        self.has("and refuses", out, '"deny"')
        out = sh("git commit -m x")
        self.has("a plain act brings one remark", out, "step-9-validate.md")
        self.hasnt("not a refusal", out, '"deny"')
        self.hasnt("said once", sh("git commit -m x"), "step-9-validate")
        tx.read(STEP)
        self.hasnt("read, then the same call passes", ag(), "deny")

        # a builder and its brief
        def built(text):
            return ag("backend-implementer", f"MODE: DETAILED {here}/src {text}")
        self.has("a builder for a decision without its brief is refused",
                 built("add a button that exports. Return files."), '"deny"')
        self.hasnt("with its brief named it starts", built("SERVES: BB-07 add the export. Return files."), "deny")
        out = ag("backend-reviewer", f"MODE: DETAILED {here}/src read it. Return findings.\nAREA: shop/export")
        self.hasnt("a reader needs none and hears nothing", out, "BRIEF")
        self.hasnt("a repair hears nothing", ag(), "BRIEF")
        out = ag("backend-implementer", f"{here}/src Your brief with all blocks: C:/tmp/briefs/export.md "
                                        "MODE: DETAILED. add the export. Return files.")
        self.hasnt("a brief kept in a file counts", out, "deny")

        # a report not recorded, a brief with missing blocks
        tx.agent("aaaaaaaa1", "backend-reviewer")
        tx.done("aaaaaaaa1")
        out = ag()
        self.has("a report not recorded is said before the next dispatch", out, "report came in")
        self.hasnt("without refusing", out, "deny")
        self.hasnt("once", ag(), "report came in")
        self.has("a brief with missing blocks is remarked", ag("frontend-builder", "fix it"), "MODE")
        short = f"MODE: DETAILED\nAREA: shop/access\nAngle: business, P1 in a shop. Read only {here}/src."
        self.hasnt("a reviewer's short brief is whole", ag("business-validator", short), "This brief has no")
        self.has("one without its area is remarked", ag("security-auditor", f"Read only {here}/src."), "AREA")

        # no number of agents refuses a dispatch
        for i in range(8):
            tx.agent(f"bbbbbbbb{i}", "backend-implementer")
            tx.agent(f"cccccccc{i}", "backend-reviewer")
        self.hasnt("one more writer starts", ag(), "deny")
        self.hasnt("one more reader starts", ag("backend-reviewer"), "deny")
        for i in range(8):
            tx.done(f"bbbbbbbb{i}")
            tx.done(f"cccccccc{i}")
        tx.wrote(f"{here}/{BOARD}")

        # closing needs its record
        self.has("a batch check is not ticked without its line",
                 ed(M01, "- [ ] M01-CHECK", "- [x] M01-CHECK"), '"deny"')
        self.hasnt("a task is ticked freely", ed(M01, "- [ ] M01-T01", "- [x] M01-T01"), "deny")
        self.hasnt("with its line in the same edit",
                   ed(M01, "- [ ] M01-CHECK batch check", "- [x] M01-CHECK BATCH 1: PASS"), "deny")
        self.hasnt("N/A with a reason passes",
                   ed(M01, "- [ ] M01-G01 QA walk", "- [x] M01-G01 QA walk N/A, nothing reachable"), "deny")
        self.has("a walk is not ticked without its record", ed(M01, "- [ ] M01-G01", "- [x] M01-G01"), "QA M01")
        repo.write(M01, repo.read(M01) + "- [ ] M01-G01-sec security audit\n- [ ] M01-G02 QA walk, roles\n")
        self.hasnt("a gate of another kind needs no walk record",
                   ed(M01, "- [ ] M01-G01-sec", "- [x] M01-G01-sec"), "deny")
        self.has("the walk is known by its words", ed(M01, "- [ ] M01-G02 QA", "- [x] M01-G02 QA"), "QA M01")
        repo.write(BOARD, repo.read(BOARD) + "QA M01: PASS - routes\n")
        self.hasnt("with the record it passes", ed(M01, "- [ ] M01-G01", "- [x] M01-G01"), "deny")

        # one look per page
        plan, pages = f"{F}/plan.md", f"{F}/pages.md"
        repo.write(plan, "| MS | State |\n|---|---|\n| M01 | active |\n")
        repo.write(pages, "| page | web | phone | touched by | waits for |\n|---|---|---|---|---|\n"
                          "| /a |  | n/a | M01 | - |\n| /b |  |  | M01 | M02 |\n")

        def close_row():
            return ed(plan, "| M01 | active |", "| M01 | committed |")
        out = close_row()
        self.has("a milestone is not closed with a page unseen", out, "/a")
        self.hasnt("a page that waits for later work holds nothing", out, "/b")
        self.has("nor by deleting its file", sh(f"rm {M01}"), '"deny"')
        repo.replace(pages, "| /a |  |", "| /a | batch 1 |")
        self.hasnt("after the look it closes", close_row(), "deny")

        # release and deployed data
        out = sh("git push origin main:release")
        self.hasnt("a push to the release branch needs the user's word", out, '"deny"')
        self.hasnt("from PowerShell too", sh("git push origin main:release", "PowerShell"), '"deny"')
        self.hasnt("a deploy command of the project", sh("./tools/ship-it.sh all"), '"deny"')
        self.hasnt("a migration of a deployed database",
                 sh("DATABASE_URL=mysql://u:p@db.example.com/x npm run migrate"), '"deny"')
        self.hasnt("a local one is free", sh("DATABASE_URL=mysql://u:p@localhost/x npm run migrate"), "deny")
        self.hasnt("another branch is free", sh("git push origin feat/x"), "deny")
        self.hasnt("main stays held beside the project's branch", sh("git push origin main"), '"deny"')
        self.hasnt("a message that only mentions it", sh("git commit -m 'then git push origin release'"), "deny")
        self.hasnt("reading the script's name", sh("grep ship-it.sh README"), "deny")
        sh("git push origin main:release")  # the permission is for the step refused last
        says("allow", "release", "user: yes, release it", me=G1)
        tx.add({"type": "user", "message": {"content": "yes, release it"}})
        self.hasnt("with the recorded word it passes", sh("git push origin main:release"), "deny")

        # helpers
        helper = {"agent_id": "h1"}
        self.has("a helper does not change the repository", sh("git stash", **helper), '"deny"')
        self.hasnt("it may read it", sh("git stash list && git status && git diff", **helper), "deny")
        other = Repo(self.base, "rv")
        out = sh(f"cd {posix(self.base)} && git -C {other.here} commit -m x", **helper)
        self.hasnt("a throwaway repository is its own", out, "deny")
        self.has("a helper does not release either",
                 sh("git push origin release", "PowerShell", **helper), '"deny"')
        tx.compact()
        out = call("Agent", {"subagent_type": "backend-reviewer", "prompt": "x"}, **helper)
        self.ok(out == "", "a helper is told nothing of the orchestrator's duties", out)
        out = ed("src/a.py", "a", "b", **helper)
        self.ok(out == "", "and writes its files", out)
        read_all()
        tx.read(STEP)

        # small edits by script
        def scr(command, **more):
            return sh(command, **more)
        repo.write("src/one.ts", "a\n")
        repo.write("src/two.ts", "a\n")
        scratch = self.base / "scratch"
        scratch.mkdir()
        SC = posix(scratch)
        out = scr("python - <<'E'\np='src/one.ts'; s=open(p).read()\nopen(p,'w').write(s)\nE")
        self.has("one file changed by an inline script is refused", out, "one.ts")
        self.has("with the way to do it", out, "enforcement.md")
        out = scr(f"cd {here} && python - <<'E'\nR='src/'\ndef wr(p,s): open(p,'w').write(s)\n"
                  "p=R+'one.ts'\nwr(p,'x')\nE", **helper)
        self.has("from an agent, through a helper function too", out, '"deny"')
        self.has("and with node", scr("node -e \"require('fs').writeFileSync('src/two.ts','x')\""), '"deny"')
        (scratch / "f.py").write_text("from pathlib import Path\nf = Path('src/one.ts')\nf.write_text('x')\n",
                                      encoding="utf-8")
        self.has("a script kept in the scratch folder is looked into", scr(f"python {SC}/f.py", **helper), '"deny"')
        self.has("sed in place", scr("sed -i 's/a/b/' src/one.ts"), '"deny"')
        self.has("in a loop", scr("for f in src/one.ts src/two.ts; do sed -i 's/a/b/' $f; done"), "two.ts")
        self.has("a redirect over a file", scr("cat > src/one.ts <<'E'\nx\nE"), '"deny"')
        out = scr(f"python - <<'E'\ns=open('src/one.ts').read()\nopen('{SC}/out.txt','w').write(s)\nprint(s)\nE")
        self.hasnt("reading here and writing to scratch is free", out, "deny")
        self.hasnt("reading is free", scr("python - <<'E'\nprint(open('src/one.ts').read())\nE"), "deny")
        out = scr(f"sed -n 1,5p src/one.ts > {SC}/x; sed -i 's/a/b/' {SC}/x; cat src/one.ts")
        self.hasnt("editing a scratch file is free", out, "deny")
        self.hasnt("naming it is free", scr("grep -n 'sed -i' src/one.ts"), "deny")
        out = scr(f"cd {here.swapcase()} && sed -i 's/a/b/' src/one.ts")
        self.ok(out.count("one.ts") <= 1, "one file is named once, however its folder is written", out)
        repo.write("src/nul.ts", "a\0\n")
        self.hasnt("no editor takes a file with a NUL byte: sed may", scr("sed -i 's/a/b/' src/nul.ts"), "deny")
        out = scr("python - <<'E'\np='src/nul.ts'; s=open(p).read()\nopen(p,'w').write(s)\nE")
        self.hasnt("and so may an inline script", out, "deny")
        out = scr("sed -i 's/a/b/' src/nul.ts src/one.ts")
        self.has("beside a text file it is still refused", out, '"deny"')
        self.has("naming the file that has an editor", out, "one.ts")
        self.hasnt("and not the other", out, "nul.ts")
        (repo.path / "src" / "wide.ts").write_text("a\n", encoding="utf-16")
        self.has("UTF-16 with its mark is text to the editor", scr("sed -i 's/a/b/' src/wide.ts"), '"deny"')
        many = " ".join(f"src/m{i}.ts" for i in range(1, 11))
        for name in many.split():
            repo.write(name, "a\n")
        self.hasnt("ten files are a bulk change", scr(f"sed -i 's/a/b/' {many}"), "deny")
        for path in (repo.path / "src").glob("*.ts"):
            path.unlink()

        # piles and heavy work
        for i in range(1, 5):
            repo.write(f"src/new{i}", f"{i}\n")
        self.has("files piling up are said", ag(), "uncommitted")
        self.hasnt("once while the pile is the same", ag(), "uncommitted")
        for path in (repo.path / "src").glob("new*"):
            path.unlink()
        tx.shell("bgjob0001", "npm run build-all")
        self.has("heavy work beside heavy work is said", sh("npm run build-all"), "Heavy work")
        tx.done("bgjob0001")
        tx.shell("bgjob0002", "npm run build-all")
        self.hasnt("naming heavy work is not running it", sh("sed -i s/a/b/ test/build-all.md"), "Heavy work")
        tx.done("bgjob0002")
        tx.shell("bgjob0003", "npm run build-all")
        out = sh("until grep -q done out/bgjob0003.log; do sleep 3; done; npm run build-all")
        self.hasnt("a command that waits for it first is not beside it", out, "Heavy work")
        self.has("the next one beside it is said", sh("npm run build-all"), "bgjob0003")

        def send(to, text):
            return call("SendMessage", {"to": to, "message": text})
        tx.agent("eeeeeeee1", "pr-reviewer")
        self.hasnt("the pull request reader may read again",
                   send("eeeeeeee1", "Re-review: the fixes are pushed."), "fresh readers")
        tx.done("eeeeeeee1")
        tx.agent("cccccccc1", "frontend-builder")
        self.hasnt("a follow-up to a builder is no review",
                   send("cccccccc1", "The re-review closed your findings. Follow-ups: 1."), "fresh readers")
        tx.agent("dddddddd1", "backend-reviewer")
        self.has("a reader asked to read again is remarked",
                 send("dddddddd1", "Re-review: check the mended part."), "fresh readers")
        tx.done("cccccccc1")
        tx.done("dddddddd1")
        repo.write(f"{F}/milestones/committed/c.md", "c\n")
        out = sh("git commit -m y")
        self.has("a folder that was not cleaned is said at a commit", out, "closed milestones")
        lines = json.loads(out)["hookSpecificOutput"]["additionalContext"].split("\n") if out else []
        self.ok(len(lines) <= 2, "never more than two lines", lines)
        (repo.path / F / "milestones" / "committed" / "c.md").unlink()
        (repo.path / F / "milestones" / "committed").rmdir()

        # safety
        self.ok(says("guard", stdin="not json") == "", "broken input passes")
        out = repo.hook("Agent", "gt-sid", {"prompt": "fix"}, transcript_path="/nowhere")
        self.hasnt("a missing transcript passes", out, "deny")
        with open(tx.path, "ab") as fh:
            fh.write(b'\x00\x01{{{\n"compact_boundary"\n')
        repo.write(".git/orchestration/read/.said-gtsid", "broken\n")
        repo.write(".git/orchestration/read/.scan-gtsid.json", "broken\n")
        self.hasnt("broken files pass without a crash", ag(), "Traceback")
        out = repo.hook("Agent", "nobody", {"subagent_type": "backend-implementer", "prompt": "add a page"})
        self.ok(out == "", "a session without a run notices nothing", out)
        says("bind", "gt2-sid", "ORCH-gt2-0000")
        out = repo.hook("Bash", "gt2-sid", {"command": "git commit -m x"})
        self.ok(out == "", "a second session without a run folder is left alone", out)

        # a session is bound by writing its run's board
        def board_write(sid, **more):
            return repo.hook("Edit", sid, {"file_path": f"{here}/{BOARD}", "old_string": "a",
                                           "new_string": "b"}, **more)
        board_write("new-sid", agent_id="h1")
        self.ok(not (repo.coord / ".sid-newsid").exists(), "a helper's write binds nothing")
        board_write("new-sid")
        bound = (repo.coord / ".sid-newsid")
        self.ok(bound.is_file() and bound.read_text(encoding="utf-8") == G1, "writing the board binds the session")

        # the state in ten lines
        out = says("state", me=G1)
        self.has("state names the milestone", out, "f-M01")
        self.has("and the paused feature", out, "paused: old")
        self.has("and the last refusals", out, "refusals  2")
        self.ok(len(out.strip().splitlines()) <= 10, "in ten lines", out)

        # the stop hook
        def stop(**more):
            return says("stopcheck", stdin=json.dumps(
                {"session_id": "gt-sid", "transcript_path": posix(tx.path), **more}))
        tx.path.write_text('{"type":"user","message":{"content":"hi"}}\n', encoding="utf-8")
        out = stop(agent_id="h1")
        self.ok(out == "", "the stop hook says nothing to a helper", out)
        out = stop()
        self.has("open work of an active feature is named", out, "M01-T01")
        self.hasnt("not that of a paused one", out, "paused work")
        reason = json.loads(out)["reason"] if out else "a\nb\nc"
        self.ok(len(reason.split("\n")) <= 2, "in two lines", reason)
        text = repo.read(BOARD)
        start = text.index("NOW:")
        repo.write(BOARD, text[:start] + "NOW: HOLD, the user said wait" + text[text.index("\n", start):])
        repo.write(".git/orchestration/channel.jsonl", json.dumps(
            {"id": "M1", "epoch": 1, "type": "FYI", "frm": "a", "to": "b", "body": "old news"}) + "\n")
        gone = repo.write(".git/orchestration/.sid-oldsession", "ORCH-gone-x\n")
        os.utime(gone, (978307200, 978307200))
        (repo.coord / "read" / ".housekept").unlink(missing_ok=True)
        says("drain", me=G1)
        stop()
        self.hasnt("a message everybody read leaves the channel",
                   repo.read(".git/orchestration/channel.jsonl"), "old news")
        self.ok(not gone.exists(), "the binding of a gone session is removed")
        self.ok((repo.coord / ".sid-gtsid").is_file(), "a live binding stays")
        out = stop()
        self.ok(out == "", "a held run stops freely", out)
        self.finish()


if __name__ == "__main__":
    unittest.main()
