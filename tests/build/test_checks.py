"""Each check of tests/check.py, fed a small made-up tree that it must pass, then break."""

import json
import shutil
import subprocess
import sys
import unittest

from fixture import REPO, make_package, write

import build

sys.path.insert(0, str(REPO / "tests"))

from checks import (NotThere, generated, manifests, neutral, new_folder, nothing_lost,  # noqa: E402
                    private, slices, team_table_matches, text)

KIND = {
    "$schema": "x", "id": "toy", "title": "Toy thing", "team": [], "applies": "s",
    "signs": [{"file": "*.toy"}], "checked": [], "readers": [], "proofs": [],
    "surfaces": [], "fallsAway": [], "questions": [], "standards": [],
}


def tree(case):
    root = make_package(case)
    shutil.copytree(REPO / "schema", root / "schema")
    write(root, "src/domains/toy/domain.json", json.dumps(KIND))
    write(root, "src/core/limits.json", (REPO / "src/core/limits.json").read_text(encoding="utf-8"))
    build.build(root)
    return root


class ManifestsTest(unittest.TestCase):
    def test_passes_a_good_tree(self):
        self.assertEqual([], manifests.run(tree(self)))

    def test_passes_a_kind_with_a_surface_of_its_own(self):
        root = tree(self)
        surface = {"id": "kiosk", "label": "Kiosk", "walk": "At the kiosk."}
        write(root, "src/domains/toy/domain.json", json.dumps(dict(KIND, surfaces=[surface])))
        self.assertEqual([], manifests.run(root))

    def test_finds_a_wrong_shape_a_wrong_id_and_a_missing_name(self):
        root = tree(self)
        write(root, "src/domains/toy/domain.json", json.dumps(dict(
            KIND, id="other", fallsAway=[{"what": "A walk"}], surfaces=[{"id": "Ki osk"}],
            extra=1)))
        write(root, "name.json", '{"package": "demo"}')
        found = "\n".join(manifests.run(root))
        for word in ("fallsAway[0]: why is missing", "surfaces[0]: label is missing",
                     "'Ki osk' does not match", "extra is not a known field", "folder", "name.json"):
            self.assertIn(word, found)


class NeutralTest(unittest.TestCase):
    def test_passes_neutral_words(self):
        self.assertEqual([], neutral.run(tree(self)))

    def test_names_the_file_that_uses_a_tool_or_a_kind(self):
        root = tree(self)
        write(root, "src/core/05-stages/first.md", "Call SendMessage.\n")
        write(root, "src/agents/maker.md", "For a Toy Thing only.\n")
        found = "\n".join(neutral.run(root))
        self.assertIn("first.md", found)
        self.assertIn("maker.md", found)

    def test_a_tree_without_the_router_is_not_there_yet(self):
        root = tree(self)
        (root / "src/core/router.md").unlink()
        with self.assertRaises(NotThere):
            neutral.run(root)


class NeutralRolesTest(unittest.TestCase):
    def test_the_core_and_the_engine_name_no_role(self):
        root = tree(self)
        write(root, "src/domains/toy/roles/toy-maker.md", "---\nname: toy-maker\n---\n")
        write(root, "src/core/05-stages/first.md", "Send `toy-maker` now.\n")
        write(root, "src/engine/x.py", 'WHO = "toy-maker"\n')
        found = "\n".join(neutral.run(root))
        self.assertIn("first.md", found)
        self.assertIn("x.py", found)


class TeamTableTest(unittest.TestCase):
    def test_passes_the_built_table_and_fails_a_hand_change(self):
        root = tree(self)
        self.assertEqual([], team_table_matches.run(root))
        readme = (root / "README.md").read_text(encoding="utf-8")
        write(root, "README.md", readme.replace("maker", "builder"))
        self.assertTrue(team_table_matches.run(root))


class GeneratedTest(unittest.TestCase):
    def test_passes_a_fresh_build(self):
        self.assertEqual([], generated.run(tree(self)))

    def test_fails_a_hand_edit_of_the_output(self):
        root = tree(self)
        write(root, "dist/claude-code/core/router.md", "changed\n")
        self.assertIn("dist/claude-code/core/router.md", "\n".join(generated.run(root)))

    def test_checking_changes_nothing_in_the_tree(self):
        root = tree(self)
        write(root, "dist/claude-code/core/router.md", "changed\n")
        generated.run(root)
        self.assertEqual("changed\n", (root / "dist/claude-code/core/router.md").read_text())

    def test_fails_a_name_typed_by_hand(self):
        root = tree(self)
        write(root, "src/domains/toy/note.md", "Run demo now.\n")
        build.build(root)
        self.assertIn("note.md", "\n".join(generated.run(root)))

    def test_a_missing_part_is_not_a_pass(self):
        root = tree(self)
        (root / "src/engine/launch").unlink()
        build.build(root)
        with self.assertRaises(NotThere):
            generated.run(root)


class NewFolderTest(unittest.TestCase):
    def test_a_made_up_kind_and_tool_build_with_no_other_change(self):
        self.assertEqual([], new_folder.run(tree(self)))

    def test_one_of_the_made_up_kinds_has_a_surface_of_its_own(self):
        kinds = new_folder.made_up_kinds()
        self.assertEqual([[], [new_folder.SURFACE]], [kind["surfaces"] for kind in kinds])


