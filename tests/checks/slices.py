"""The checks that belong to one part: the unittest files (test*.py) of each tests/<folder>/."""

import os
import re
import subprocess
import sys
from pathlib import Path

EXPECTED = ("build", "context", "engine", "refusals")
OWN = ("checks", "__pycache__")


def run_all(root):
    """(name, state, detail) per folder; state is passed, failed or not there yet."""
    tests = Path(root) / "tests"
    present = {p.name for p in tests.iterdir() if p.is_dir()} if tests.is_dir() else set()
    for folder in sorted(set(EXPECTED) | present - set(OWN)):
        name = "tests/" + folder
        if not list((tests / folder).glob("test*.py")):
            yield name, "not there yet", "no test*.py file"
            continue
        done = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", str(tests / folder), "-p", "test*.py"],
            cwd=str(root), capture_output=True, encoding="utf-8", errors="replace",
            env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
        )
        count = re.search(r"^Ran (\d+) test", done.stderr, re.M)
        if count and count.group(1) == "0":
            yield name, "not there yet", "its files hold no test"
        elif done.returncode:
            yield name, "failed", done.stderr[-3000:]
        else:
            yield name, "passed", "%s test(s)" % (count.group(1) if count else "?")
