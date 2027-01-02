"""The package as built: one plugin, every role of every domain an agent under its own name."""

import json
import re
import unittest
from pathlib import Path

from fixture import REPO, agent, make_package, read, write

import build
from common import front_matter

DIST = REPO / "dist" / "claude-code"
# The tool loads every agent's description into every session and warns above 15,000 tokens. This is about
# 5,000, room for over a hundred short ones. Raise it only on purpose.
MOST_DESCRIBED = 20_000


class Package(unittest.TestCase):
    def setUp(self):
        self.roles = {p.stem: p for p in (REPO / "src" / "domains").glob("*/roles/*.md")}
        self.agents = {p.relative_to(DIST / "agents").as_posix(): p for p in (DIST / "agents").rglob("*.md")}

    def test_every_role_is_an_agent_under_its_own_name_and_nothing_else_is(self):
        # a subfolder of agents/ would become part of the agent's name, so there is none
        self.assertEqual({name + ".md" for name in self.roles}, set(self.agents))
        for path in self.agents.values():
            self.assertEqual(path.stem, front_matter(path)[0]["name"])

    def test_one_plugin_holds_them(self):
        market = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))
        self.assertEqual(1, len(market["plugins"]))

    def test_each_keeps_its_model_and_its_limits(self):
        for name, source in self.roles.items():
            want, got = front_matter(source)[0], front_matter(self.agents[name + ".md"])[0]
            self.assertEqual({"default": "sonnet", "strong": "opus"}[want["tier"]], got["model"], name)
            limits = "Edit, NotebookEdit" if want["role"] == "reader" else None
            self.assertEqual(limits, got.get("disallowedTools"), name)

    def test_every_file_an_agent_is_pointed_to_is_in_the_package(self):
        for path in self.agents.values():
            body = path.read_text(encoding="utf-8")
            self.assertNotIn("<!--", body, path.name)
            for target in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\s`\"]+)", body):
                if "<" not in target:
                    self.assertTrue((DIST / target).exists(), (path.name, target))

    def test_the_descriptions_together_stay_small(self):
        total = sum(len(front_matter(p)[0]["description"]) for p in self.agents.values())
        self.assertLessEqual(total, MOST_DESCRIBED)


class NewDomain(unittest.TestCase):
    def test_a_folder_is_all_a_domain_takes(self):
        root = make_package(self)
        write(root, "src/domains/new/domain.json", '{"id": "new", "title": "New"}\n')
        write(root, "src/domains/new/roles/new-reader.md", agent("new-reader", "new reader", "review", role="reader"))
        build.build(root)
        built = read(root, "dist/claude-code/agents/new-reader.md")
        self.assertIn('name: "new-reader"', built)
        self.assertIn("disallowedTools: Edit, NotebookEdit", built)


if __name__ == "__main__":
    unittest.main()
