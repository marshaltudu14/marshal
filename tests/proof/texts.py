"""The step texts, old against new, sentence by sentence.

    python tests/proof/texts.py <old .claude folder>

Prints each sentence of an old file that is not word for word in the new file, with the nearest
sentence of the new file and how alike the two are. The old folder is only read.
"""

import difflib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
NEW = ROOT / "dist" / "claude-code"
PLACES = (".claude/workflows/orchestrate/", "../workflows/orchestrate/", "../../../orchestrate/")


def sentences(text):
    for place in PLACES:
        text = text.replace(place, "")
    out = []
    for block in re.split(r"\n\s*\n|\n(?=\s*(?:[-*|#>]|\d+\.)\s)", text.replace("\r", "")):
        for one in re.split(r"(?<=[.!?:;])\s+(?=[A-Z*`(\[])", " ".join(block.split())):
            one = one.strip(" -*#>|")
            if len(one) > 3:
                out.append(one)
    return out


def key(sentence):
    return re.sub(r"[^a-z0-9]+", " ", sentence.lower()).strip()


def pairs(old):
    tree = old / "workflows" / "orchestrate"
    for file in sorted(tree.rglob("*")):
        if file.is_file():
            name = file.relative_to(tree).as_posix()
            yield name, file, NEW / "core" / name
    yield "router.md", old / "commands" / "orchestrate.md", NEW / "core" / "router.md"
    for file in sorted((old / "agents").glob("*.md")):
        found = sorted((NEW / "agents").glob("*%s" % file.name))
        yield "agents/" + file.name, file, found[0] if found else NEW / "agents" / file.name


def compare(old):
    """{name: (sentences of the old file, [(likeness, old sentence, nearest new)]) or None if gone}."""
    out = {}
    for name, was, now in pairs(old):
        if not now.is_file():
            out[name] = None
            continue
        ours = sentences(was.read_text(encoding="utf-8"))
        theirs = sentences(now.read_text(encoding="utf-8"))
        keys = [key(s) for s in theirs]
        blob = " ".join(keys)
        changed = []
        for one in ours:
            k = key(one)
            if not k or k in blob:
                continue
            best, at = max(((difflib.SequenceMatcher(None, k, x, autojunk=False).ratio(), i)
                            for i, x in enumerate(keys)), default=(0.0, 0))
            changed.append((round(best, 2), one, theirs[at] if theirs else ""))
        out[name] = (len(ours), changed)
    return out


def main(argv):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    result = compare(Path(argv[0]))
    only = argv[1:]
    for name, value in result.items():
        if value is None:
            print("GONE", name)
        elif not only:
            total, changed = value
            print("%4d %4d changed  %s" % (total, len(changed), name))
        elif name in only:
            print("== " + name)
            for likeness, was, now in value[1]:
                print(" %.2f OLD %s\n      NEW %s" % (likeness, was, now if likeness > 0.35 else "-"))


if __name__ == "__main__":
    main(sys.argv[1:])
