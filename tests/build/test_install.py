"""The package installs for good from this folder: the marketplace list and the README's two lines."""

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def load(*parts):
    return json.loads(ROOT.joinpath(*parts).read_text(encoding="utf-8"))


class Install(unittest.TestCase):
    def setUp(self):
        self.market = load(".claude-plugin", "marketplace.json")

    def test_each_entry_points_to_a_plugin_of_the_same_name(self):
        self.assertTrue(self.market["name"] and self.market["owner"]["name"])
        for entry in self.market["plugins"]:
            self.assertTrue(entry["source"].startswith("./"))
            self.assertNotIn("..", entry["source"])
            manifest = load(entry["source"], ".claude-plugin", "plugin.json")
            self.assertEqual(manifest["name"], entry["name"])

    def test_the_readme_gives_both_install_lines(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        entry = self.market["plugins"][0]["name"]
        self.assertIn("claude plugin marketplace add ", readme)
        self.assertIn("claude plugin install %s@%s" % (entry, self.market["name"]), readme)


if __name__ == "__main__":
    unittest.main()
