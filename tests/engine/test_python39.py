"""The oldest Python the launcher accepts can load the engine."""

import ast
import unittest

from harness import ENGINE


def later_than_39(source: str) -> list[int]:
    """Lines whose annotations Python 3.9 would evaluate and fail on (X | Y), or that use `match`."""
    tree = ast.parse(source, feature_version=(3, 9))
    if any(isinstance(n, ast.ImportFrom) and n.module == "__future__" for n in tree.body):
        return []
    found = []
    for node in ast.walk(tree):
        for note in (getattr(node, "annotation", None), getattr(node, "returns", None)):
            if note and any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitOr) for n in ast.walk(note)):
                found.append(note.lineno)
    return found


def newline_writes(source: str) -> list[int]:
    """Lines that give Path.write_text a `newline`, which 3.9 does not know."""
    return [n.lineno for n in ast.walk(ast.parse(source)) if isinstance(n, ast.Call)
            and getattr(n.func, "attr", "") == "write_text" and any(k.arg == "newline" for k in n.keywords)]


class Python39(unittest.TestCase):
    def test_no_module_needs_a_newer_python(self):
        bad = {p.name: lines for p in sorted(ENGINE.glob("*.py"))
               if (lines := later_than_39(p.read_text(encoding="utf-8")))}
        self.assertEqual({}, bad)

    def test_no_call_needs_a_newer_python(self):
        bad = {p.name: lines for p in sorted(ENGINE.glob("*.py"))
               if (lines := newline_writes(p.read_text(encoding="utf-8")))}
        self.assertEqual({}, bad)


if __name__ == "__main__":
    unittest.main()
