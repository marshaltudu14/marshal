"""The agents by name, and who counts as what."""

from names import PACKAGE

LOOKUP_AGENTS = {"explore", "web-fetch", "claude-code-guide", "statusline-setup"}
BUILDERS = {"backend-implementer", "frontend-builder", "test-engineer", "refactor-optimizer",
            "dead-code-cleaner"}
READERS = {"backend-reviewer", "frontend-reviewer", "ux-reviewer", "security-auditor",
           "business-validator", "pr-reviewer"}
def bare(name) -> str:
    """An agent's name without this package's prefix. Another package's agent keeps its own."""
    name = str(name or "").strip().lower()
    for prefix in (f"{PACKAGE}:", f"{PACKAGE}-"):
        if name.startswith(prefix):
            return name[len(prefix):]
    return name


def is_dispatch(tool: str, call: dict) -> bool:
    return tool in ("Agent", "Task") and bare(call.get("subagent_type")) not in LOOKUP_AGENTS
