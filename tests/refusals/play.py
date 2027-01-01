"""The made-up sessions, played against the old and the new hook, with the comparison printed.

    python tests/refusals/play.py                       the new hook against the recorded answers of the old
    python tests/refusals/play.py --old <folder>        the new hook against the old one in <folder>, live
    python tests/refusals/play.py --old <folder> --record     and write recorded.json again

<folder> holds the old orch.py and gates.py (also: MARSHAL_OLD_ENGINE). It is only read: both are copied
away before they run. Fails when the old hook refuses or remarks something the new one does not.
"""

import json
import os
import re
import shutil
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from hooks import FOLDER, New, Old, posix
from made_up import ALL_SESSIONS, said

RECORDED = Path(__file__).with_name("recorded.json")
# What the old hook said outside a run. The package is optional and says nothing there (owner's decision).
OUTSIDE_A_RUN = {"stops: stop of an unbound session"}
# Publishing and deploying are not refused (owner's decision): these must go through.
NOT_HELD = {f"releases: {step}" for step in ("push to the release branch", "push from PowerShell",
                                             "release command of the project", "migration of a deployed database")}


def plain(words: str, side) -> str:
    """Words with what names this one temporary project taken out, and the old names made the new ones."""
    for spelling in (side.repo.here, str(side.repo.path), side.repo.here.lower()):
        words = words.replace(spelling, "<repo>")
    words = words.replace(side.run, "<run>").replace(side.run.lower(), "<run>")
    words = re.sub(r"ORCHESTRATE:", "MARSHAL:", words)
    words = re.sub(r"(?m)^orchestrate:", "MARSHAL:", words)
    words = re.sub(r"\bM\d{9,}-\d+\b|\b[0-9a-f]{12}\b", "<id>", words)
    words = re.sub(r"ORCH-peer-\d{4}", "<peer>", words)
    return words


def play(make) -> dict:
    """{'session: step': {decision, words}} for every session, each on a fresh project."""
    def one(session):
        side = make()
        try:
            out = {}
            for name, output in session(side):
                result = said(output)
                result["words"] = plain(result["words"], side)
                out[f"{session.__name__}: {name}"] = result
            return out
        finally:
            side.close()

    results = {}
    with ThreadPoolExecutor(max_workers=6) as pool:
        for part in pool.map(one, ALL_SESSIONS):
            results.update(part)
    return results


def played_old(folder: Path) -> dict:
    copy = Path(tempfile.mkdtemp(prefix="old-engine-"))
    try:
        for name in ("orch.py", "gates.py"):
            shutil.copy(folder / name, copy / name)
        return play(lambda: Old(copy))
    finally:
        shutil.rmtree(copy, ignore_errors=True)


def remarks_of(result: dict) -> int:
    """How many things were said: a refusal, or one for each remark."""
    return len([line for line in result["words"].split("\n") if line.strip()]) if not result["decision"] else 1


def compare(old: dict, new: dict) -> tuple[list[str], list[str]]:
    """(the printed table, the steps where the new hook gives less)."""
    lines, lost = [f"{'old':<14}{'new':<14}{'words':<8}session: step"], []
    for name, was in old.items():
        now = new.get(name, {"decision": "", "words": ""})

        def kind(r):
            return r["decision"] or (f"remark x{remarks_of(r)}" if r["words"] else "-")

        weaker = (was["decision"] and now["decision"] != was["decision"]) or \
                 (not was["decision"] and was["words"] and remarks_of(now) < remarks_of(was) and not now["decision"])
        if name in OUTSIDE_A_RUN:
            weaker = bool(now["words"])  # here a word from the new hook is the fault
        if name in NOT_HELD:
            weaker = bool(now["decision"])
        stronger = not was["words"] and now["words"]
        same = "same" if was["words"] == now["words"] else "differ"
        lines.append(f"{kind(was):<14}{kind(now):<14}{same:<8}{name}" + ("   <-- LOST" if weaker else ""))
        if weaker:
            lost.append(name)
        if stronger:
            lines.append(f"{'':<36}new says more: {now['words'][:100]}")
    return lines, lost


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    folder = argv[argv.index("--old") + 1] if "--old" in argv else os.environ.get("MARSHAL_OLD_ENGINE")
    if folder:
        old = played_old(Path(folder))
        if "--record" in argv:
            RECORDED.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        old = json.loads(RECORDED.read_text(encoding="utf-8"))
    new = play(New)
    lines, lost = compare(old, new)
    print("\n".join(lines))
    refusals = sum(1 for r in old.values() if r["decision"])
    remarks = sum(1 for r in old.values() if not r["decision"] and r["words"])
    print(f"{len(old)} steps: {refusals} refused or blocked and {remarks} with remarks by the old hook; "
          f"{len(lost)} lost")
    if "--words" in argv:
        for name, was in old.items():
            if was["words"] != new[name]["words"]:
                print(f"\n== {name}\n old: {was['words']}\n new: {new[name]['words']}")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
