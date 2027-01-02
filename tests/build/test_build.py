import json
import unittest

from fixture import NAMES, agent, make_package, read, snapshot, write

import build
from common import BuildError

DIST = "dist/claude-code/"


class BuildTest(unittest.TestCase):
    def test_writes_a_package_that_is_complete_on_its_own(self):
        root = make_package(self)
        report = build.build(root)

        self.assertEqual([], report.missing)
        manifest = json.loads(read(root, DIST + ".claude-plugin/plugin.json"))
        self.assertEqual("demo", manifest["name"])
        self.assertEqual("Apache-2.0", manifest["license"])
        # An install copies only the tool's folder, so the terms travel in it.
        self.assertEqual("made-up license\n", read(root, DIST + "LICENSE"))
        self.assertEqual("made-up notice\n", read(root, DIST + "NOTICE"))
        self.assertEqual("Demo Team", manifest["displayName"])
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")
        market = json.loads(read(root, ".claude-plugin/marketplace.json"))
        self.assertEqual("demo", market["name"])
        self.assertTrue(market["owner"]["name"])
        self.assertEqual("./dist/claude-code", market["plugins"][0]["source"])
        self.assertIn("Use `demo`.\n", read(root, DIST + "core/05-stages/first.md"))
        self.assertNotIn("\r", read(root, DIST + "core/05-stages/first.md"))
        self.assertTrue((root / DIST / "domains/toy/domain.json").is_file())
        self.assertIn("echo demo", read(root, DIST + "engine/launch"))
        self.assertFalse((root / DIST / "engine/__pycache__").exists())

    def test_the_one_skill_is_typed_and_loaded_by_the_agent(self):
        root = make_package(self)
        build.build(root)

        skill = read(root, DIST + "skills/demo/SKILL.md")
        head, body = skill.split("\n---\n", 1)
        self.assertIn('name: "demo"', head)
        self.assertIn('description: "Does the demo work."', head)
        self.assertIn('argument-hint: "<what you want>"', head)
        self.assertNotIn("disable-model-invocation", head)
        self.assertNotIn("user-invocable", head)
        self.assertIn("On this tool", body)
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/core/", body)
        self.assertIn('sh "${CLAUDE_PLUGIN_ROOT}/engine/launch"', body)
        self.assertIn("](${CLAUDE_PLUGIN_ROOT}/core/05-stages/first.md)", body)
        self.assertIn("Type `demo`. Facts are in `.demo/project.md`.", body)

    def test_agents_carry_name_description_and_model(self):
        root = make_package(self)
        write(root, "src/domains/toy/roles/painter.md", agent("painter", "painter", "review"))
        build.build(root)

        maker = read(root, DIST + "agents/maker.md")
        self.assertIn('name: "maker"', maker)
        self.assertIn('description: "Send for maker work of demo."', maker)
        self.assertIn("model: sonnet", maker)
        self.assertNotIn("tier", maker)
        self.assertNotIn("stage", maker)
        self.assertIn("You do maker work.", maker)
        self.assertIn("model: opus", read(root, DIST + "agents/judge.md"))
        self.assertTrue((root / DIST / "domains/toy/roles/painter.md").is_file())
        painter = read(root, DIST + "agents/painter.md")  # a domain's role is an agent of its own
        self.assertIn('name: "painter"', painter)
        self.assertIn("You do painter work.", painter)
        self.assertNotIn("stage", painter)
        self.assertFalse((root / DIST / "agents/README.md").exists())

    def test_two_agents_of_one_name_fail(self):
        root = make_package(self)
        write(root, "src/domains/toy/roles/maker.md", agent("maker", "maker", "develop"))
        with self.assertRaisesRegex(BuildError, "maker"):
            build.build(root)

    def test_an_unknown_tier_fails(self):
        root = make_package(self)
        write(root, "src/agents/maker.md", agent("maker", "maker", "develop", "huge"))
        with self.assertRaisesRegex(BuildError, "huge"):
            build.build(root)

    def test_hooks_go_through_the_launcher_with_todays_matchers(self):
        root = make_package(self)
        build.build(root)

        hooks = json.loads(read(root, DIST + "hooks/hooks.json"))["hooks"]
        self.assertEqual({"PreToolUse", "Stop", "SessionStart"}, set(hooks))
        pre = hooks["PreToolUse"][0]
        self.assertEqual("Edit|Write|NotebookEdit|Agent|Task|SendMessage|Bash|PowerShell", pre["matcher"])
        self.assertEqual(
            {"type": "command", "command": 'sh "${CLAUDE_PLUGIN_ROOT}/engine/launch" guard',
             "shell": "bash", "timeout": 10},
            pre["hooks"][0],
        )
        self.assertNotIn("matcher", hooks["Stop"][0])
        self.assertTrue(hooks["Stop"][0]["hooks"][0]["command"].endswith(" stopcheck"))
        self.assertEqual(
            {"startup|resume": "session-start", "compact": "after-reset"},
            {g["matcher"]: g["hooks"][0]["command"].split()[-1] for g in hooks["SessionStart"]},
        )

    def test_a_second_build_changes_nothing(self):
        root = make_package(self)
        build.build(root)
        first = snapshot(root)
        report = build.build(root)
        self.assertEqual([], report.changed)
        self.assertEqual(first, snapshot(root))

    def test_another_name_renames_every_output_and_leaves_no_old_one(self):
        root = make_package(self)
        build.build(root)
        other = {"package": "zeta", "displayName": "Zeta Crew", "command": "zz",
                 "commandDescription": "Zeta."}
        write(root, "name.json", json.dumps(other))
        build.build(root)

        self.assertTrue((root / DIST / "skills/zz/SKILL.md").is_file())
        self.assertFalse((root / DIST / "skills/demo").exists())
        built = {k: v for k, v in snapshot(root).items()
                 if k.startswith("dist/") or k.startswith(".claude-plugin/")}
        for rel, content in built.items():
            self.assertNotIn("demo", rel)
            self.assertNotIn(b"demo", content.lower(), rel)
            self.assertNotIn(b"{{", content, rel)

    def test_a_file_dropped_from_the_source_leaves_the_output(self):
        root = make_package(self)
        build.build(root)
        (root / "src/core/05-stages/first.md").unlink()
        build.build(root)
        self.assertFalse((root / DIST / "core/05-stages").exists())

    def test_a_leftover_brace_pair_fails_and_writes_nothing(self):
        root = make_package(self)
        write(root, "src/core/05-stages/first.md", "{{unknown}}\n")
        with self.assertRaisesRegex(BuildError, "first.md"):
            build.build(root)
        self.assertFalse((root / "dist").exists())

    def test_a_name_that_could_leave_the_folder_is_refused(self):
        root = make_package(self, dict(NAMES, command="../x"))
        with self.assertRaisesRegex(BuildError, "command"):
            build.build(root)

    def test_a_missing_name_is_refused(self):
        names = dict(NAMES)
        del names["displayName"]
        root = make_package(self, names)
        with self.assertRaisesRegex(BuildError, "displayName"):
            build.build(root)

    def test_missing_parts_are_said_and_the_rest_is_built(self):
        root = make_package(self)
        (root / "src/core/router.md").unlink()
        (root / "src/engine/launch").unlink()
        (root / "src/agents/maker.md").unlink()
        (root / "src/agents/judge.md").unlink()
        report = build.build(root)

        text = "\n".join(report.missing)
        for part in ("router.md", "launch", "src/agents"):
            self.assertIn(part, text)
        self.assertFalse((root / DIST / "skills").exists())
        self.assertTrue((root / DIST / ".claude-plugin/plugin.json").is_file())
        self.assertIn("\nold\n", read(root, "README.md"))


