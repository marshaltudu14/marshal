"""A domain role goes out with the runner of its sort; the gates then know it by the role's name."""

import unittest

import harness  # noqa: F401  (puts the engine on the path)
import domains
from agentrules import needs_brief
from transcript import feed, new_scan

ML, SOFT = "ROLE: machine-learning/", "ROLE: software/"


def call(agent, prompt):
    return {"subagent_type": agent, "description": "d", "prompt": prompt}


class Roles(unittest.TestCase):
    def test_a_runner_takes_a_known_role_of_its_own_sort(self):
        for runner, prompt in (("reader", ML + "methods-reviewer"), ("builder", SOFT + "backend-implementer"),
                               ("planner", ML + "experiment-designer")):
            self.assertEqual("", domains.refusal(call("marshal:" + runner, prompt + "\nwork")))
        for prompt in ("run the study", ML + "nobody", "see " + ML + "experiment-runner"):
            self.assertIn("first line", domains.refusal(call("marshal:builder", prompt)))
        self.assertIn("the reader", domains.refusal(call("marshal:builder", ML + "methods-reviewer")))
        self.assertIn("the builder", domains.refusal(call("marshal:reader", SOFT + "backend-implementer")))

    def test_other_agents_of_the_same_plain_name_are_left_alone(self):
        for agent in ("reader", "builder", "other:planner", "Explore"):
            self.assertEqual("", domains.refusal(call(agent, "no role line")))

    def test_a_role_that_makes_something_owes_a_brief(self):
        for role in (SOFT + "backend-implementer", ML + "experiment-runner"):
            self.assertTrue(needs_brief(call("marshal:builder", role + "\nAdd a button that exports.")), role)
            self.assertFalse(needs_brief(call("marshal:builder", role + "\nSERVES: BB-01 add it.")), role)
        self.assertFalse(needs_brief(call("marshal:reader", ML + "methods-reviewer\nRead it.")))
        self.assertFalse(needs_brief(call("marshal:builder", SOFT + "test-engineer\nAdd the export cases.")))

    def test_the_session_record_knows_it_by_its_role(self):
        import json
        state = new_scan()
        use = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "1", "name": "Agent",
               "input": call("marshal:reader", ML + "methods-reviewer\n")}]}}
        done = {"type": "user", "toolUseResult": {"agentId": "abc"}, "message": {"content": [
                {"type": "tool_result", "tool_use_id": "1", "content": "report"}]}}
        for record in (use, done):
            feed(state, json.dumps(record).encode(), 0)
        self.assertEqual("methods-reviewer", state["agents"]["abc"]["type"])

    def test_role_and_roster_print_what_a_lead_and_a_runner_need(self):
        self.assertIsNone(domains.find("../agents/builder"))
        self.assertTrue(domains.find("methods-reviewer"))
        self.assertIn("| methods-reviewer | reader |", domains.roster("machine-learning"))
        self.assertIn("| backend-implementer | builder |", domains.roster("software"))
        self.assertEqual("", domains.roster("no-such"))

    def test_a_features_domains_add_their_screens_to_the_projects(self):
        import kinds
        was = kinds.declared, kinds.says_none, kinds.root
        self.addCleanup(lambda: (setattr(kinds, "declared", was[0]), setattr(kinds, "says_none", was[1]),
                                 setattr(kinds, "root", was[2])))
        kinds.root, kinds.says_none = lambda: harness.ROOT / "src", lambda: False
        kinds.declared = lambda: ["web-app"]
        self.assertEqual(["web"], kinds.surfaces())
        self.assertEqual(["web", "phone"], kinds.surfaces(("mobile-app", "software")))
        kinds.declared = lambda: []
        self.assertEqual(["web", "phone"], kinds.surfaces(("software",)))
        self.assertIn("rerun", kinds.surfaces(("machine-learning",)))

    def test_a_features_domains_add_their_screens_to_the_projects(self):
        import kinds
        was = kinds.declared, kinds.says_none, kinds.root
        self.addCleanup(lambda: (setattr(kinds, "declared", was[0]), setattr(kinds, "says_none", was[1]),
                                 setattr(kinds, "root", was[2])))
        kinds.root, kinds.says_none = lambda: harness.ROOT / "src", lambda: False
        kinds.declared = lambda: ["web-app"]
        self.assertEqual(["web"], kinds.surfaces())
        self.assertEqual(["web", "phone"], kinds.surfaces(("mobile-app", "software")))
        kinds.declared = lambda: []
        self.assertEqual(["web", "phone"], kinds.surfaces(("software",)))
        self.assertIn("rerun", kinds.surfaces(("machine-learning",)))

    def test_the_default_domain_names_the_readers_of_every_green_wave(self):
        self.assertEqual(["security"], domains.wave())
        self.assertTrue(domains.reread("pr-reviewer"))
        self.assertFalse(domains.reread("security-auditor"))
        shown = domains.roster("software")
        self.assertIn("| security reader | `security-auditor` |", shown)
        self.assertIn("angle-security.md", shown)
        self.assertIn("database-scale.md", shown)

    def test_a_role_is_offered_its_domains_skills_also_under_other_kinds(self):
        import skills
        was, skills._of_kinds = skills._of_kinds, lambda: (["web-app"], set())
        self.addCleanup(setattr, skills, "_of_kinds", was)
        listed = "\n".join(skills.listed(harness.ROOT, "methods-reviewer")[0])
        self.assertIn("split-data-without-leaks", listed)
        self.assertIn("compare-two-results", listed)


if __name__ == "__main__":
    unittest.main()
