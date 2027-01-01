"""Three requests lived with the old and the new engine, side by side.

    python tests/proof/play.py                          the new engine against the old one's recorded answers
    python tests/proof/play.py --old <.claude folder>   record the old one again and write results.md
    python tests/proof/play.py --words                  also print every pair of differing words

The old folder is only read: its engine, steps and settings are copied into temporary folders.
The new engine is the built one, dist/claude-code. Build first: python src/build/build.py
"""

import difflib
import json
import os
import re
import shutil
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import requests  # noqa: E402
from requests import PARTS, REQUESTS, New, Old  # noqa: E402
from inside import new_job, play_job  # noqa: E402
from plain import words_of  # noqa: E402

RECORDED = HERE / "recorded.json"
RESULTS = HERE / "results.md"


# The most processes that play at once.
AT_ONCE = 4


def play(old=None) -> dict:
    """{request: {'item | moment': {decision, words}}}, each part on a fresh project.

    `old` makes a side of the old layout; without it the new engine is played, in worker processes."""
    # Alone, and once more with a second person's commits and a code owners file already there.
    jobs = [(r, p, crew) for crew in (False, True) for r in range(len(REQUESTS)) for p in range(len(PARTS))]
    if old:
        with ThreadPoolExecutor(max_workers=AT_ONCE) as pool:
            parts = list(pool.map(lambda j: play_job(old(), REQUESTS[j[0]], PARTS[j[1]], j[2]), jobs))
    else:
        with ProcessPoolExecutor(max_workers=AT_ONCE) as pool:
            parts = list(pool.map(new_job, jobs))
    results = {}
    for (request, _, crew), part in zip(jobs, parts):
        results.setdefault(REQUESTS[request].key + (" +second" if crew else ""), {}).update(part)
    return results


def played_old(claude: Path) -> dict:
    copy = Path(tempfile.mkdtemp(prefix="old-workflow-"))
    try:
        for name in ("orch.py", "gates.py"):
            shutil.copy(claude / "orchestration" / name, copy / name)
        shutil.copy(claude / "settings.json", copy / "settings.json")
        shutil.copytree(claude / "workflows" / "orchestrate", copy / "workflow")
        return play(lambda: Old(copy))
    finally:
        shutil.rmtree(copy, ignore_errors=True)


def kind(result) -> str:
    return result["decision"] or ("remark" if result["words"] else "passed")


def alike(a: str, b: str) -> float:
    def key(text):
        return re.sub(r"[^a-z]+", " ", text.lower())
    return difflib.SequenceMatcher(None, key(a), key(b), autojunk=False).ratio()


# Publishing, deploying and merging are not refused (owner's decision): these moments must go through.
NOT_HELD = {"gate release | " + moment for moment in (
    "push to the release branch", "push from PowerShell", "release command of the project",
    "migration of a deployed database", "this request's own command", "the word is used up",
    "merge into the release branch")} | {"default release branches (main, master) | push to main"}


def judged(was: dict, now: dict) -> str:
    """"weaker", "stronger", "other words" or "" (held the same)."""
    if was["decision"]:
        if now["decision"] != was["decision"]:
            return "weaker"
    elif was["words"]:
        if not now["words"] and not now["decision"]:
            return "weaker"
        if not now["decision"] and len(now["words"].splitlines()) < len(was["words"].splitlines()):
            return "weaker"
        if now["decision"]:
            return "stronger"
    elif now["words"] or now["decision"]:
        return "stronger"
    return "" if alike(was["words"], now["words"]) >= 0.6 else "other words"


def compare(old: dict, new: dict):
    """(rows per request, the lines where the new engine gives less or something else)."""
    rows, lost = {}, []
    for request, moments in old.items():
        for name, was in moments.items():
            now = new.get(request, {}).get(name)
            if now is None:
                lost.append((request, name, "not played by the new one"))
                continue
            verdict = judged(was, now)
            if name in NOT_HELD:
                verdict = "weaker" if now["decision"] else ""
            rows.setdefault(request, []).append((name, kind(was), kind(now), verdict))
            if verdict == "weaker":
                lost.append((request, name, "weaker"))
    return rows, lost


HEAD = """# Proof: the old workflow and the package, on the same three requests

Made by `python tests/proof/play.py --old <folder>`; replayed by `test_proof.py`. No model was called:
a session's hook calls were written by hand and given to both engines. `deny` and `block` are
refusals, `refused` a command that would not record, `remark` something said, `passed` nothing said.
"Held" is empty when both did the same in like words.
"""


def unsteady(played) -> list:
    """Moments a side decided differently with the second person there: neither engine knows of one,
    so a difference is a disturbed run (a machine that slept, say), not an answer to compare with."""
    return [(name, moment, "not steady") for name, moments in played.items() if name.endswith(" +second")
            for moment, result in moments.items()
            if kind(result) != kind(played[name[:-len(" +second")]][moment])]


def only_new() -> list:
    side = New()
    try:
        return [(item, moment, kind(words_of(output, side))) for item, moment, output in requests.new_only(side)]
    finally:
        side.close()


