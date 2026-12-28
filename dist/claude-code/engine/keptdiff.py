"""What was read from a branch's difference, kept for the next process.

Two commits and the rules that pick the code files settle it, so a copy never goes stale.
"""

from __future__ import annotations

import hashlib
import json
import os
import zlib
from pathlib import Path

from repo import common_dir

KEPT = 4  # the newest ones: a branch, its base and the step before each


def _place(key: str) -> Path | None:
    common = common_dir()
    folder = common / "orchestration" / "read" if common else None
    if not folder or not folder.is_dir():  # nothing is made where no run was ever started
        return None
    return folder / f"diff-{hashlib.sha256(key.encode()).hexdigest()[:24]}"


def load(key: str) -> list[tuple[str, str, bytes]] | None:
    """The code files kept for this key; None when there is no sound copy."""
    path = _place(key)
    try:
        head, _, body = zlib.decompress(path.read_bytes()).partition(b"\n")
        files, at = [], 0
        for name, length in json.loads(head):
            files.append((name, os.path.normcase(name), body[at:at + length]))
            at += length
        return files if at == len(body) else None
    except (AttributeError, OSError, ValueError, zlib.error):
        return None


def save(key: str, files: list[tuple[str, str, bytearray]]) -> None:
    path = _place(key)
    if not path:
        return
    head = json.dumps([[name, len(lines)] for name, _, lines in files]).encode()
    try:
        half = path.with_name(f"{path.name}.tmp{os.getpid()}")
        half.write_bytes(zlib.compress(b"".join([head, b"\n", *(lines for *_, lines in files)]), 1))
        half.replace(path)
        for old in sorted(path.parent.glob("diff-*"), key=lambda p: -p.stat().st_mtime)[KEPT:]:
            old.unlink(missing_ok=True)
    except OSError:
        pass  # the next process reads git again
