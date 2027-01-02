"""A domain role is an agent of its own; the gates know it by the role's name."""

import unittest

import harness  # noqa: F401  (puts the engine on the path)
import domains
from agentrules import needs_brief
from transcript import feed, new_scan


def call(agent, prompt):
    return {"subagent_type": agent, "description": "d", "prompt": prompt}


def recorded(agent, prompt) -> str:
    """The name the session record keeps for a dispatch."""
    import json
    state = new_scan()
    use = {"type": "assistant", "message": {"content": [{"type": "tool_use", "id": "1", "name": "Agent",
           "input": call(agent, prompt)}]}}
    done = {"type": "user", "toolUseResult": {"agentId": "abc"}, "message": {"content": [
            {"type": "tool_result", "tool_use_id": "1", "content": "report"}]}}
    for record in (use, done):
        feed(state, json.dumps(record).encode(), 0)
    return state["agents"]["abc"]["type"]


class Roles(unittest.TestCase):
    def test_a_role_that_makes_something_owes_a_brief(self):
        for agent in ("marshal:backend-implementer", "marshal:experiment-runner", "backend-implementer"):
            self.assertTrue(needs_brief(call(agent, "Add a button that exports.")), agent)
            self.assertFalse(needs_brief(call(agent, "SERVES: BB-01 add it.")), agent)
        self.assertFalse(needs_brief(call("marshal:methods-reviewer", "Read it.")))
        self.assertFalse(needs_brief(call("marshal:test-engineer", "Add the export cases.")))

    def test_another_packages_agent_of_the_same_name_is_left_alone(self):
        self.assertFalse(needs_brief(call("other:backend-implementer", "Add a button that exports.")))

    def test_the_session_record_knows_it_by_its_role(self):
        self.assertEqual("methods-reviewer", recorded("marshal:methods-reviewer", "AREA: x"))

    def test_a_dispatch_an_earlier_version_made_is_still_known_by_its_role(self):
        prompt = "ROLE: machine-learning/methods-reviewer\n"
        self.assertEqual("methods-reviewer", recorded("marshal:reader", prompt))
        self.assertEqual("reader", recorded("reader", prompt))  # somebody else's agent of that name

    def test_role_and_roster_print_what_a_lead_and_a_runner_need(self):
        self.assertIsNone(domains.find("../agents/builder"))
        self.assertTrue(domains.find("methods-reviewer"))
        self.assertIn("| methods-reviewer | marshal:methods-reviewer |", domains.roster("machine-learning"))
        self.assertIn("| backend-implementer | marshal:backend-implementer |", domains.roster("software"))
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
