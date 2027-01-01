"""The brief a builder needs, and which agents are running."""

import re

from agents import bare
from domains import find, head, taken
from facts import Facts

DEFAULT_UNCOMMITTED = 60
_DECIDED = re.compile(r"BUSINESS BRIEF|\bBB-\d+|^\s*(SERVES|NO DECISION)\s*:|BRIEFS\.md|briefs[\\/][\w.-]+\.md|"
                      r"(?i:\bbrief\b[^\n]{0,80}[\\/][\w.-]+\.md)", re.M)
_MENDING = re.compile(r"\b(fix(es|ing)?|mend\w*|repair\w*|bug\w*|fault\w*|finding\w*|red\b|fail(s|ing|ed)|"
                      r"review\w*|check\w*|verify|audit\w*|test\w*|refactor\w*|clean\s?up|leftover\w*|"
                      r"delete|remove|rename|owed|correct\w*|broken|wrong|missing|finish\w*|continue)\b", re.I)


def needs_brief(call: dict) -> bool:
    """A builder sent to make something that names no decision and mends nothing."""
    prompt = str(call.get("prompt") or "")
    role = taken(call) or find(bare(call.get("subagent_type")))  # a role named outright is held too
    return (bool(role) and head(role, "brief") == "required"
            and not _DECIDED.search(prompt)
            and not _MENDING.search(f"{call.get('description', '')}\n{prompt[:2500]}"))


def running(state: dict, facts: Facts) -> list[str]:
    return [a["type"] for i, a in state["agents"].items()
            if not a["done"] and facts.agent_alive(i, a)]

