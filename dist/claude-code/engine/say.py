"""Speaking on the command line: refusals of the program itself, and safe text."""

import os
import re
import sys


def utf8() -> None:
    """A console on an old codepage must not take down a command."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass

def die(msg: str) -> "NoReturn":
    print(f"orch: {msg}", file=sys.stderr)
    raise SystemExit(1)


def unmangle(value: str) -> str:
    """Undo git-bash's rewriting of a leading '/' into a Windows path."""
    if value.startswith("//"):
        return value[1:]
    if os.name == "nt" and re.match(r"^[A-Za-z]:[\\/]", value):
        tail = re.split(r"[\\/](?:Git|usr|mingw64|mingw32)[\\/]", value, maxsplit=1)
        if len(tail) == 2:
            die(f"'{value}' looks like git-bash rewrote a leading '/'.\n"
                f"       Claim it as '/{tail[1]}' using a double slash - "
                f"'//{tail[1]}' or set MSYS_NO_PATHCONV=1.")
    return value
