"""The user is shown the brief of every decision (section 17b of the old suite)."""

import unittest

from harness import FOLDER, Case, Repo, posix

BRIEF = ("MODE\n\nBUSINESS BRIEF BB-01 - pay today\nEXAMPLE 1   : a clinic pays\nCODE SAYS   : one table\n"
         "DECISION    : A - BECAUSE they can\nMODE      build it\n\nblock four")


class Briefs(Case):
    def test_brief_cards(self):
        repo = Repo(self.base, "repo")
        run = repo.init("alpha")
        repo.says("bind", "brief-sid", run, me=run)
        kept = self.base / "BRIEFS.md"
        kept.write_text("## BB-01 - old\nEXAMPLE 1   : a clinic\nDECISION    : A - BECAUSE short\n",
                        encoding="utf-8")

        def g(tool, call, sid="brief-sid", **more):
            return repo.hook(tool, sid, call, **more)

        def message(text):
            return g("SendMessage", {"to": "x", "message": text})

        def edit(old, new, path=kept):
            return g("Edit", {"file_path": posix(path), "old_string": old, "new_string": new})

        out = g("Agent", {"subagent_type": "builder", "prompt": "BUSINESS BRIEF BB-01 - pay today"})
        self.has("a brief without example and reason is refused", out, '"deny"')
        out = g("Agent", {"subagent_type": "builder", "prompt": BRIEF})
        self.has("the brief is shown to the user", out, "systemMessage")
        self.has("as a card with its example", out, "Example: a clinic pays")
        self.has("and its reason", out, "Why: they can")
        self.hasnt("without the working lines", out, "one table")
        self.hasnt("and nothing after it", out, "block four")
        self.hasnt("the agent starts", out, "deny")
        self.hasnt("the same brief is not shown twice", message(BRIEF), "systemMessage")
        self.has("a decision in an answer to an agent is shown",
                 message("BUSINESS BRIEF BB-02: yes. Example: a shop. Because it is quick."), "BB-02")
        out = message("Yes.\n<brief>\nBUSINESS BRIEF BB-04 - tagged\n\nEXAMPLE     : a bakery\n"
                      "BECAUSE     : it is quicker\n</brief>\nWHO & WHEN  : not part of it")
        self.has("a tagged brief is read to its end tag", out, "Why: it is quicker")
        self.hasnt("and not beyond it", out, "not part of it")
        self.hasnt("a plain message shows nothing", message("go on"), "systemMessage")

        out = edit("## BB-01 - old", "## BB-03 - new\nEXAMPLE 1   : a school\nDECISION    : B - BECAUSE\n\n## BB-01 - old")
        self.has("a new kept brief is shown", out, "a school")
        self.hasnt("without the ones that stand there already", out, "a clinic")
        out = edit("BECAUSE short", "BECAUSE it is safer")
        self.has("one changed line shows the brief again", out, "a clinic")
        self.has("with the change", out, "it is safer")
        self.hasnt("an unchanged kept brief is not", edit("## BB-01 - old", "## BB-01 - old"), "systemMessage")

        # the new home of a kept brief: one file each
        one = repo.path / FOLDER / "work" / "briefs" / "2026-01-02-price.md"
        out = g("Write", {"file_path": posix(one), "content":
                          "BUSINESS BRIEF BB-11 - new price\nEXAMPLE : a repair shop\nBECAUSE : busy\n"})
        self.has("a brief kept in its own file is shown", out, "a repair shop")
        out = g("Write", {"file_path": posix(one), "content": "BUSINESS BRIEF BB-12 - no reason\n"})
        self.has("and refused without example and reason", out, '"deny"')

        out = g("Agent", {"subagent_type": "builder", "prompt": "fix the red test"})
        self.hasnt("a fix is never refused", out, "deny")
        self.hasnt("and brings no reminder", out, "BRIEF")
        self.hasnt("a lookup brings none", g("Agent", {"subagent_type": "Explore", "prompt": "find it"}), "BRIEF")
        self.hasnt("a session that is not orchestrating is left alone",
                   g("Agent", {"prompt": "BUSINESS BRIEF BB-09"}, sid="other-sid"), "BB-09")
        self.hasnt("an agent's own messages are left alone",
                   g("SendMessage", {"to": "main", "message": "BUSINESS BRIEF BB-09"}, agent_id="a1"), "BB-09")
        self.hasnt("other tools are left alone", g("Bash", {"command": "ls"}), "deny")
        self.finish()


if __name__ == "__main__":
    unittest.main()
