"""The three requests replayed: the built engine gives nothing less than the old one's recorded answers."""

import contextlib
import importlib.util
import io
import sys
import unittest
from pathlib import Path

_spec = importlib.util.spec_from_file_location("proof_play", Path(__file__).with_name("play.py"))
proof = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(proof)


class Proof(unittest.TestCase):
    def test_no_moment_of_the_three_requests_is_weaker(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = proof.main([])
        self.assertEqual(0, code, out.getvalue())

    def test_the_router_offers_no_shorter_way_for_small_work(self):
        router = (proof.requests.DIST / "core" / "router.md").read_text(encoding="utf-8")
        self.assertNotRegex(" ".join(router.split()), r"(?i)\bneeds? no run\b|\bwithout a run\b")

    def step(self, name):
        return " ".join((proof.requests.DIST / "core" / name).read_text(encoding="utf-8").split())

    def test_facts_without_kinds_have_them_found_before_the_work(self):
        # Rules the old agents held in every project now stand in the kind files.
        self.assertRegex(self.step("05-stages/step-0-ground.md"), r"(?i)with no `kinds:` line, find")

    def test_questions_go_through_the_asking_tool(self):
        self.assertIn("asking tool", self.step("00-core/rules/autonomy-and-stopping.md"))
        self.assertIn("asking tool", self.step("05-stages/step-2-clarify.md"))


if __name__ == "__main__":
    unittest.main()
