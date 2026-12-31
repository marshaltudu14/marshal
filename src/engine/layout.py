"""Where the files of a run lie, and whose they are.

<home>/<folder>/project.md                      the project facts
<home>/<folder>/work/<feature>/                 feature.md plan.md pages.md milestones/ reviews/
<home>/<folder>/work/briefs/, decisions/
<home>/<folder>/private/runs/<run-id>/          board.md run.json pinned/ agents/
<home>/<folder>/private/index/                  generated, never edited
<home>/<folder>/private/findings/<feature>/     security findings until mended
"""

import re
from pathlib import Path

from names import FOLDER

RUN_BOARD = re.compile(r"/" + re.escape(FOLDER) + r"/private/runs/(ORCH-[\w.-]+)/board\.md$", re.I)
NOT_FEATURES = ("briefs", "decisions", "lessons")


def norm(path: str) -> str:
    p = str(path).strip().strip("\"'").replace("\\", "/")
    p = re.sub(r"^/([A-Za-z])/", r"\1:/", p)
    return p.lower()


def work(home: Path) -> Path:
    return home / FOLDER / "work"


def private(home: Path) -> Path:
    return home / FOLDER / "private"


def run_dir(home: Path, oid: str) -> Path:
    return private(home) / "runs" / oid


def project_file(home: Path) -> Path:
    return home / FOLDER / "project.md"


def is_record(path: str) -> bool:
    "A plan or run file, which the lead writes to; a run's pinned copy of the package is not one."
    p = norm(path)
    folder = "/" + FOLDER.lower()
    return (folder + "/work/" in p or folder + "/private/" in p) and "/pinned/" not in p


def show(path: Path, home: Path) -> str:
    "A path as a person would type it: from the home checkout when it lies there."
    try:
        return path.resolve().relative_to(home.resolve()).as_posix()
    except (ValueError, OSError):
        return path.as_posix()


def head(path: Path, key: str) -> str:
    "The value of a 'key: value' line near the top of a file."
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            top = fh.read(4000)
    except OSError:
        return ""
    found = re.search(rf"^{key}:[ \t]*(.*?)\r?$", top, re.M | re.I)
    return found.group(1).strip() if found else ""


def done_text(text: str) -> bool:
    "Closed: 'state: done' in the head, the lines before the first blank line or heading."
    lines = text.lstrip("\ufeff").split("\n")
    if lines and lines[0].strip() == "---":
        lines = lines[1:]
    for line in lines:
        line = line.strip()
        if not line or line == "---" or line.startswith("#"):
            return False
        if re.match(r"state:\s*done\b", line, re.I):
            return True
    return False


def is_done(path: Path) -> bool:
    try:
        return done_text(path.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        return False


def all_features(home: Path) -> list[Path]:
    "Every open feature of the plan. A closed one is held by no gate."
    return sorted(d for d in work(home).glob("*/")
                  if d.is_dir() and d.name not in NOT_FEATURES and not is_done(d / "feature.md"))


def names_feature(text: str, name: str) -> bool:
    return bool(re.search(rf"(?<![\w-]){re.escape(name)}(?![\w-])", text))


def portfolio(board: str) -> list[str]:
    "The first cell of each row of the board's Portfolio, or of every table when it has no heading."
    part = re.split(r"(?im)^#+[^\n]*portfolio[^\n]*$", board, maxsplit=1)
    text = re.split(r"(?m)^#+ ", part[1], maxsplit=1)[0] if len(part) > 1 else board
    cells = [line.strip().strip("|").split("|")[0] for line in text.split("\n") if line.strip().startswith("|")]
    return [c.strip() for c in cells]


def run_features(home: Path, oid: str, unclaimed: bool = True) -> list[Path]:
    "The open features a run answers for: on its board's Portfolio, or naming it as 'run:'. One that no run claims is held by every run."
    rows = {}
    for path in (private(home) / "runs").glob("*/board.md"):
        try:
            rows[path.parent.name] = portfolio(path.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            continue
    mine = []
    for feature in all_features(home):
        named = head(feature / "feature.md", "run").strip("`")
        claims = {run for run, cells in rows.items() if any(names_feature(c, feature.name) for c in cells)}
        if named:
            claims.add(named)
        if oid in claims or (unclaimed and not claims):
            mine.append(feature)
    return mine


def open_milestones(feature: Path) -> list[Path]:
    return sorted(p for p in (feature / "milestones").glob("*.md") if not is_done(p))
