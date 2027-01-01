"""The skills the package ships, the agents' roles and kinds named by a common word."""

import json
import shutil
import unittest

from fixture import agent, make_package, read, write
from test_checks import KIND, tree

import build
from common import BuildError

from checks import NotThere, manifests, neutral, skills  # noqa: E402

DIST = "dist/claude-code/"
OURS = {"agents": "maker lead", "kinds": '"*"'}


def skill(name="dig", description="Dig. Use when digging.", license="Apache-2.0", metadata=OURS):
    lines = "".join("  %s: %s\n" % pair for pair in metadata.items())
    return ("---\nname: %s\ndescription: %s\nlicense: %s\nmetadata:\n%s---\n\n# Dig\n\nDig with care.\n"
            % (name, description, license, lines))


def with_role(name, role, stage="develop"):
    return agent(name, name, stage, role=role)


THEIRS = dict(OURS, source="https://example.com/repo", commit="abc1234", changed="no")


class ShippedTest(unittest.TestCase):
    def test_skills_are_shipped_beside_the_menu_and_never_in_it(self):
        root = make_package(self)
        write(root, "src/library/dig/SKILL.md", skill())
        write(root, "src/library/dig/references/more.md", "# More\n")
        report = build.build(root)

        self.assertEqual([], report.missing)
        self.assertIn("Dig with care.", read(root, DIST + "library/dig/SKILL.md"))
        self.assertTrue((root / DIST / "library/dig/references/more.md").is_file())
        self.assertEqual(["demo"], [p.name for p in (root / DIST / "skills").iterdir()])

    def test_a_dropped_skill_leaves_the_package(self):
        root = make_package(self)
        write(root, "src/library/dig/SKILL.md", skill())
        build.build(root)
        shutil.rmtree(root / "src" / "library")
        build.build(root)
        self.assertFalse((root / DIST / "library").exists())


class RolesTest(unittest.TestCase):
    def test_the_package_lists_builders_and_readers_also_those_a_domain_brings(self):
        root = make_package(self)
        write(root, "src/agents/maker.md", with_role("maker", "builder"))
        write(root, "src/agents/judge.md", with_role("judge", "reader", "review"))
        write(root, "src/agents/thinker.md", with_role("thinker", "other", "plan"))
        write(root, "src/domains/toy/roles/painter.md", with_role("painter", "builder"))
        build.build(root)

        self.assertEqual({"builders": ["maker", "painter"], "readers": ["judge"]},
                         json.loads(read(root, DIST + "core/roles.json")))
        self.assertNotIn("role:", read(root, DIST + "agents/maker.md"))

    def test_an_unknown_role_fails(self):
        root = make_package(self)
        write(root, "src/agents/maker.md", with_role("maker", "boss"))
        with self.assertRaisesRegex(BuildError, "boss"):
            build.build(root)

    def test_the_check_wants_a_role_on_every_agent(self):
        root = tree(self)
        write(root, "src/domains/toy/roles/painter.md", with_role("painter", "", "review"))
        write(root, "src/agents/maker.md", with_role("maker", "builder"))
        write(root, "src/agents/judge.md", with_role("judge", "reader", "review"))
        found = "\n".join(manifests.run(root))
        self.assertIn("painter.md", found)
        self.assertNotIn("maker.md", found)


