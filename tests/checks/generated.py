"""Generated: a rebuild changes nothing, no {{ remains, and no name is typed by hand in src/."""

import json
import re
import shutil
import tempfile
from pathlib import Path

from . import NotThere, files, read, use_build, word

TITLE = "Generated"
COPIED = ("src", "dist", ".claude-plugin", ".agents", "name.json", "README.md",
          "LICENSE", "NOTICE")


def copy_package(root, target):
    """What a build reads or writes, so that the tree itself is left alone."""
    for name in COPIED:
        source = Path(root) / name
        if source.is_dir():
            shutil.copytree(source, Path(target) / name,
                            ignore=shutil.ignore_patterns("__pycache__"))
        elif source.is_file():
            shutil.copy(source, Path(target) / name)


def run(root):
    root = Path(root)
    use_build(root)
    import build
    from common import BuildError

    found = []
    missing = []
    with tempfile.TemporaryDirectory() as copy:
        copy_package(root, copy)
        try:
            report = build.build(copy)
            found += ["%s: a rebuild changes it" % name for name in report.changed]
            missing = report.missing
        except BuildError as error:
            found.append(str(error).replace(str(Path(copy).resolve()), "."))

    for path, name in files(root, "dist"):
        if "{{" in read(path):
            found.append("%s: {{ remains" % name)

    names = json.loads(read(root / "name.json"))
    typed = re.compile("|".join(word(names[key]) for key in ("package", "command", "displayName")
                                if names.get(key)), re.I)
    for path, name in files(root, "src"):
        for number, line in enumerate(read(path).split("\n"), 1):
            if typed.search(line):
                found.append("%s:%d: a name is typed by hand" % (name, number))

    if not found and missing:
        raise NotThere("; ".join(missing))
    return found
