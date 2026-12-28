"""The checks of docs/contracts/engine.md that belong to the package as a whole.

Each module has a TITLE and run(root), which returns a list of failures and raises NotThere when
the parts it reads are not in the tree yet.
"""

import re
import sys
from pathlib import Path


class NotThere(Exception):
    pass


def use_build(root):
    """Import the build of the tree being checked."""
    sys.path.insert(0, str(Path(root) / "src" / "build"))


def files(root, *folders, **options):
    """Files under the given folders of root, as (path, relative name)."""
    pattern = options.get("pattern", "*")
    for folder in folders:
        for path in sorted((Path(root) / folder).rglob(pattern)):
            relative = path.relative_to(root)
            if path.is_file() and "__pycache__" not in relative.parts and ".git" not in relative.parts:
                yield path, relative.as_posix()


def read(path):
    return Path(path).read_text(encoding="utf-8-sig", errors="replace")


def need(root, relative):
    if not (Path(root) / relative).exists():
        raise NotThere("%s is not there" % relative)


def word(text):
    """A pattern for text as a whole word."""
    return r"(?<![A-Za-z0-9])%s(?![A-Za-z0-9])" % re.escape(text)
