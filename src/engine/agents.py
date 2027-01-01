"""The agents by name, and who counts as what."""

import json
import re
from pathlib import Path

from names import PACKAGE
from package import root

LOOKUP_AGENTS = {"explore", "web-fetch", "claude-code-guide", "statusline-setup"}


def roles(base: Path) -> tuple[set, set]:
    """(builders, readers): the list the build wrote, or in an unbuilt tree each agent's own role."""
    try:
        built = json.loads((base / "core" / "roles.json").read_text(encoding="utf-8"))
        return set(built["builders"]), set(built["readers"])
    except OSError:
        pass
    found = {"builder": set(), "reader": set()}
    for path in [*base.glob("agents/*.md"), *base.glob("domains/*/roles/*.md")]:
        head = path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n---", 1)[0]
        name, role = (re.search(rf"^{key}:[ \t]*[\"']?([\w-]+)", head, re.M) for key in ("name", "role"))
        runner = path.parent.name == "agents" and name and name.group(1) in ("builder", "reader", "planner")
        if name and role and role.group(1) in found and not runner:
            found[role.group(1)].add(name.group(1))
    return found["builder"], found["reader"]


BUILDERS, READERS = roles(root())


def bare(name) -> str:
    """An agent's name without this package's prefix. Another package's agent keeps its own."""
    name = str(name or "").strip().lower()
    for prefix in (f"{PACKAGE}:", f"{PACKAGE}-"):
        if name.startswith(prefix):
            return name[len(prefix):]
    return name


def is_dispatch(tool: str, call: dict) -> bool:
    return tool in ("Agent", "Task") and bare(call.get("subagent_type")) not in LOOKUP_AGENTS
