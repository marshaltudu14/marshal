"""How the product's name is written, and what it must never be taken for."""

import json
import re
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "src" / "build"))
sys.path.insert(0, str(REPO / "tests"))

from checks import files, read  # noqa: E402
from common import fill  # noqa: E402

NAMES = json.loads((REPO / "name.json").read_text(encoding="utf-8"))


class Name(unittest.TestCase):
    def test_read_names_are_filled_in_capitals(self):
        self.assertEqual("DEMO of demo", fill("{{name}} of {{package}}", {"package": "demo", "command": "demo"}, "x"))

    def test_the_name_is_never_in_mixed_case(self):
        mixed = re.compile(r"\b%s\b" % NAMES["package"].capitalize())
        # The copyright line of a NOTICE is a person's name, not the product's.
        owner = re.compile(r"^Copyright .*$", re.M)
        self.assertEqual([], [name for path, name in files(REPO, ".")
                              if not name.startswith(".marshal/") and mixed.search(owner.sub("", read(path)) if path.name == "NOTICE" else read(path))])

    def test_the_built_package_points_at_no_folder_it_lacks(self):
        gone = re.compile(r"(?<![\w-])kinds/")
        self.assertEqual([], [name for path, name in files(REPO, "dist") if gone.search(read(path))])

    def test_a_hand_install_is_told_to_copy_every_part(self):
        parts = re.search(r"^PARTS = \((.*)\)$", read(REPO / "src" / "engine" / "runs.py"), re.M).group(1)
        parts = re.findall(r'"(\w+)"', parts)
        for page in ("INSTALL.md", "02-coordination/orch-cli.md"):
            text = read(REPO / "src" / "core" / page)
            self.assertEqual([], [p for p in parts if f"`{p}/`" not in text], page)

    def test_the_package_is_shown_and_its_team_placed_in_its_own_words(self):
        self.assertEqual(NAMES["package"].upper(), NAMES["displayName"])
        readme = read(REPO / "README.md")
        table = readme.split("do not edit -->")[1].split("<!-- end of team table")[0]
        self.assertEqual(["Require", "Split", "Audit"], re.findall(r"^\| \*\*(\w+)\*\*", table, re.M))

    def test_nothing_can_be_taken_for_a_module_of_that_name(self):
        package = NAMES["package"]
        found = [str(p.relative_to(REPO)) for p in REPO.rglob("*")
                 if (p.stem == package and p.suffix in (".py", ".pyc", ".pyd", ".so"))
                 or (p.is_dir() and p.name == package and any(p.glob("*.py")))]
        self.assertEqual([], found)

    def test_the_engine_speaks_under_the_name_in_capitals(self):
        said = []
        for path in (REPO / "src" / "engine").glob("*.py"):
            said += ["%s: %s" % (path.name, line.strip()) for line in read(path).split("\n")
                     if re.search(r"\{(PACKAGE|COMMAND)(\.upper\(\))?\}(: | )(?![`c])", line)
                     and "PACKAGE}-" not in line]
        self.assertEqual([], said)


if __name__ == "__main__":
    unittest.main()
