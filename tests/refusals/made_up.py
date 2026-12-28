"""Made-up sessions, one for every refusal and remark of the old hooks. Each gives (name, what was said)."""

import json
import os
import re

from hooks import posix

BRIEF = "BUSINESS BRIEF BB-01 - pay today\nEXAMPLE 1   : a clinic pays\nDECISION    : A - BECAUSE they can"
ALL = "backend database frontend security scalability P1-shop P2-school P3-factory"


def bash(s, command, tool="Bash", **more):
    return s.hook(tool, {"command": command}, **more)


def agent(s, kind="backend-implementer", prompt=None, **more):
    prompt = prompt or f"MODE: DETAILED. {s.repo.here}/src fix the red test. Return files."
    return s.hook("Agent", {"subagent_type": kind, "description": "d", "prompt": prompt}, **more)


def edit(s, what, old, new, **more):
    return s.hook("Edit", {"file_path": posix(s.path(what)), "old_string": old, "new_string": new}, **more)


def releases(s):
    yield "push to the release branch", bash(s, "git push origin main:release")
    yield "push from PowerShell", bash(s, "git push origin main:release", "PowerShell")
    yield "release command of the project", bash(s, "./tools/ship-it.sh all")
    yield "migration of a deployed database", bash(
        s, "DATABASE_URL=mysql://u:p@db.example.com/x npm run migrate")
    yield "a local database is free", bash(s, "DATABASE_URL=mysql://u:p@localhost/x npm run migrate")
    s.command("allow", "release", "user: yes, release it")
    yield "with the recorded word it passes", bash(s, "git push origin main:release")


def waves(s):
    git = s.repo.git
    git("checkout", "-q", "-b", "feat/pay")
    s.repo.write("src/a.py", "b\n")
    git("commit", "-qam", "work")

    def pr(command="gh pr create --fill"):
        return bash(s, command, sid="other")

    yield "pull request without a ledger", pr()
    s.command("rounds", "init", "f", "--branch", "feat/pay")
    yield "pull request without a wave", pr()
    yield "merge by number", pr("gh pr merge 12")
    s.command("rounds", "record", "f", "--clean", "--readers", ALL)
    yield "after a green wave", pr()
    s.repo.write("src/a.py", "c\n")
    git("commit", "-qam", "later")
    yield "a later code change", pr()
    s.repo.replace(s.where("ledger"), "Waiver: none", "Waiver: none\nUnit: one = src/a.py")
    s.repo.write("orphan.py", "1\n")
    git("add", "orphan.py")
    git("commit", "-qm", "orphan")
    s.command("rounds", "record", "f", "--unit", "one", "--clean", "--readers", ALL)
    yield "a changed file in no unit", pr()
    git("rm", "-q", "orphan.py")
    git("commit", "-qm", "no orphan")
    s.break_ledger()
    yield "a ledger that cannot be read", pr()


def owed_at_stop(s):
    s.command("rounds", "init", "f", "--branch", "main")
    os.remove(s.path("milestone"))
    s.write("plan", "| M01 | committed | 1a2b3c4..5d6e7f8 |\n")
    s.tx.add({"type": "user", "message": {"content": "hi"}})
    yield "stop with a review owed", s.stop()


def after_a_reset(s):
    s.tx.compact()
    yield "agent after a reset", agent(s)
    yield "write after a reset", edit(s, "milestone", "a", "b") + s.hook(
        "Edit", {"file_path": f"{s.repo.here}/src/a.py", "old_string": "a", "new_string": "b"})
    yield "commit after a reset", bash(s, "git commit -am x", "PowerShell")
    for what in ("resume", "board", "milestone"):
        s.tx.read(s.path(what))
    yield "after the reads", agent(s)


def step_file(s):
    s.repo.replace(s.where("board"), "NOW: building", "NOW: \u00a79 walk \u2192 05-stages/step-9-validate.md")
    yield "costly act before the step file", agent(s)
    yield "plain act before the step file", bash(s, "git commit -m x")
    s.tx.read(s.path("step"))
    yield "after the step file is read", agent(s)


