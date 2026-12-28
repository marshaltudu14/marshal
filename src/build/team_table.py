"""The README's team table, made from each agent's title and stage."""

import re

from common import BuildError, agents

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


def render(src, readme=""):
    """The table. Within a step the titles keep the order the readme shows now, so that a
    maintainer can put them in the order a reader expects; a new one goes last."""
    team = {stage: [] for _, stages, _ in STEPS for stage in stages}
    for path, fields, _ in agents(src):
        if fields["stage"] not in team:
            raise BuildError("%s: unknown stage %s" % (path, fields["stage"]))
        team[fields["stage"]].append(fields["title"])
    rows = ["| Step | The team | What happens |", "|---|---|---|"]
    for label, stages, happens in STEPS:
        shown = _shown(readme, label)
        titles = sorted((t for stage in stages for t in team[stage]),
                        key=lambda t: shown.index(t) if t in shown else len(shown))
        rows.append("| **%s** | %s | %s |" % (label, ", ".join(titles), happens))
    return "\n".join(rows) + "\n"


def replace(readme, table):
    """The readme with the table between its two marks; everything else is kept."""
    pattern = re.compile(re.escape(START) + r".*?" + re.escape(END), re.S)
    if len(pattern.findall(readme)) != 1:
        raise BuildError("README.md must hold the two team table marks exactly once")
    return pattern.sub(lambda _: START + table + END, readme)
