"""Is a person's terminal on the other end? A program's tool call has a pipe or the null device there."""

from __future__ import annotations

import os
import re
import sys

# Git Bash and Cygwin windows hand a Windows program a named pipe, not a console.
_PTY_PIPE = re.compile(r"\\(?:msys|cygwin)-[0-9a-f]+-pty\d+-(?:from|to)-master")
_NAME_INFO = 2  # FileNameInfo: a 4-byte length, then the name in UTF-16


def is_pty_pipe(name: str) -> bool:
    return bool(_PTY_PIPE.fullmatch(name))


def _attached(stream) -> bool:
    try:
        number = stream.fileno()
        if os.name != "nt":
            return os.isatty(number)
        # isatty() is true for the null device on Windows, so the handle itself is asked.
        import ctypes
        import msvcrt

        handle = ctypes.c_void_p(msvcrt.get_osfhandle(number))
        kernel = ctypes.windll.kernel32
        if kernel.GetConsoleMode(handle, ctypes.byref(ctypes.c_uint32())):
            return True
        found = ctypes.create_string_buffer(1024)
        if not kernel.GetFileInformationByHandleEx(handle, _NAME_INFO, found, len(found)):
            return False
        length = int.from_bytes(found.raw[:4], "little")
        return is_pty_pipe(found.raw[4:4 + length].decode("utf-16-le", "replace"))
    except (AttributeError, OSError, ValueError):
        return False


def at_terminal() -> bool:
    return _attached(sys.stdin) and _attached(sys.stdout)