def closing(s):
    yield "batch check ticked without its record", edit(s, "milestone", "- [ ] M01-CHECK", "- [x] M01-CHECK")
    yield "walk ticked without its record", edit(s, "milestone", "- [ ] M01-G01", "- [x] M01-G01")
    s.command("rounds", "init", "f", "--branch", "main")
    s.write("plan", "| MS | State |\n|---|---|\n| M01 | active |\n")
    yield "no pages file is remarked", edit(s, "plan", "| M01 | active |", "| M01 | committed |")
    s.write("pages", "| page | web | phone | touched by | waits for |\n|---|---|---|---|---|\n"
                     "| /a |  | n/a | M01 | - |\n")
    yield "review gate ticked while a look is owed", edit(s, "milestone", "- [ ] M01-G02", "- [x] M01-G02")
    yield "plan row committed with a page unseen", edit(s, "plan", "| M01 | active |", "| M01 | committed |")
    yield "milestone file removed with a page unseen", bash(s, f"rm {s.where('milestone')}")


def helpers(s):
    yield "helper stashes", bash(s, "git stash", agent_id="h1")
    yield "helper reads the repository", bash(s, "git stash list && git status", agent_id="h1")
    yield "helper releases", bash(s, "git push origin release", "PowerShell", agent_id="h1")


def scripts(s):
    s.repo.write("src/one.ts", "a\n")
    s.repo.commit("one")
    yield "one file changed by script", bash(s, "sed -i 's/a/b/' src/one.ts")
    yield "by an inline program", bash(s, "node -e \"require('fs').writeFileSync('src/one.ts','x')\"")


def limits_on_agents(s):
    s.tx.agent("bbbbbbbb1", "backend-implementer")
    yield "a second writer at a limit of one", agent(s)
    s.tx.agent("bbbbbbbb2", "backend-reviewer")
    yield "at the limit of agents", agent(s, "backend-reviewer")


def builder_without_brief(s):
    yield "builder without a brief", agent(
        s, prompt=f"MODE: DETAILED {s.repo.here}/src add a button that exports. Return files.")
    yield "brief without example and reason", agent(s, "builder", "BUSINESS BRIEF BB-01 - pay today")
    yield "brief card", agent(s, "builder", BRIEF)


def remarks(s):
    s.tx.agent("aaaaaaaa1", "backend-reviewer")
    s.tx.done("aaaaaaaa1")
    yield "report not recorded", agent(s)
    yield "brief with missing blocks", agent(s, "frontend-builder", "fix it")
    for i in range(5):
        s.repo.write(f"src/new{i}", "x\n")
    yield "uncommitted files piling up", agent(s)
    s.tx.shell("bgjob0001", "npm run build-all")
    yield "heavy work beside heavy work", bash(s, "npm run build-all")
    s.tx.agent("dddddddd1", "backend-reviewer")
    yield "a reader asked to read again", s.hook(
        "SendMessage", {"to": "dddddddd1", "message": "Re-review: check the mended part."})
    s.write("closed", "c\n")
    yield "folder not cleaned", bash(s, "git commit -m y")


def overlap(s):
    peer = re.search(r"(?m)^ORCH-peer-\d+", s.command("init", "peer")).group(0)
    mine, s.run = s.run, peer
    s.command("heartbeat", "beat")
    s.command("register", "--orch", peer, "--files", "src/**")
    s.run = mine
    yield "a file another session declared", s.hook(
        "Edit", {"file_path": f"{s.repo.here}/src/a.py", "old_string": "a", "new_string": "b"})


def stops(s):
    s.tx.add({"type": "user", "message": {"content": "hi"}})
    yield "stop with open work", s.stop()
    yield "stop of a helper", s.stop(agent_id="h1")
    said = ""
    for _ in range(8):
        said = s.stop()
        if "standing down" in said:
            break
    yield "stop at the ceiling", said
    yield "stop of an unbound session", s.stop(sid="unbound-session")
    s.repo.replace(s.where("board"), "NOW: building", "NOW: HOLD, the user said wait")
    yield "stop while the run is held", s.stop()


def broken_input(s):
    yield "input that is not JSON", s.command("guard", stdin="not json", me=False)
    yield "a session without a run", agent(s, sid="nobody")


ALL_SESSIONS = (releases, waves, owed_at_stop, after_a_reset, step_file, closing, helpers, scripts,
                limits_on_agents, builder_without_brief, remarks, overlap, stops, broken_input)


def said(output: str) -> dict:
    """What a hook's output amounts to: its decision and its words."""
    decision, words = "", []
    for line in output.splitlines():
        try:
            data = json.loads(line)
        except ValueError:
            continue
        inner = data.get("hookSpecificOutput") or {}
        if inner.get("permissionDecision") or data.get("decision"):
            decision = inner.get("permissionDecision") or data["decision"]
            words.append(inner.get("permissionDecisionReason") or data.get("reason") or "")
        words += [t for t in (inner.get("additionalContext"), data.get("systemMessage")) if t]
    return {"decision": decision, "words": "\n".join(words)}
