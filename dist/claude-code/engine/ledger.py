"""Review records of a feature: the header in reviews/ledger.md, one file per wave and finding beside it.

A scope is green when the last wave of that scope was CLEAN on the code that would ship.
"""

from __future__ import annotations

import os
import re
import time
from pathlib import Path

from codestate import code_state, matching
from layout import all_features, head
from repo import git, home

ROUNDS_NEEDED = {"feature": 1, "repair": 1}
RESULTS = ("CLEAN", "FAULTS", "RESET")
WAVE_KEYS = ("n", "scope", "code", "readers", "faults", "at", "result")
KEPT_KINDS = ("wave", "finding", "not-a-fault")


def ledgers() -> list[Path]:
    top = home()
    if not top:
        return []
    return [d / "reviews" / "ledger.md" for d in all_features(top) if (d / "reviews" / "ledger.md").is_file()]


def changed_at(path: Path) -> float:
    """When anything of this feature's review was last written."""
    return max(p.stat().st_mtime for p in [path, *path.parent.glob("*.md")])


def waiver_of(text: str) -> str:
    """The user's words on a ledger's Waiver line; "" when nothing is waived."""
    found = re.search(r"^Waiver:[ \t]*(.*)$", text.replace("\r\n", "\n"), re.M)
    given = found.group(1).strip() if found else ""
    return "" if given.lower() in ("", "none") or given.startswith("<") else given


def read_ledger(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")

    def line(key: str) -> str:
        found = re.search(rf"^{key}:[ \t]*(.*)$", text, re.M)
        return found.group(1).strip() if found else ""

    kind = line("Kind").split()
    kind = kind[0].lower() if kind else ""
    branch = line("Branch").strip("`")
    units = {}
    for name, globs in re.findall(r"^Unit:[ \t]*([^=\n]+?)[ \t]*(?:=(.*))?$", text, re.M):
        if not name.startswith("<"):
            units[name] = [g.strip() for g in globs.split(",") if g.strip()]
    waves, broken = [], []
    for kept in sorted(path.parent.glob("*.md")):
        if kept.name == path.name:
            continue
        what = head(kept, "kind").lower()
        if what not in KEPT_KINDS:
            broken.append("reviews/" + kept.name)
        elif what == "wave":
            body = kept.read_text(encoding="utf-8", errors="replace")
            missing = [k for k in WAVE_KEYS if not re.search(rf"^{k}:", body, re.M)]
            row = {"scope": head(kept, "scope"), "state": head(kept, "code"), "result": head(kept, "result"),
                   "agents": head(kept, "agents").split(), "tip": head(kept, "tip")}
            if missing or row["result"] not in RESULTS or not row["scope"] or not row["state"]:
                broken.append("reviews/" + kept.name)
            else:
                waves.append(((head(kept, "at"), kept.name), row))
    if not branch or kind not in ROUNDS_NEEDED:
        broken.append("the Branch or Kind line")
    return {"path": path, "name": path.parent.parent.name, "branch": branch, "kind": kind,
            "waiver": waiver_of(text),
            "units": units, "rows": [row for _, row in sorted(waves, key=lambda w: w[0])], "broken": broken}


def add_wave(path: Path, row: dict) -> None:
    """Keep one wave of one scope in its own file, numbered after the highest in the folder."""
    taken = [int(m.group(1)) for f in path.parent.glob("*-wave-*.md")
             if (m := re.search(r"-wave-(\d+)-", f.name))]
    number = max(taken, default=0) + 1
    scope = re.sub(r"[^\w.-]+", "-", row["scope"])
    body = "".join(f"{key}: {' '.join(str(row[key]).split())}\n" for key in WAVE_KEYS)
    body += "".join(f"{key}: {row[key]}\n" for key in ("agents", "tip") if row.get(key))
    day = time.strftime("%Y-%m-%d", time.gmtime())
    while True:
        try:
            name = f"{day}-wave-{number:03d}-{scope}.md"
            with open(path.parent / name, "x", encoding="utf-8", newline="\n") as fh:
                fh.write("kind: wave\n" + body)
            return
        except FileExistsError:
            number += 1

def scopes(led: dict) -> list[str]:
    """What must be clean: the feature, or each of its units and the crossing of them."""
    units = list(led["units"])
    return units + (["crossing"] if len(units) > 1 else []) if units else ["feature"]


def clean_count(led: dict, state: str | None, scope: str) -> int:
    """1 or more when the last wave of one scope on this code is green. Milestone waves never count."""
    count, last = 0, None
    for row in led["rows"]:
        if row["scope"] != scope:
            continue
        if row["result"] != "CLEAN":
            count, last = 0, None
        else:
            count, last = (count + 1 if row["state"] == last else 1), row["state"]
    return count if state is None or last == (state or "-") else 0


def scope_state(led: dict, scope: str, ref: str) -> str | None:
    """The mark a wave of this scope is held against."""
    return code_state(ref, led["units"].get(scope) or None)


def counts(led: dict, ref: str) -> list[tuple[str, int]]:
    if git("rev-parse", "--verify", "--quiet", ref) is None:
        ref = f"origin/{ref}"
    return [(s, clean_count(led, scope_state(led, s, ref), s)) for s in scopes(led)]


def unowned_files(led: dict, ref: str) -> list[str]:
    """Changed code files that no unit holds; only when every unit names its paths."""
    globs = list(led["units"].values())
    if not globs or not all(globs):
        return []
    seen: list[str] = []
    code_state(ref, seen=seen)
    held = matching([g for one in globs for g in one])
    return [f for f in seen if not held(os.path.normcase(f))]
