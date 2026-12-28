"""The lists of open things that are read instead of the files themselves. Generated, never edited."""

import re
from pathlib import Path

from layout import all_features, head, is_done, open_milestones, private, work
from ledger import ROUNDS_NEEDED, counts, read_ledger
from package import limits

TITLE = 80


def fitted(lines: list[str], limit: int, folder: str) -> str:
    """The lines that fit in `limit` bytes; those that do not are counted, never dropped in silence."""
    out, used = [], 0
    for number, line in enumerate(lines):
        rest = f"+{len(lines) - number} more open in {folder}\n"
        size = len(line.encode("utf-8")) + 1
        if used + size + (len(rest.encode("utf-8")) if number + 1 < len(lines) else 0) > limit:
            out.append(rest)
            break
        out.append(line + "\n")
        used += size
    return "".join(out)


def _text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
    except OSError:
        return ""


def _title(path: Path) -> str:
    found = re.search(r"^(?:#+[ \t]+|BUSINESS BRIEF[ \t]+BB-\d+\s+\S\s+)(.+)$", _text(path), re.M)
    return (found.group(1).strip() if found else path.stem)[:TITLE]


def _brief_id(path: Path) -> str:
    found = head(path, "id") or "".join(re.findall(r"BUSINESS BRIEF[ \t]+(BB-\d+)", _text(path))[:1])
    return found or "BB-?"


def _open(folder: Path) -> list[Path]:
    """Open records of a folder, newest first: their names begin with the date."""
    return [p for p in sorted(folder.glob("*.md"), reverse=True) if not is_done(p)]


def briefs(home: Path, current: str) -> str:
    found = _open(work(home) / "briefs")
    found.sort(key=lambda p: head(p, "feature") != current)
    return fitted([f"{_brief_id(p)} {_title(p)} | {p.name}" for p in found],
                  limits()["files"]["briefsIndex"], "work/briefs/")


def decisions(home: Path) -> str:
    lines = [f"{head(p, 'id') or '-'} {head(p, 'kind') or '-'} {_title(p)} | {p.name}"
             for p in _open(work(home) / "decisions")]
    return fitted(lines, limits()["files"]["briefsIndex"], "work/decisions/")


def reviews(home: Path, feature: str) -> str:
    """Where the review of a feature stands: its scopes, waiver, open findings and what is no fault."""
    folder = work(home) / feature / "reviews"
    lines, waiver = [], ""
    ledger = folder / "ledger.md"
    if ledger.is_file():
        led = read_ledger(ledger)
        waiver = led["waiver"]
        if led["broken"]:
            lines.append(f"the ledger cannot be read, mend reviews/: {led['broken'][0]}")
        else:
            need = ROUNDS_NEEDED[led["kind"]]
            lines += [f"{scope}: {'green' if have >= need else 'open'}"
                      for scope, have in counts(led, led["branch"])]
    if waiver:
        lines.append(f"Waiver: {waiver}")
    secret = private(home) / "findings" / feature
    for path in [*_open(folder), *_open(secret)]:
        if head(path, "kind").lower() == "finding":
            lines.append(f"{head(path, 'severity')} {head(path, 'scope')} {_title(path)} | {path.name}")
    lines += [f"not a fault: {_title(p)}" for p in _open(folder) if head(p, "kind").lower() == "not-a-fault"]
    return fitted(lines, limits()["files"]["reviewsIndex"], f"work/{feature}/reviews/")


def milestones(home: Path, features: list[Path]) -> None:
    """Name every open milestone of the run's features, idle ones too: after a reset none is forgotten."""
    lines = [p.relative_to(work(home).parent).as_posix() for f in features for p in open_milestones(f)]
    out = private(home) / "index"
    out.mkdir(parents=True, exist_ok=True)
    text = fitted(lines, limits()["files"]["milestonesIndex"], "work/*/milestones/")
    (out / "milestones.md").write_bytes(text.encode("utf-8"))


def write(home: Path, current: str = "", every: bool = False) -> None:
    """Write the indexes: the briefs, the decisions and the reviews of the current or of every feature."""
    out = private(home) / "index"
    out.mkdir(parents=True, exist_ok=True)
    made = {"briefs.md": briefs(home, current), "decisions.md": decisions(home)}
    wanted = [f.name for f in all_features(home)] if every else [current] if current else []
    for feature in wanted:
        if (work(home) / feature).is_dir():
            made[f"{feature}-reviews.md"] = reviews(home, feature)
    for name, text in made.items():
        (out / name).write_bytes(text.encode("utf-8"))
