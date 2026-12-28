"""The lessons of a project, one file each: read, and matched against paths."""

import functools
import re
from pathlib import Path

from layout import norm, private, work

_KEYS = ("held", "applies", "from", "until", "no-check", "refuse-command", "refuse-write", "refused",
         "passes")
_LINE = re.compile(rf"^({'|'.join(_KEYS)}):[ \t]*(.*?)[ \t]*$")


class Lesson:
    def __init__(self, path: Path, text: str):
        self.path, self.name, self.size = path, path.name, len(text.encode("utf-8"))
        said, body, self.title = {}, [], ""
        for line in text.split("\n"):
            key = _LINE.match(line)
            if key:
                said.setdefault(key.group(1), []).append(_filled(key.group(2)))
            elif line.startswith("# ") and not self.title:
                self.title = line[2:].strip()
            else:
                body.append(line)

        def one(key):
            return (said.get(key) or [""])[0]

        held = one("held").split(None, 1)
        self.held = held[0].lower() if held else ""
        self.guard = held[1].strip("` ") if len(held) > 1 else ""
        self.applies = [p.strip("`") for p in re.split(r"[,\s]+", one("applies")) if p.strip("`")]
        self.origin, self.until, self.no_check = one("from"), one("until"), one("no-check")
        self.rule = " ".join(" ".join(body).split())
        # (path pattern or None for a command, the text)
        self.rules = [(None, c) for c in said.get("refuse-command", []) if c]
        for line in said.get("refuse-write", []):
            pattern, sep, part = line.partition(" :: ")
            if sep and pattern.strip() and part.strip():
                self.rules.append((pattern.strip(), part.strip()))
        self.refused = [e for e in said.get("refused", []) if e]
        self.passes = [e for e in said.get("passes", []) if e]


def _filled(value: str) -> str:
    """A template's <placeholder> says nothing."""
    return "" if re.fullmatch(r"<[^<>]*>", value) else value.strip("`")


def folders(home: Path) -> list[Path]:
    return [work(home) / "lessons", private(home) / "lessons"]


def load(home: Path) -> tuple[list[Lesson], list[Path]]:
    """(the lessons, the files that cannot be read)."""
    found, broken = [], []
    for folder in folders(home):
        for path in sorted(folder.glob("*.md")):
            try:
                text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
                if "\0" in text:
                    raise ValueError("not text")
            except (OSError, ValueError):
                broken.append(path)
                continue
            found.append(Lesson(path, text))
    return found, broken


@functools.lru_cache(maxsize=None)
def _glob(pattern: str) -> re.Pattern:
    """`*` and `?` stay in one folder, `**` crosses them; a folder's name holds all under it."""
    p = re.sub(r"^(?:\./|/)+", "", norm(pattern)).rstrip("/")
    parts = re.split(r"(\*\*/|\*\*|\*|\?)", p)
    words = {"**/": r"(?:[^/]*/)*", "**": r".*", "*": r"[^/]*", "?": r"[^/]"}
    return re.compile(r"(?:^|/)" + "".join(words.get(x) or re.escape(x) for x in parts) + r"(?:$|/)")


def matches(patterns: list[str], path: str) -> bool:
    path = norm(path)
    return any(_glob(p).search(path) for p in patterns)


def one_line(lesson: Lesson) -> str:
    """A lesson as it is put into a prompt or a reminder."""
    refused = "; ".join(f"refused: {text}" + (f" in {where}" if where else "") for where, text in lesson.rules)
    return f"- {lesson.title}: {lesson.rule}" + (f" [{refused}]" if refused else "") + f" ({lesson.name})"