def document(rows, lost, new, extra) -> str:
    out = [HEAD]
    total = sum(len(r) for r in rows.values())
    count = {v: sum(1 for r in rows.values() for row in r if row[3] == v)
             for v in ("weaker", "stronger", "other words")}
    out.append("## Summary\n")
    out.append(f"{total} moments played on each side. Weaker or missing in the new one: {count['weaker']}. "
               f"Stronger in the new one: {count['stronger']}. Same decision, other words: "
               f"{count['other words']}.\n")
    for request in REQUESTS:
        alone, crew = new.get(request.key, {}), new.get(request.key + " +second", {})
        differs = [n for n in alone if kind(alone[n]) != kind(crew.get(n, {"decision": "", "words": ""}))]
        out.append(f"- `{request.key}`, one person against with a second person's commits and a code owners "
                   f"file: {len(differs)} moments decided differently"
                   + (": " + "; ".join(differs) if differs else "") + ".")
    out.append("\nNeither engine reads a code owners file: owners and claims between people are not part of "
               "the first release.\n")
    for request in REQUESTS:
        out.append(f"## {request.key}: {request.asked}\n")
        out.append("| Map item | Moment | Old | New | Held |\n|---|---|---|---|---|")
        for name, was, now, verdict in rows.get(request.key, []):
            item, moment = name.split(" | ")
            out.append(f"| {item} | {moment} | {was} | {now} | {verdict} |")
        out.append("")
        same = [r[1:] for r in rows.get(request.key, [])] == [r[1:] for r in rows.get(request.key + " +second", [])]
        out.append(f"With the second person and the code owners file: "
                   f"{'the same table' if same else 'see the summary'}.\n")
    out.append("## Only the new one refuses\n\n| Map item | Moment | Old | New |\n|---|---|---|---|")
    out += [f"| {item} | {moment} | no program | {what} |" for item, moment, what in extra]
    out.append("")
    out.append(TEXT_ONLY)
    return "\n".join(out)


TEXT_ONLY = """## What no program holds, in either

These show in no table above. The text that carries each was compared sentence by sentence
(`python tests/proof/texts.py <folder>`, and `words.py` for the engine's messages).

| Map rule | Old | New | Text |
|---|---|---|---|
| 2 the lead does not build | text | text | router, delegation-and-verification |
| 4 small things decided, business questions asked | text | text | step-2-clarify, business-authority |
| 5 tests are written with the code | text | text | batch-build-and-check, step-11 |
| 7 honest reports | text | text | the agents' returns, sop-6, final-report |
| 11 replaced code is deleted | text | text | craft-and-code, step-10-cleanup |

A repair (`Kind: repair`, the one-line fix here) records a wave without the security and business readers
in both: `05-stages/review-rounds.md` asks for them, no program does.

## The step texts: what was weaker, and is mended

| Where | Was | Now |
|---|---|---|
| router | "A one-line fix or a question needs no run", a shorter way the old one has not | a one-line fix goes the way of the steps |
| step-0 ground | facts with no `kinds:` line were never told to detect one, so the screen rules now in the kind files (native phone habits among them) reached nobody | the kinds are found, confirmed and written |
| step-2, autonomy | "Ask the user" where the old one says to use the asking tool | the asking tool |

## Differs on purpose

- Outside a run started by its command the new one refuses and says nothing; the old one also held other
  sessions. Exceptions count only in the user's own words; releases and merges are held more widely.
- After a context reset the new one names every feature's open milestones, and lists plan and reviews of the
  current feature only; the old one had every feature's read.
- Run files under `.marshal/work/` stay and can be shared; finished entries are closed (`state: done`), where
  the old one deleted them.
- Web and phone rules stand under the project's kinds; agents are told to read them.

## The old workflow changed while this was proven

Neither side limits the number of agents. The answers above are recorded from the old workflow after it
dropped that limit. Step texts edited on the same occasion were not compared again.
"""


def main(argv: list[str]) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    folder = argv[argv.index("--old") + 1] if "--old" in argv else os.environ.get("MARSHAL_OLD_WORKFLOW")
    if folder:
        old = played_old(Path(folder))
        RECORDED.write_text(json.dumps(old, indent=1) + "\n", encoding="utf-8", newline="\n")
    else:
        old = json.loads(RECORDED.read_text(encoding="utf-8"))
    new = play()
    rows, lost = compare(old, new)
    lost += unsteady(old) + unsteady(new)
    extra = only_new()
    lost += [("new", item, "not refused") for item, _, what in extra if what != "deny"]
    if folder:
        RESULTS.write_text(document(rows, lost, new, extra), encoding="utf-8", newline="\n")
    for request, items in rows.items():
        for name, was, now, verdict in items:
            if verdict and (verdict != "stronger" or " +" not in request):
                print(f"{verdict:<12}{was:<9}{now:<9}{request}: {name}")
                if "--words" in argv:
                    print(f"    old: {old[request][name]['words'][:300]}\n    new: {new[request][name]['words'][:300]}")
    print(f"{sum(len(r) for r in rows.values())} moments; {len(lost)} weaker or missing")
    return 1 if lost else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