class TextTest(unittest.TestCase):
    def test_passes_a_sound_tree(self):
        self.assertEqual([], text.run(tree(self)))

    def test_a_templates_links_are_left_to_the_place_its_copy_is_written(self):
        root = tree(self)
        write(root, "src/core/05-stages/first.md", "Copy `a.template.md`.\n")
        write(root, "src/core/05-stages/a.template.md", "[later](beside-the-copy.md)\n")
        self.assertEqual([], text.run(root))

    def test_finds_a_broken_link_an_unreached_step_and_a_long_file(self):
        root = tree(self)
        write(root, "docs/a.md", "[gone](nowhere.md) [web](https://example.com/x.md)\n")
        write(root, "src/core/05-stages/lost.md", "# Lost\n")
        write(root, "src/core/05-stages/first.md", "word " * 1600)
        found = "\n".join(text.run(root))
        self.assertIn("nowhere.md", found)
        self.assertIn("lost.md", found)
        self.assertIn("first.md", found)
        self.assertNotIn("example.com", found)


class BuiltSkillTest(unittest.TestCase):
    SKILL = "dist/claude-code/skills/demo/SKILL.md"

    def test_the_built_skill_has_its_own_limit_above_the_routers(self):
        root = tree(self)
        write(root, self.SKILL, "x" * 11500)
        self.assertEqual([], text.run(root))
        write(root, self.SKILL, "x" * 11501)
        self.assertIn("SKILL.md: 11501 bytes", "\n".join(text.run(root)))


class PrivateTest(unittest.TestCase):
    def test_passes_a_clean_tree(self):
        self.assertEqual([], private.run(tree(self)))

    def test_finds_an_email_a_user_folder_and_a_key(self):
        root = tree(self)
        # Put together here so that this file does not trip the check itself.
        write(root, "docs/a.md", "someone" + "@" + "mail.example-corp.com\n")
        write(root, "docs/b.md", "C:" + "\\Users\\" + "somebody\\x\n")
        write(root, "docs/c.md", "AK" + "IA" + "A" * 16 + "\n")
        found = "\n".join(private.run(root))
        for name in ("docs/a.md:1", "docs/b.md:1", "docs/c.md:1"):
            self.assertIn(name, found)
        self.assertNotIn("somebody", found)


class NothingLostTest(unittest.TestCase):
    MAP = (
        "## The rules that must hold\n\n| # | Rule | Carried by | Refused by the hook |\n|---|---|---|---|\n"
        "| 1 | First | `05-stages/first.md` | Nothing |\n\n## Every file of today\n\n"
        "| Today | Beside moving |\n|---|---|\n| `05-stages/first.md` | |\n\n"
        "## Every agent of today\n\n| Agent | Stage |\n|---|---|\n| `maker` | develop |\n"
    )

    def make(self):
        root = tree(self)
        write(root, "docs/map.md", self.MAP)
        write(root, "tests/checks/today.txt", "05-stages/first.md\n")
        return root

    def test_passes_when_every_row_is_there(self):
        self.assertEqual([], nothing_lost.run(self.make()))

    def test_finds_a_lost_carrier_a_lost_row_and_a_lost_agent(self):
        root = self.make()
        (root / "src/core/05-stages/first.md").unlink()
        (root / "src/agents/maker.md").unlink()
        write(root, "tests/checks/today.txt", "05-stages/first.md\n05-stages/second.md\n")
        found = "\n".join(nothing_lost.run(root))
        for word in ("first.md", "second.md", "maker"):
            self.assertIn(word, found)

    def test_a_joined_row_that_names_no_carrier_is_found(self):
        root = self.make()
        write(root, "docs/map.md", self.MAP.replace("| `05-stages/first.md` | |", "| `05-stages/first.md` | joined into |"))
        self.assertIn("names no file", "\n".join(nothing_lost.run(root)))


class SlicesTest(unittest.TestCase):
    def test_an_absent_or_empty_folder_is_not_there_yet_and_never_passed(self):
        root = tree(self)
        write(root, "tests/engine/notes.txt", "x")
        results = dict((name, state) for name, state, _ in slices.run_all(root))
        self.assertEqual("not there yet", results["tests/engine"])
        self.assertEqual("not there yet", results["tests/context"])

    def test_runs_what_is_there(self):
        root = tree(self)
        case = "import unittest\nclass T(unittest.TestCase):\n    def test_a(self):\n        %s\n"
        write(root, "tests/engine/test_ok.py", case % "pass")
        write(root, "tests/refusals/test_no.py", case % "self.fail('broken')")
        results = dict((name, state) for name, state, _ in slices.run_all(root))
        self.assertEqual("passed", results["tests/engine"])
        self.assertEqual("failed", results["tests/refusals"])


class RunnerTest(unittest.TestCase):
    def run_check(self, root):
        for name in ("check.py", "checks"):
            source = REPO / "tests" / name
            if source.is_dir():
                shutil.copytree(source, root / "tests" / name, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns("__pycache__", "today.txt"))
            else:
                (root / "tests").mkdir(exist_ok=True)
                shutil.copy(source, root / "tests" / name)
        done = subprocess.run([sys.executable, str(root / "tests" / "check.py")],
                              capture_output=True, text=True)
        return done.returncode, done.stdout

    def test_an_unfinished_tree_is_neither_passed_nor_failed(self):
        root = tree(self)
        write(root, "docs/map.md", NothingLostTest.MAP)
        write(root, "tests/checks/today.txt", "05-stages/first.md\n")
        code, output = self.run_check(root)
        self.assertEqual(2, code, output)
        self.assertIn("NOT THERE YET  tests/engine", output)
        self.assertNotIn("FAIL ", output)

    def test_a_failure_exits_one(self):
        root = tree(self)
        write(root, "dist/claude-code/core/router.md", "changed\n")
        code, output = self.run_check(root)
        self.assertEqual(1, code, output)
        self.assertIn("FAIL  Generated", output)


if __name__ == "__main__":
    unittest.main()
