"""The README's team table, made from each agent's title and stage."""

import re
from pathlib import Path

from common import RUNNERS, BuildError, agents, front_matter, load_json

START = "<!-- team table: generated from src/agents, do not edit -->\n"
END = "<!-- end of team table -->"

# The steps of the work that have a team, each with the agent stages it covers.
STEPS = (
    ("Require", ("strategy", "plan"),
     "A rough request becomes a business case, numbered requirements, user journeys and milestones"),
    ("Split", ("architect", "develop"),
     "Contracts, stored data, screens and look, then the work itself, in parallel where it is safe"),
    ("Audit", ("review",), "Readers who did not build it, until nothing is found"),
)


def _shown(readme, label):
    """The titles the table shows for a step now, in their order."""
    row = re.search(r"^\| \*\*%s\*\* \| ([^|]*)\|" % label, readme, re.M)
    return [title.strip() for title in row.group(1).split(",")] if row else []


MAIN = "software"


def _roles(domain):
    return [(path, front_matter(path)[0]) for path in sorted((domain / "roles").glob("*.md"))]


def _others(src):
    """A small table per further domain, so the main one stays readable."""
    out = []
    for manifest in sorted((Path(src) / "domains").glob("*/domain.json")):
        if manifest.parent.name == MAIN:
            continue
        rows = []
        for label, stages, _ in STEPS:
            titles = [fields["title"] for _, fields in _roles(manifest.parent) if fields.get("stage") in stages]
            if titles:
                rows.append("| %s | %s |" % (label, ", ".join(titles)))
        if rows:
            out += ["", "The domain \"%s\" has these roles:" % load_json(manifest).get("title", manifest.parent.name), "",
                    "| Step | Roles |", "|---|---|"] + rows
    return "".join(line + "\n" for line in out)


def render(src, readme=""):
    """The table. Within a step the titles keep the order the readme shows now, so that a
    maintainer can put them in the order a reader expects; a new one goes last."""
    team = {stage: [] for _, stages, _ in STEPS for stage in stages}
    registered = [(path, fields) for path, fields, _ in agents(src) if fields["name"] not in RUNNERS]
    for path, fields in registered + _roles(Path(src) / "domains" / MAIN):
        if fields["stage"] not in team:
            raise BuildError("%s: unknown stage %s" % (path, fields["stage"]))
        team[fields["stage"]].append(fields["title"])
    rows = ["| Step | The team | What happens |", "|---|---|---|"]
    for label, stages, happens in STEPS:
        shown = _shown(readme, label)
        titles = sorted((t for stage in stages for t in team[stage]),
                        key=lambda t: shown.index(t) if t in shown else len(shown))
        rows.append("| **%s** | %s | %s |" % (label, ", ".join(titles), happens))
    return "\n".join(rows) + "\n" + _others(src)


def replace(readme, table):
    """The readme with the table between its two marks; everything else is kept."""
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if len(pattern.findall(readme)) != 1:
        raise BuildError("README.md must hold the two team table marks exactly once")
    return pattern.sub(lambda _: START + table + END, readme)
