"""The checks that belong to one part: the unittest files (test*.py) of each tests/<folder>/.

Each file is its own process and several run beside each other, so the whole ends soon."""

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

EXPECTED = ("build", "context", "engine", "refusals")
OWN = ("checks", "__pycache__")
AT_ONCE = 4


def _run(root, file):
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", str(file.parent), "-p", file.name],
        cwd=str(root), capture_output=True, encoding="utf-8", errors="replace",
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"),
    )


def run_all(root):
    """(name, state, detail) per folder; state is passed, failed or not there yet."""
    tests = Path(root) / "tests"
    present = {p.name for p in tests.iterdir() if p.is_dir()} if tests.is_dir() else set()
    folders = sorted(set(EXPECTED) | present - set(OWN))
    files = {folder: sorted((tests / folder).glob("test*.py")) for folder in folders}
    # The largest first: they take longest, and the small ones fill the gaps.
    queue = sorted((f for found in files.values() for f in found), key=lambda f: -f.stat().st_size)
    with ThreadPoolExecutor(max_workers=AT_ONCE) as pool:
        runs = {file: pool.submit(_run, root, file) for file in queue}
    for folder in folders:
        name = "tests/" + folder
        if not files[folder]:
            yield name, "not there yet", "no test*.py file"
            continue
        ran, failed = 0, []
        for file in files[folder]:
            done = runs[file].result()
            count = re.search(r"^Ran (\d+) test", done.stderr, re.M)
            ran += int(count.group(1)) if count else 0
            if done.returncode and not (count and count.group(1) == "0"):
                failed.append("%s:\n%s" % (file.name, done.stderr[-3000:]))
        if failed:
            yield name, "failed", "\n".join(failed)
        elif not ran:
            yield name, "not there yet", "its files hold no test"
        else:
            yield name, "passed", "%s test(s)" % ran
