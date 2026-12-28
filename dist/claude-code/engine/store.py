"""Time and the files under the coordination folder: JSON and one object per line."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

def now() -> int:
    return int(time.time())


def iso(ts: int | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ts if ts else now()))


def read_json(p: Path, default):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def write_json(p: Path, data) -> None:
    """Write, then rename, so a reader never sees half a file."""
    tmp = p.with_suffix(p.suffix + f".tmp{os.getpid()}")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    tmp.replace(p)


def read_lines(p: Path) -> list[dict]:
    """The objects of a JSONL file; a torn or foreign line is passed over."""
    out = []
    try:
        for line in p.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    except FileNotFoundError:
        pass
    return out


def append_line(p: Path, obj: dict) -> None:
    """One short append, so that two senders never interleave."""
    with p.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(obj, separators=(",", ":")) + "\n")


def rmtree(p: Path) -> None:
    for child in p.iterdir():
        if child.is_dir():
            rmtree(child)
        else:
            child.unlink(missing_ok=True)
    p.rmdir()
