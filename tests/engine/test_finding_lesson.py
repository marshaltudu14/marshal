"""A finding does not close without saying what it taught."""

import unittest

from harness import FOLDER, Case, Repo, Transcript, posix

F = f"{FOLDER}/work/f"


class Finding(Case):
    def test_a_finding_needs_its_lesson_line_to_close(self):
        repo = Repo(self.base, "fl", {f"{FOLDER}/project.md": "Base branch: main\n"})
        tx = Transcript(repo.path / ".git" / "t.jsonl")
        run = repo.init("fl")
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "# BOARD\nNOW: building\n| f | active |\n")
        repo.says("bind", "sid", run, me=run)
        head = "kind: finding\nscope: feature\nseverity: high\n"
        secret = f"{FOLDER}/private/findings/f/2001-01-01-leak.md"
        public = f"{F}/reviews/2001-01-01-slow.md"
        for name in (public, secret):
            repo.write(name, head + "\n# it is wrong\n")
        repo.write(f"{FOLDER}/work/lessons/a-real-one.md", "# a\n")

        def close(name, more=""):
            return repo.hook("Edit", "sid", {"file_path": f"{repo.here}/{name}", "old_string": "severity: high\n",
                                             "new_string": f"severity: high\nstate: done\n{more}"},
                             transcript_path=posix(tx.path))

        for name in (public, secret):
            self.has("no line, no closing", close(name), '"deny"')
        self.has("what to write is said", close(public), "lesson: none, <why>")
        self.has("none needs its reason", close(public, "lesson: none\n"), '"deny"')
        self.has("a named lesson must be there", close(public, "lesson: gone.md\n"), '"deny"')
        self.hasnt("one that is there", close(public, "lesson: a-real-one.md\n"), '"deny"')
        self.hasnt("by its path too", close(secret, "lesson: work/lessons/a-real-one.md\n"), '"deny"')
        self.hasnt("or none with a reason", close(public, "lesson: none, a typing slip\n"), '"deny"')
        self.has("a finding born closed is held too",
                 repo.hook("Write", "sid", {"file_path": f"{repo.here}/{F}/reviews/2001-01-02-new.md",
                                            "content": "kind: finding\nstate: done\n\n# x\n"}), '"deny"')
        repo.says("allow", "close", "close it, I have no time", me=run)
        tx.add({"type": "user", "message": {"content": "close it, I have no time"}})
        self.hasnt("the user's word lets one through", close(public), '"deny"')
        self.finish()


if __name__ == "__main__":
    unittest.main()