class SecondToolTest(unittest.TestCase):
    TOOL = (
        "def generate(src, names, tool, out_root):\n"
        "    out = out_root / 'dist' / tool['id']\n"
        "    out.mkdir(parents=True)\n"
        "    (out / 'note.txt').write_bytes(names['package'].encode())\n"
        "    return []\n"
    )

    def test_a_new_tool_is_one_new_folder(self):
        root = make_package(self)
        write(root, "src/tools/toytool/tool.json", '{"id": "toytool", "outputs": []}')
        write(root, "src/tools/toytool/generate.py", self.TOOL)
        build.build(root)
        self.assertEqual("demo", read(root, "dist/toytool/note.txt"))
        self.assertTrue((root / DIST / "skills/demo/SKILL.md").is_file())

    def test_a_tool_may_not_write_outside_its_outputs(self):
        root = make_package(self)
        write(root, "src/tools/toytool/tool.json", '{"id": "toytool", "outputs": []}')
        write(root, "src/tools/toytool/generate.py",
              self.TOOL.replace("return []", "(out_root / 'stray.txt').write_bytes(b'x')"))
        with self.assertRaisesRegex(BuildError, "stray.txt"):
            build.build(root)

    def test_a_tool_folder_without_a_generator_is_not_there_yet(self):
        root = make_package(self)
        write(root, "src/tools/later/tool.json", '{"id": "later", "outputs": []}')
        report = build.build(root)
        self.assertIn("later", "\n".join(report.missing))


class TeamTableTest(unittest.TestCase):
    def test_the_readme_table_comes_from_title_and_stage_between_the_marks(self):
        root = make_package(self)
        write(root, "src/agents/helper.md", agent("helper", "helper", "develop"))
        build.build(root)

        text = read(root, "README.md")
        self.assertTrue(text.startswith("# Top\n\n<!-- team table"))
        self.assertTrue(text.endswith("<!-- end of team table -->\n\nTail\n"))
        self.assertNotIn("\nold\n", text)
        self.assertIn("| **Split** | helper, maker |", text)
        self.assertIn("| **Audit** | judge |", text)
        self.assertLess(text.index("**Split**"), text.index("**Audit**"))

    def test_the_order_a_reader_already_sees_is_kept_and_a_newcomer_goes_last(self):
        root = make_package(self)
        write(root, "src/agents/aide.md", agent("aide", "aide", "develop"))
        write(root, "src/agents/zed.md", agent("zed", "zed", "develop"))
        readme = read(root, "README.md").replace("old\n", "| **Split** | maker, gone, aide | x |\n")
        write(root, "README.md", readme)
        build.build(root)
        self.assertIn("| **Split** | maker, aide, zed |", read(root, "README.md"))

    def test_an_unknown_stage_fails(self):
        root = make_package(self)
        write(root, "src/agents/maker.md", agent("maker", "maker", "party"))
        with self.assertRaisesRegex(BuildError, "party"):
            build.build(root)


if __name__ == "__main__":
    unittest.main()
