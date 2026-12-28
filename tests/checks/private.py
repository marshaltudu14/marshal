"""Private content: no email address, user-folder path or key pattern is in the tree."""

import re
from pathlib import Path

from . import files, read

TITLE = "Private content"
# Domains reserved for made-up addresses are not somebody's.
PATTERNS = (
    ("an email address", re.compile(
        r"[A-Za-z0-9._%+-]+@(?!(?:[A-Za-z0-9-]+\.)*(?:example\.(?:com|org|net)|invalid|test)\b)"
        r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")),
    ("a user-folder path", re.compile(r"(?:\b[A-Za-z]:[\\/]+Users|/Users|/home)[\\/]+[A-Za-z0-9._ -]+[\\/]")),
    ("a key", re.compile(
        r"\b(?:AKIA[0-9A-Z]{16}|sk-[A-Za-z0-9_-]{20,}|gh[pousr]_[A-Za-z0-9]{36,}|xox[abprs]-[A-Za-z0-9-]{10,})"
        r"|-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----")),
)


def run(root):
    found = []
    for path, name in files(Path(root), "."):
        for number, line in enumerate(read(path).split("\n"), 1):
            for what, pattern in PATTERNS:
                if pattern.search(line):
                    found.append("%s:%d: %s" % (name, number, what))
    return found