class SkillsCheckTest(unittest.TestCase):
    def found(self, text=None, extra=(), kind=None):
        root = tree(self)
        write(root, "src/library/dig/SKILL.md", text or skill())
        for rel, content in extra:
            write(root, "src/library/dig/" + rel, content)
        if kind:
            write(root, "src/domains/toy/domain.json", json.dumps(dict(KIND, **kind)))
        return "\n".join(skills.run(root))

    def test_passes_our_own_skill_named_by_a_kind(self):
        self.assertEqual("", self.found(kind={"skills": ["dig"]}))
        self.assertEqual("", self.found(skill(metadata={"agents": "judge", "kinds": "toy"})))
        self.assertEqual("", self.found(skill(metadata={"agents": "judge"})))

    def test_no_library_is_not_a_pass(self):
        with self.assertRaises(NotThere):
            skills.run(tree(self))

    def test_format(self):
        for text, word in (
                ("# No front matter\n", "name"),
                (skill(name="other"), "not the folder's name"),
                (skill(description="x" * 201), "201 characters"),
                (skill(license=""), "no license"),
                (skill(metadata={"kinds": '"*"'}), "metadata.agents"),
                (skill(metadata={"agents": "nobody"}), "no agent nobody"),
                (skill(metadata={"agents": "maker", "kinds": "boat"}), "no kind boat")):
            with self.subTest(word=word):
                self.assertIn(word, self.found(text))
        self.assertEqual("", self.found(skill(description="x" * 200)))

    def test_size(self):
        text = skill()
        self.assertEqual("", self.found(text + "x" * (8192 - len(text))))
        self.assertIn("8193 bytes", self.found(text + "x" * (8193 - len(text))))

    def test_a_folder_without_its_skill_file(self):
        root = tree(self)
        write(root, "src/library/empty/note.md", "x")
        self.assertIn("no SKILL.md", "\n".join(skills.run(root)))

    def test_no_programs(self):
        self.assertIn("run.py", self.found(extra=[("scripts/run.py", "print()\n")]))
        self.assertIn("go.md", self.found(extra=[("go.md", "#!/bin/sh\n")]))

    def test_a_third_party_skill_needs_an_allowed_license_and_its_origin(self):
        licensed = [("LICENSE.txt", "text\n")]
        for name in ("Apache-2.0", "MIT", "BSD-3-Clause"):
            self.assertEqual("", self.found(skill(license=name, metadata=THEIRS), licensed))
        self.assertIn("GPL-3.0", self.found(skill(license="GPL-3.0", metadata=THEIRS), licensed))
        self.assertIn("LICENSE.txt", self.found(skill(license="MIT", metadata=THEIRS)))
        for key in ("source", "commit", "changed"):
            less = {k: v for k, v in THEIRS.items() if k != key}
            self.assertIn("metadata." + key, self.found(skill(license="MIT", metadata=less), licensed))
        # Any one sign of another's work asks for all of them.
        self.assertIn("metadata.source", self.found(skill(license="MIT"), licensed))
        self.assertIn("metadata.source", self.found(extra=licensed))

    def test_our_own_skills_say_the_package_license(self):
        self.assertIn("Not yet chosen", self.found(skill(license="Not yet chosen")))

    def test_a_skill_a_kind_names_exists(self):
        self.assertIn("no skill gone", self.found(kind={"skills": ["gone"]}))


class CommonWordKindTest(unittest.TestCase):
    def check(self, text):
        root = tree(self)
        for name, title in (("library", "Library"), ("cli", "Command line")):
            write(root, "src/domains/%s/domain.json" % name,
                  json.dumps(dict(KIND, id=name, title=title)))
        write(root, "src/core/05-stages/first.md", text)
        return neutral.run(root)

    def test_ordinary_words_and_file_names_are_not_the_kind(self):
        self.assertEqual([], self.check(
            "Read the library documentation, [the tool](orch-cli.md) and `tools/orch-cli.py`.\n"))

    def test_naming_the_kind_is_still_found(self):
        for text in ("For `library` only.", "See domains/cli/domain.json.", "In a library project.",
                     "The cli kind.", "A Command line tool."):
            with self.subTest(text=text):
                self.assertTrue(self.check(text + "\n"), text)

    def test_a_skill_names_no_tool_but_may_name_its_kind(self):
        root = tree(self)
        write(root, "src/library/dig/SKILL.md", skill() + "For a Toy thing.\n")
        self.assertEqual([], neutral.run(root))
        write(root, "src/library/dig/SKILL.md", skill() + "Call SendMessage.\n")
        self.assertIn("library/dig/SKILL.md", "\n".join(neutral.run(root)))


if __name__ == "__main__":
    unittest.main()
