"""The domains of the package and their roles. No role is a registered agent: one of three runners takes it on,
and the first line of its brief, `ROLE: <domain>/<name>`, says which. The gates then know it by that name."""

from __future__ import annotations

import json
import re

from names import PACKAGE
from package import root

# runner -> the sort of role it may take on; the tool holds a runner's limits
RUNNERS = {"builder": "builder", "reader": "reader", "planner": "other"}
_LINE = re.compile(r"\A\s*ROLE:[ \t]*([a-z0-9-]+)/([a-z0-9-]+)[ \t]*\r?$", re.M)


def runner(call: dict) -> str:
    """The runner a dispatch names, "" for any other agent. Only this package's own counts."""
    sent = str(call.get("subagent_type") or "").strip().lower()
    for prefix in (f"{PACKAGE}:", f"{PACKAGE}-"):
        if sent.startswith(prefix) and sent[len(prefix):] in RUNNERS:
            return sent[len(prefix):]
    return ""


def head(path, key: str) -> str:
    """A value of a role file's front matter."""
    top = path.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n---", 2)[0]
    found = re.search(rf"^{key}:[ \t]*(.*?)[ \t]*$", top, re.M)
    return found.group(1).strip("\"'") if found else ""


def find(ref: str):
    """The role file of `domain/name` or of a bare name, else None."""
    domain, _, name = ref.rpartition("/")
    if not re.fullmatch(r"[a-z0-9-]+", name) or domain and not re.fullmatch(r"[a-z0-9-]+", domain):
        return None
    found = sorted(root().glob(f"domains/{domain or '*'}/roles/{name}.md"))
    return found[0] if found else None


def taken(call: dict):
    """The role file a runner is sent with, else None."""
    found = _LINE.match(str(call.get("prompt") or "")) if runner(call) else None
    return find("/".join(found.groups())) if found else None


def role_of(call: dict) -> str:
    """The name of the role a runner is sent with, "" when there is none."""
    path = taken(call)
    return path.stem if path else ""


def refusal(call: dict) -> str:
    """Why a runner may not be sent like this, "" when it may."""
    sent = runner(call)
    if not sent:
        return ""
    path = taken(call)
    if not path:
        return (f"The {sent} takes on a role: the brief's first line is 'ROLE: <domain>/<name>', "
                f"a role of that domain's roster.")
    wanted = head(path, "role")
    if wanted != RUNNERS[sent]:
        right = next(r for r, sort in RUNNERS.items() if sort == wanted)
        return f"The role {path.stem} is sent with the {right}, which holds what it may do."
    return ""


def manifest(domain: str) -> dict:
    try:
        return json.loads((root() / "domains" / domain / "domain.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def wave() -> list[str]:
    """Readers every green wave names: those of the domains taken by default."""
    names: list = []
    for path in sorted(root().glob("domains/*/domain.json")):
        found = manifest(path.parent.name)
        if found.get("default"):
            names += [n for n in found.get("wave", []) if n not in names]
    return names


def reread(name: str) -> bool:
    """A reader whose work is to read the same change again."""
    path = find(name)
    return bool(path) and head(path, "reread") == "yes"


def roster(domain: str) -> str:
    """One domain's index: who there is, how each is sent, and at which step."""
    found = manifest(domain)
    if not found:
        return ""
    sends = {sort: name for name, sort in RUNNERS.items()}
    lines = [f"# {domain}: {found.get('applies', '')}", "", "| Role | Runner | Tier | When to send |", "|---|---|---|---|"]
    for path in sorted((root() / "domains" / domain / "roles").glob("*.md")):
        lines.append(f"| {path.stem} | {sends.get(head(path, 'role'), '?')} | {head(path, 'tier')} "
                     f"| {head(path, 'description')} |")
    steps: dict = {}
    for row in found.get("team", []):
        steps.setdefault(row["step"], []).append(f"`{row['agent']}` ({row['when']})")
    if steps:
        lines += ["", "| Step | Send, in this order, those whose condition holds |", "|---|---|"]
        lines += [f"| {step} | {'; '.join(rows)} |" for step, rows in steps.items()]
    folder = root() / "domains" / domain
    own = folder / "roster.md"
    if own.is_file():
        lines += ["", own.read_text(encoding="utf-8").strip()]
    pages = sorted([*folder.glob("review/*.md"), *folder.glob("steps/*.md")])
    if pages:
        lines += ["", "Pages of this domain:"] + [f"- {page.as_posix()}" for page in pages]
    return "\n".join(lines) + "\n"


def cmd_domains(args) -> None:
    for path in sorted(root().glob("domains/*/domain.json")):
        print(f"{path.parent.name} | {manifest(path.parent.name).get('applies', '')}")


def cmd_role(args) -> None:
    path = find(args.name)
    if not path:
        raise SystemExit(f"no role {args.name}")
    # the tool fills this in for an agent's own text only, not for what a command prints
    print(path.read_text(encoding="utf-8").replace("${CLAUDE_PLUGIN_ROOT}", root().as_posix()), end="")


def cmd_roster(args) -> None:
    for domain in args.domains:
        text = roster(domain)
        if not text:
            raise SystemExit(f"no domain {domain}")
        print(text)
