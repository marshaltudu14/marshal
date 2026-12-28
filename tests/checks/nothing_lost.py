"""Nothing lost: every file of today has a row in docs/map.md, and what each row names is there.

today.txt lists the files of the workflow the package is made from.
"""

import re
from pathlib import Path

from . import need, read

TITLE = "Nothing lost"
CARRIER = re.compile(r"`([A-Za-z0-9_./-]+(?:\.[a-z]+|/))`")


def rows(text, heading):
    """The cells of each row of the table under the heading that starts so."""
    section = re.search(r"^## %s.*?$(.*?)(?=^## |\Z)" % re.escape(heading), text, re.M | re.S)
    if not section:
        return []
    table = [line for line in section.group(1).split("\n") if line.startswith("|")]
    return [[cell.strip() for cell in line.strip("|").split("|")] for line in table[2:]]


def run(root):
    root = Path(root)
    need(root, "src/core/router.md")
    core = root / "src" / "core"
    text = read(root / "docs" / "map.md")
    found = []

    listed = [row[0].strip("`") for row in rows(text, "Every file of today")]
    for line in read(root / "tests" / "checks" / "today.txt").split():
        if line not in listed:
            found.append("docs/map.md: no row for %s, a file of today" % line)
    for name in listed:
        if not (core / name).is_file():
            found.append("src/core/%s: has a row in the map and is not there" % name)

    rules = rows(text, "The rules that must hold")
    for row in rules:
        for carrier in CARRIER.findall(row[2]):
            base = root if carrier.startswith("src/") else core
            if not (base / carrier).exists():
                found.append("rule %s: its carrier %s is not there" % (row[0], carrier))

    agents = [row[0].strip("`") for row in rows(text, "Every agent of today")]
    for name in agents:
        if not (root / "src" / "agents" / (name + ".md")).is_file():
            found.append("src/agents/%s.md: the agent %s is in the map and not there" % (name, name))

    if not (listed and rules and agents):
        found.append("docs/map.md: a table of rules, files or agents was not found")
    return found
