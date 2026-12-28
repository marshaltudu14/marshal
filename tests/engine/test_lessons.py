"""`orch lesson new | check | for`: the files under work/lessons and private/lessons."""

import unittest

from harness import FOLDER, Case, Repo

import layout
import lesson_files

LESSONS = f"{FOLDER}/work/lessons"


def lesson(held="text", applies="src/db/**", origin="pay", extra="no-check: it is a judgement",
           rule="Name the workspace in every read.", title="A read crosses workspaces"):
    return (f"# {title}\nheld: {held}\napplies: {applies}\nfrom: {origin}\nuntil: rows carry no owner\n"
            f"{extra}\n\n{rule}\n")


HOOK = lesson("hook", extra="refuse-command: drizzle-kit push\nrefused: pnpm drizzle-kit push\n"
                            "passes: pnpm db:migrate", title="Push rewrites the database",
              rule="Write a migration instead.")


class Lessons(Case):
    def project(self):
        return Repo(self.base, "ls", {f"{FOLDER}/project.md": "Base branch: main\n", "src/db/q.py": "1\n",
                                      "tests/guard_q.py": "1\n"})

    def check(self, repo, text, name="one"):
        repo.write(f"{LESSONS}/{name}.md", text)
        return repo.orch("lesson", "check")

    def test_good_lessons_pass(self):
        repo = self.project()
        repo.write(f"{LESSONS}/hook.md", HOOK)
        repo.write(f"{LESSONS}/guard.md", lesson("guard tests/guard_q.py", extra=""))
        code, out = self.check(repo, lesson())
        self.ok(code == 0, "nothing to mend", out)
        self.has("lessons on equal paths are named, to be merged if the fault is one", out, "same paths")
        self.finish()

    def test_what_is_broken_is_named(self):
        repo = self.project()
        for label, text, part in (
                ("no way of holding", lesson("often"), "held:"),
                ("a guard that is not there", lesson("guard tests/gone.py", extra=""), "tests/gone.py"),
                ("paths that match nothing", lesson(applies="lib/**"), "matches no file"),
                ("no paths", lesson(applies="<path patterns>"), "applies:"),
                ("a text without its reason", lesson(extra=""), "no-check:"),
                ("a hook without a rule", lesson("hook", extra=""), "refuse-command:"),
                ("no passing example", HOOK.replace("passes: pnpm db:migrate\n", ""), "passes:"),
                ("an example that is not refused", HOOK.replace("refused: pnpm drizzle-kit push",
                                                                "refused: pnpm push"), "is not refused"),
                ("a passing example that is refused", HOOK.replace("passes: pnpm db:migrate",
                                                                   "passes: npx drizzle-kit push"), "is refused"),
                ("too large", lesson(rule="x" * 1100), "1024"),
                ("nothing said", lesson(rule=""), "no rule"),
                ("no feature", lesson(origin="<feature>"), "from:")):
            code, out = self.check(repo, text)
            self.ok(code == 1, f"{label}: fails", out)
            self.has(label, out, part)
        self.finish()

    def test_lessons_cannot_contradict_each_other(self):
        repo = self.project()
        repo.write(f"{LESSONS}/hook.md", HOOK)
        other = HOOK.replace("refuse-command: drizzle-kit push", "refuse-command: db:migrate").replace(
            "refused: pnpm drizzle-kit push", "refused: pnpm db:migrate").replace(
            "passes: pnpm db:migrate", "passes: ls")
        code, out = self.check(repo, other, "two")
        self.ok(code == 1, "one refuses what the other lets pass", out)
        self.has("both are named", out, "hook.md")
        self.has("both are named, the other too", out, "two.md")
        self.finish()

    def test_too_many_open_texts(self):
        repo = self.project()
        for n in range(41):
            repo.write(f"{LESSONS}/t{n}.md", lesson())
        code, out = repo.orch("lesson", "check")
        self.ok(code == 1, "over forty", code)
        self.has("the limit is said", out, "at most 40")
        self.finish()

    def test_for_gives_the_matching_rules_and_never_a_readers_own_feature(self):
        repo = self.project()
        repo.write(f"{LESSONS}/text.md", lesson())
        repo.write(f"{LESSONS}/hook.md", HOOK)
        repo.write(f"{LESSONS}/guard.md", lesson("guard tests/guard_q.py", extra="", rule="Guarded."))
        repo.write(f"{FOLDER}/private/lessons/sec.md", lesson(rule="Private rule.", origin="auth"))
        out = repo.says("lesson", "for", "src\\db\\q.py")
        self.has("a text lesson, by a Windows path", out, "Name the workspace")
        self.has("a hook rule", out, "drizzle-kit push")
        self.has("a private one", out, "Private rule.")
        self.hasnt("a guarded one speaks for itself", out, "Guarded.")
        self.hasnt("other paths get nothing", repo.says("lesson", "for", "web/a.ts"), "Name the workspace")
        out = repo.says("lesson", "for", "src/db/q.py", "--reading", "pay")
        self.hasnt("a reader never gets what its feature taught", out, "Name the workspace")
        self.has("but the others", out, "Private rule.")
        for n in range(9):
            repo.write(f"{LESSONS}/big{n}.md", lesson(rule=f"{n} " + "y" * 600))
        out = repo.says("lesson", "for", "src/db/q.py")
        self.ok(len(out.encode("utf-8")) <= 2100, "at most 2 KB", len(out))
        self.has("what does not fit is counted", out, "more open in")
        self.finish()

    def test_new_shows_the_neighbours_first(self):
        repo = self.project()
        code, out = repo.orch("lesson", "new", "A read crosses workspaces", "--applies", "src/db/**",
                              "--from", "pay")
        self.ok(code == 0, "written", out)
        made = f"{LESSONS}/a-read-crosses-workspaces.md"
        self.has("with its name", out, "a-read-crosses-workspaces.md")
        self.has("and its paths", repo.read(made), "applies: src/db/**")
        self.ok(repo.orch("lesson", "check")[0] == 1, "an unfilled lesson does not pass")
        code, out = repo.orch("lesson", "new", "Another fault", "--applies", "src/db/q.py")
        self.ok(code == 1, "nothing is written beside a neighbour", out)
        self.has("which is named", out, "a-read-crosses-workspaces.md")
        code, out = repo.orch("lesson", "new", "Another fault", "--applies", "src/db/q.py", "--separate",
                              "--private")
        self.ok(code == 0 and (repo.path / f"{FOLDER}/private/lessons/another-fault.md").is_file(),
                "a different fault gets its own, kept private", out)
        self.finish()

    def test_an_unreadable_file_is_said(self):
        repo = self.project()
        (repo.path / LESSONS).mkdir(parents=True)
        (repo.path / LESSONS / "bad.md").write_bytes(b"\xff\xfe\x00")
        code, out = repo.orch("lesson", "check")
        self.ok(code == 1, "it fails", out)
        self.has("by name", out, "bad.md")
        self.finish()

    def test_lessons_are_no_feature(self):
        repo = self.project()
        repo.write(f"{LESSONS}/one.md", lesson())
        self.assertEqual([], layout.all_features(repo.path))

    def test_patterns(self):
        yes = (("src/db/**", "src/db/a/b.py"), ("*.sql", "x/y/z.sql"), ("src/db/", "src/db/q.py"),
               ("**/q.py", "q.py"), ("src\\db\\*.py", "Src/DB/Q.py"))
        no = (("src/db/*", "src/dbx/q.py"), ("*.sql", "a.sqlx"), ("db", "src/adb/q.py"))
        for pattern, path in yes:
            self.assertTrue(lesson_files.matches([pattern], path), (pattern, path))
        for pattern, path in no:
            self.assertFalse(lesson_files.matches([pattern], path), (pattern, path))


if __name__ == "__main__":
    unittest.main()
