"""A hook lesson refuses in a run, lets its passing examples through, and never refuses reading,
`orch allow` or the mending of a lesson."""

import json
import unittest

import hooks  # noqa: F401  it puts the engine's harness on the path
from harness import FOLDER, Case, Repo, Transcript, posix

LESSONS = f"{FOLDER}/work/lessons"
HEAD = "held: hook\napplies: src/db/**\nfrom: pay\nuntil: always\n"
PUSH = (f"# Push rewrites the database\n{HEAD}refuse-command: drizzle-kit push\n"
        "refused: pnpm drizzle-kit push\npasses: pnpm db:migrate\n\nWrite a migration instead.\n")
DROP = (f"# A dropped table loses data\n{HEAD}refuse-write: migrations/*.sql :: DROP TABLE\n"
        "refused: db/migrations/1.sql :: DROP TABLE a;\npasses: db/migrations/1.sql :: ALTER TABLE a;\n\n"
        "Rename it and remove it a release later.\n")


class Refusal(Case):
    def project(self):
        repo = Repo(self.base, "lr", {f"{FOLDER}/project.md": "Base branch: main\n", "src/db/q.py": "a\n",
                                      "migrations/1.sql": "ALTER TABLE a;\n"})
        self.tx = Transcript(repo.path / ".git" / "t.jsonl")
        run = repo.init("lr")
        repo.write(f"{FOLDER}/private/runs/{run}/board.md", "# BOARD\nNOW: building\n")
        repo.says("bind", "sid", run, me=run)
        repo.write(f"{LESSONS}/push.md", PUSH)
        repo.write(f"{LESSONS}/drop.md", DROP)
        return repo, run

    def call(self, repo, tool, call, sid="sid", **more):
        return repo.hook(tool, sid, call, transcript_path=posix(self.tx.path), **more)

    def sh(self, repo, command, **more):
        return self.call(repo, "Bash", {"command": command}, **more)

    def test_commands(self):
        repo, run = self.project()
        out = self.sh(repo, "pnpm drizzle-kit   push")
        self.has("refused", out, '"deny"')
        self.has("with the rule", out, "Write a migration instead.")
        self.has("and where the way out stands", out, "sop-11-lessons.md")
        self.has("an agent is held too", self.sh(repo, "cd src && drizzle-kit push", agent_id="a1"), '"deny"')
        self.has("from PowerShell", self.call(repo, "PowerShell", {"command": "drizzle-kit push"}), '"deny"')
        for command in ("pnpm db:migrate", "grep -rn drizzle-kit push docs", "cat drizzle-kit push",
                        "git log --grep drizzle-kit push", "git commit -m 'never drizzle-kit push'",
                        'orch allow lesson "go on with drizzle-kit push"'):
            self.hasnt(f"passes: {command}", self.sh(repo, command), "deny")
        self.hasnt("outside a run nothing is said", self.sh(repo, "drizzle-kit push", sid="other"), "deny")
        repo.says("allow", "lesson", "yes push it this once", me=run)
        self.tx.add({"type": "user", "message": {"content": "yes push it this once"}})
        self.hasnt("the user's word lets one through", self.sh(repo, "drizzle-kit push"), "deny")
        self.has("and only one", self.sh(repo, "drizzle-kit push"), '"deny"')
        self.finish()

    def test_writes(self):
        repo, _ = self.project()
        path = f"{repo.here}/migrations/1.sql"
        out = self.call(repo, "Edit", {"file_path": path, "old_string": "ALTER TABLE a;",
                                       "new_string": "DROP TABLE a;"})
        self.has("an edit that brings it in", out, '"deny"')
        self.has("a new file", self.call(repo, "Write", {"file_path": f"{repo.here}/migrations/2.sql",
                                                         "content": "DROP TABLE b;\r\n"}), '"deny"')
        self.hasnt("other paths", self.call(repo, "Write", {"file_path": f"{repo.here}/notes.sql",
                                                            "content": "DROP TABLE b;"}), '"deny"')
        repo.write("migrations/1.sql", "DROP TABLE a;\n")
        self.hasnt("what is there already is no new act", self.call(repo, "Edit", {
            "file_path": path, "old_string": "a;", "new_string": "a; -- old"}), '"deny"')
        self.hasnt("a lesson can always be mended", self.call(repo, "Write", {
            "file_path": f"{repo.here}/{LESSONS}/drop.md", "content": DROP}), '"deny"')
        self.finish()

    def test_a_rule_that_fails_its_examples_or_a_file_that_cannot_be_read_lets_through_and_says_so(self):
        repo, _ = self.project()
        repo.write(f"{LESSONS}/push.md", PUSH.replace("passes: pnpm db:migrate", "passes: drizzle-kit push"))
        out = self.sh(repo, "drizzle-kit push")
        self.hasnt("not applied", out, '"deny"')
        self.has("and said", out, "push.md")
        (repo.path / LESSONS / "drop.md").write_bytes(b"\xff\xfe\x00")
        out = self.sh(repo, "ls")
        self.has("an unreadable lesson is said", out, "drop.md")
        self.hasnt("once", self.sh(repo, "ls"), "drop.md")
        self.finish()

    def test_the_rule_is_given_once_at_an_agents_first_edit(self):
        repo, _ = self.project()
        edit = {"file_path": f"{repo.here}/src/db/q.py", "old_string": "a", "new_string": "b"}
        out = self.call(repo, "Edit", edit, agent_id="a1")
        self.has("the rule comes with the edit", out, "Write a migration instead.")
        self.has("each matching one", out, "Rename it and remove it")
        self.hasnt("once", self.call(repo, "Edit", edit, agent_id="a1"), "Write a migration")
        self.has("another agent gets it too", self.call(repo, "Edit", edit, agent_id="a2"), "Write a migration")
        for line in out.splitlines():
            self.ok(len(json.loads(line)["hookSpecificOutput"]["additionalContext"].encode()) <= 2300,
                    "bounded", len(line))
        self.finish()


if __name__ == "__main__":
    unittest.main()
