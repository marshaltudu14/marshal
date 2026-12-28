"""Who may be sent: the brief a builder needs and the number of agents at once."""

import re

from agents import BUILDERS, bare
from facts import Facts

DEFAULT_AGENTS, DEFAULT_WRITERS, DEFAULT_UNCOMMITTED = 6, 3, 60
_DECIDED = re.compile(r"BUSINESS BRIEF|\bBB-\d+|^\s*(SERVES|NO DECISION)\s*:|BRIEFS\.md|briefs[\\/][\w.-]+\.md|"
                      r"(?i:\bbrief\b[^\n]{0,80}[\\/][\w.-]+\.md)", re.M)
_MENDING = re.compile(r"\b(fix(es|ing)?|mend\w*|repair\w*|bug\w*|fault\w*|finding\w*|red\b|fail(s|ing|ed)|"
                      r"review\w*|check\w*|verify|audit\w*|test\w*|refactor\w*|clean\s?up|leftover\w*|"
                      r"delete|remove|rename|owed|correct\w*|broken|wrong|missing|finish\w*|continue)\b", re.I)


def needs_brief(call: dict) -> bool:
    """A builder sent to make something that names no decision and mends nothing."""
    prompt = str(call.get("prompt") or "")
    return (bare(call.get("subagent_type")) in ("backend-implementer", "frontend-builder")
            and not _DECIDED.search(prompt)
            and not _MENDING.search(f"{call.get('description', '')}\n{prompt[:2500]}"))


def running(state: dict, facts: Facts) -> list[str]:
    return [a["type"] for i, a in state["agents"].items()
            if not a["done"] and facts.agent_alive(i, a)]


def too_many(call: dict, state: dict, facts: Facts) -> str:
    busy = running(state, facts)
    most = facts.number("Agents at once", DEFAULT_AGENTS)
    writers = facts.number("Writing agents", DEFAULT_WRITERS)
    writing = sum(1 for t in busy if t in BUILDERS)
    if len(busy) >= most:
        return (f"{len(busy)} agents are running and the limit is {most}. Wait for one to hand in "
                f"or stop one, then send this one.")
    if bare(call.get("subagent_type")) in BUILDERS and writing >= writers:
        return (f"{writing} writing agents are running and the limit is {writers}. Wait for one to hand "
                f"in or stop one, then send this one.")
    return ""
