"""A study: the question, measure, bar and split written before a result, and what happened to it.

<feature>/studies/<id>.md                      written by the lead
<feature>/studies/records/<id>-NNN-<what>.json written by the engine: register, run, look, reopen, result
A study's test set is spent once it has been looked at. It is settled by a result after at most one look.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from pathlib import Path

import domains
from kinds import declared
from layout import head, norm, work
from repo import git, home
from say import die
from ledger import ledgers, read_ledger
from project import long_lived

FIELD = re.compile(r"^([a-z_]+)[ \t]*:[ \t]*(.*?)[ \t\r]*$", re.M)
NEEDED = ("milestone", "question", "measure", "bar", "baseline", "seeds", "test_ids", "sealed", "score",
          "budget", "planner")
SPLITS = ("train_ids", "val_ids", "test_ids")
VERDICTS = ("met", "not-met", "inconclusive")


def holding(feature: Path) -> list[dict]:
    """The domains that ask this feature for a study: the project's and the feature's own."""
    taken = set(declared()) | set(re.findall(r"[a-z0-9-]+", head(feature / "feature.md", "domains")))
    found = [domains.manifest(name) for name in sorted(taken)]
    return [m for m in found if "study" in m.get("holds", [])]


def judges(feature: Path) -> list[str]:
    """Who may pass a study: the wave readers of the domains that hold it, else of any that holds one."""
    found = holding(feature)
    if not found:
        found = [domains.manifest(p.parent.name) for p in sorted(domains.root().glob("domains/*/domain.json"))]
        found = [m for m in found if "study" in m.get("holds", [])]
    return [name for m in found for name in m.get("wave", [])]


def records(feature: Path, ident: str) -> list[dict]:
    out = []
    for path in sorted((feature / "studies" / "records").glob(f"{ident}-[0-9][0-9][0-9]-*.json")):
        try:
            out.append(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError):
            out.append({"what": "unreadable"})
    return out


def add(feature: Path, ident: str, what: str, **row) -> None:
    folder = feature / "studies" / "records"
    folder.mkdir(parents=True, exist_ok=True)
    number = len(records(feature, ident)) + 1
    while True:
        try:
            with open(folder / f"{ident}-{number:03d}-{what}.json", "x", encoding="utf-8", newline="\n") as fh:
                fh.write(json.dumps(dict(row, what=what)) + "\n")
            return
        except FileExistsError:
            number += 1


def state(feature: Path, ident: str) -> dict:
    """What the records say; {} when the study was never registered."""
    rows = records(feature, ident)
    registered = [r for r in rows if r["what"] == "register"]
    if not registered:
        return {}
    count = {what: sum(r["what"] == what for r in rows) for what in ("run", "look", "reopen")}
    result = next((r for r in reversed(rows) if r["what"] == "result"), None)
    looks = count["look"] - count["reopen"]
    return {"id": ident, "register": registered[-1], "runs": count["run"], "looks": looks, "result": result,
            "spent": count["look"] > 0, "settled": bool(result) and looks <= 1}


def registered(feature: Path) -> list[dict]:
    names = {p.name.rsplit("-", 2)[0] for p in (feature / "studies" / "records").glob("*-register.json")}
    return [s for s in (state(feature, n) for n in sorted(names)) if s]


def _top() -> Path:
    return Path(git("rev-parse", "--show-toplevel") or os.getcwd())


def _read(feature: Path, ident: str) -> dict:
    path = feature / "studies" / f"{ident}.md"
    if not path.is_file():
        die(f"no study file {path}")
    return dict(FIELD.findall(path.read_text(encoding="utf-8", errors="replace")))


def _ids(fields: dict, key: str, top: Path) -> set[str]:
    named = fields.get(key, "")
    if named.lower() in ("", "none"):
        return set()
    try:
        lines = (top / named).read_text(encoding="utf-8").splitlines()
    except OSError:
        die(f"{key}: cannot read {named}")
    return {hashlib.sha256(line.strip().encode()).hexdigest()[:16] for line in lines if line.strip()}


def _digest(fields: dict, split: dict) -> str:
    return hashlib.sha256(json.dumps([fields, {k: sorted(v) for k, v in split.items()}],
                                     sort_keys=True).encode()).hexdigest()


def _voided(feature: Path, ident: str, kept: dict) -> bool:
    fields, top = _read(feature, ident), _top()
    return _digest(fields, {k: _ids(fields, k, top) for k in SPLITS}) != kept["digest"]


def _number(text: str, what: str) -> float:
    try:
        return float(text)
    except (TypeError, ValueError):
        die(f"{what} is a number, not '{text}'")


def register(feature: Path, ident: str) -> None:
    fields = _read(feature, ident)
    missing = [k for k in NEEDED if not fields.get(k)]
    if missing:
        die("the study lacks: " + ", ".join(missing))
    if not re.match(r"[^,]+,\s*(higher|lower)$", fields["measure"]):
        die("measure: '<name>, higher' or '<name>, lower'")
    bar = fields["bar"].split()
    if len(bar) != 2 or bar[0] not in ("value", "gain"):
        die("bar: 'value <number>' or 'gain <number>' over the baseline")
    _number(bar[1], "bar")
    _number(fields["seeds"], "seeds")
    sealed = norm(fields["sealed"]).strip("/")
    if sealed in ("", ".") or ".." in sealed.split("/"):
        die("sealed: the path of the test data, inside the tree")
    if fields.get("train") and not re.match(r"\d+\s*runs", fields["budget"]):
        die("budget: '<n> runs; <hours> h; <money>'")
    if fields["planner"] in judges(feature):
        die(f"{fields['planner']} passes studies, so another role plans this one")
    before = state(feature, ident)
    if before and (before["runs"] or before["spent"] or before["result"]):
        die("this study has been run or scored: what changed goes into a new study id")
    top = _top()
    split = {k: _ids(fields, k, top) for k in SPLITS}
    if not split["test_ids"]:
        die("test_ids names no item")
    for one, other in (("train_ids", "test_ids"), ("val_ids", "test_ids"), ("train_ids", "val_ids")):
        shared = split[one] & split[other]
        if shared:
            die(f"{one} and {other} share {len(shared)} items: they may not overlap")
    for other in sorted(work(home()).glob("*/studies/records/*-register.json")):
        there, name = other.parent.parent.parent, other.name.rsplit("-", 2)[0]
        past = state(there, name)
        if past["spent"] and (there, name) != (feature, ident):
            used = split["test_ids"] & set(past["register"]["test"])
            if used:
                die(f"{len(used)} test items were already scored in study {name}: take fresh items")
    add(feature, ident, "register", digest=_digest(fields, split), test=sorted(split["test_ids"]),
        fields=fields)
    print(f"registered {ident}: {len(split['test_ids'])} test items")


def conclude(feature: Path, ident: str, args) -> None:
    seen = state(feature, ident)
    if not seen:
        die("register the study first")
    kept, fields = seen["register"], seen["register"]["fields"]
    if seen["result"]:
        die("this study has its result")
    if _voided(feature, ident, kept):
        die("the study or its split changed after it was registered, so it is void: write a new one")
    if seen["looks"] > 1:
        die("the sealed set was scored more than once, so this study settles nothing: a new study with fresh "
            f"test items and 'replaces: {ident}'")
    row = {"verdict": args.verdict}
    if args.verdict == "met":
        if not seen["looks"] and not args.scored_outside:
            die("no scoring of the sealed set is recorded")
        if args.judge not in judges(feature) or args.judge == fields["planner"]:
            die("--judge names who passed it: " + ", ".join(judges(feature)) + ", never its planner")
        value, base = _number(args.value, "--value"), _number(args.baseline_value, "--baseline-value")
        if _number(args.seeds, "--seeds") < float(fields["seeds"]):
            die(f"the study asks for {fields['seeds']} seeds")
        sign = 1 if fields["measure"].endswith("higher") else -1
        kind, bar = fields["bar"].split()
        gain = round(sign * (value - base), 12)
        reached = gain >= float(bar) if kind == "gain" else round(sign * (value - float(bar)), 12) >= 0
        if gain <= 0 or not reached:
            die(f"these numbers do not meet 'bar: {fields['bar']}' against the baseline: not-met or inconclusive")
        row.update(value=value, baseline=base, judge=args.judge)
    add(feature, ident, "result", **row)
    print(f"{ident}: {args.verdict}")


def _unsettled(feature: Path, milestone: str = "") -> list[str]:
    found = [s for s in registered(feature) if not milestone or s["register"]["fields"]["milestone"] == milestone]
    replaced = {s["register"]["fields"].get("replaces") for s in registered(feature) if s["settled"]}
    return [s["id"] for s in found if not s["settled"] and s["id"] not in replaced]


def owed(feature: Path, milestone: str, text: str) -> str:
    """Why a milestone may not close for its studies, "" when it may."""
    mine = [s for s in registered(feature) if s["register"]["fields"]["milestone"] == milestone]
    if not mine and not holding(feature):
        return ""
    open_ = _unsettled(feature, milestone)
    if open_:
        return f"study {', '.join(open_)} of {milestone} has no result that counts"
    if mine or re.search(rf"STUDY\s+{milestone}\s*:\s*N/A\s*,\s*[^\s<]", text):
        return ""
    return f"{milestone} has no settled study and no line 'STUDY {milestone}: N/A, <reason>'"


def branch_owed(branch: str, page: str) -> str | None:
    """Why the features of a branch may not go out: a study without a result that counts."""
    if long_lived(branch):
        return None
    for ledger in ledgers():
        if read_ledger(ledger)["branch"] != branch:
            continue
        feature = ledger.parent.parent
        texts = [p.read_text(encoding="utf-8", errors="replace") for p in (feature / "milestones").glob("*.md")]
        for path in sorted((feature / "milestones").glob("*.md")):
            found = re.search(r"(M\d+\w*)\.md$", path.name)
            why = found and owed(feature, found.group(1), "\n".join(texts))
            if why:
                return f"Branch {branch} cannot go out: {why}. Read {page}"
        if _unsettled(feature):
            return f"Branch {branch} cannot go out: study {', '.join(_unsettled(feature))} is not settled. Read {page}"
    return None


def cmd_study(args) -> None:
    top = home()
    if not top:
        die("not inside a checkout")
    feature = work(top) / args.feature
    if args.action == "register":
        register(feature, args.id)
    elif args.action == "result":
        if args.verdict not in VERDICTS:
            die("the verdict is " + ", ".join(VERDICTS))
        conclude(feature, args.id, args)
    elif args.action == "reopen":
        seen = state(feature, args.id)
        if not seen or not seen["looks"] or seen["result"]:
            die("only a scoring that gave no number is reopened")
        add(feature, args.id, "reopen")
        print(f"{args.id}: reopened, the scoring may run again")
    else:
        seen = state(feature, args.id)
        if not seen:
            die("not registered")
        print(f"{args.id}: runs {seen['runs']}, looks {seen['looks']}, "
              f"result {seen['result']['verdict'] if seen['result'] else 'none'}")
