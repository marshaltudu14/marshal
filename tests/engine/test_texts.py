"""The written paths the steps must carry: a new repository, any kind of product, and when it works at all."""

import unittest

from harness import CORE, ROOT, Case


def words(path):
    return " ".join(path.read_text(encoding="utf-8").split())


class Texts(Case):
    def says(self, name, *parts):
        text = words(CORE / name)
        for part in parts:
            self.has(name, text, part)

    def test_a_repository_without_a_remote_or_a_commit_has_a_path(self):
        self.says("05-stages/step-0.5-coordinate.md", "No remote", "No commit yet", "git init")
        self.says("05-stages/step-5-execution-surface.md", "no remote")
        self.says("07-ship/ship-via-pr.md", "No remote")
        self.finish()

    def test_a_product_without_a_screen_is_run_as_it_is_used(self):
        for name in ("05-stages/step-0-ground.md", "05-stages/step-9-validate.md",
                     "05-stages/artifacts/00-overview.md"):
            self.says(name, "`use`")
        walker = words(ROOT / "src" / "agents" / "qa-technical-validator.md")
        self.has("the walker too", walker, "`use`")
        self.hasnt("never nothing to look at", walker, "N/A - no screen")
        self.finish()

    def test_nothing_is_held_outside_a_run_and_there_is_a_way_out(self):
        self.says("00-core/rules/enforcement.md", "Outside a run", "allow leave", "their own words")
        self.says("router.md", "leave")
        for path in (ROOT / "README.md", CORE / "INSTALL.md"):
            self.has(path.name, words(path), "only when you call it")
        self.finish()

    def test_missing_python_is_said_first_and_installed_only_on_a_yes(self):
        router = words(CORE / "router.md")
        self.ok("orch python-check" in router.split("| The user |")[0], "checked before anything", router[:600])
        self.says("router.md", "](setup/python.md)", "before any other word or step")
        self.says("setup/python.md", "orch python-check", "Microsoft Store", "winget install", "--scope user",
                  "brew install python", "apt-get install python3", "dnf install python3", "pacman -S python",
                  "only after the user says yes", "Never type `sudo`", "No run starts without it")
        self.finish()

    def test_merging_is_said_to_need_a_person(self):
        self.says("07-ship/ship-via-pr.md", "person's approval")
        self.says("00-core/rules/git-and-release.md", "person's approval")
        self.finish()


if __name__ == "__main__":
    unittest.main()
