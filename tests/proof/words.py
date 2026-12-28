"""Every message the old engine can say, against the new engine's messages.

    python tests/proof/words.py <old .claude folder>

A message is a string literal of 20 characters or more that holds a space; the parts an f-string fills
in are dropped. Prints each old message without a near twin in the new engine. The old files are only
read, never run.
"""

import ast
import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def messages(files):
    out = {}
    for file in files:
        tree = ast.parse(file.read_text(encoding="utf-8"))
        inside, docs = set(), set()
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                inside.update(id(part) for part in node.values)
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
                docs.add(id(node.value))
        for node in ast.walk(tree):
            if isinstance(node, ast.JoinedStr):
                text = "{}".join(str(p.value) for p in node.values if isinstance(p, ast.Constant))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in inside | docs:
                text = node.value
            else:
                continue
            text = " ".join(text.split())
            if len(text) >= 20 and " " in text and not text.startswith(("(?", "^")):
                out.setdefault(text, "%s:%d" % (file.name, node.lineno))
    return out


def plain(text):
    text = re.sub(r"(?i)orchestrate(\.project\.md)?", "marshal", text)
    return re.sub(r"[^a-z]+", " ", text.lower()).strip()


def unmatched(old, at_least=0.75):
    """[(likeness, where, old message, nearest new message)]"""
    was = messages([old / "orchestration" / "orch.py", old / "orchestration" / "gates.py"])
    now = messages(sorted((ROOT / "src" / "engine").glob("*.py")))
    keys = {plain(t): t for t in now}
    blob = " ".join(keys)
    out = []
    for text, where in was.items():
        key = plain(text)
        if not key or key in blob:
            continue
        best = max(((difflib.SequenceMatcher(None, key, k, autojunk=False).ratio(), k) for k in keys),
                   default=(0.0, ""))
        if best[0] < at_least:
            out.append((round(best[0], 2), where, text, keys.get(best[1], "")))
    return len(was), out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    total, out = unmatched(Path(argv[0]), float(argv[1]) if argv[1:] else 0.75)
    for likeness, where, text, near in out:
        print("%.2f %s\n  OLD %s\n  NEW %s" % (likeness, where, text[:220], near[:220] if likeness > 0.4 else "-"))
    print("%d old messages, %d without a near twin" % (total, len(out)))


if __name__ == "__main__":
    main(sys.argv[1:])
