"""The review waves of a feature: the `rounds` command and who still owes one."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from codestate import code_state
from layout import open_milestones, work
from ledger import (ROUNDS_NEEDED, add_wave, changed_at, counts, ledgers, read_ledger, scope_state,
                    scopes, unowned_files)
from package import core
from pointers import LEDGER, REVIEW, doc
from project import long_lived
from readers import require, session
from repo import git, home, root
from say import die
from sessions import resolve_me
from store import iso


def no_ledger_help(branch: str) -> str:
    return f"Read {doc(LEDGER)} (orch rounds init <feature> --branch {branch}) and {doc(REVIEW)}"


def ledger_template() -> str:
    """The header block of the ledger's page; the page is the one home of its wording."""
    page = core() / "05-stages" / "artifacts" / "reviews-ledger.md"
    text = page.read_text(encoding="utf-8").replace("\r\n", "\n") if page.is_file() else ""
    block = re.search(r"^```markdown\n(.*?)^```", text, re.S | re.M)
    return block.group(1) if block else "# REVIEWS <feature>\nBranch: <branch>\nKind: feature\nWaiver: none\n"

def rounds_verdict(branch: str, ref: str | None = None, known: list[dict] | None = None) -> str | None:
    """Why this branch may not be shipped, or None when it may. `ref`: the commit that would ship, when it is
    not the branch itself. `known`: ledgers already read."""
    if long_lived(branch):
        return None
    ref = ref or (branch if git("rev-parse", "--verify", "--quiet", branch) is not None \
        else f"origin/{branch}")
    state = code_state(ref)
    if state == "" or state is None:
        return None
    every = known if known is not None else [read_ledger(p) for p in ledgers()]
    mine = [one for one in every if one["branch"] == branch]
    if not mine:
        return (f"Branch {branch} changes code and has no review ledger. "
                + no_ledger_help(branch))
    led = max(mine, key=lambda one: changed_at(one["path"]))
    if led["broken"]:
        return (f"The review ledger of {branch} cannot be read ({led['broken'][0][:60]}): {led['path']}. "
                f"Read {doc(LEDGER)}")
    if led["waiver"]:
        return None
    need = ROUNDS_NEEDED[led["kind"]]
    orphans = unowned_files(led, ref)
    if orphans:
        return (f"These changed files of {branch} belong to no unit, so nobody reads them: "
                f"{', '.join(orphans[:5])}. Read {led['path']} and {doc(REVIEW)}")
    owed = [(s, have) for s, have in counts(led, ref) if have < need]
    if not owed:
        return None
    what = "needs a green review wave" + (
        "" if not led["units"] else " (" + ", ".join(s for s, _ in owed) + ")")
    return f"Branch {branch} {what} on the code that would ship. Read {led['path']} and {doc(REVIEW)}"


def ledger_named(name: str) -> Path:
    found = [p for p in ledgers() if p.parent.parent.name == name]
    if not found:
        die(f"no ledger for '{name}'. " + no_ledger_help("<branch>"))
    return max(found, key=changed_at)


def cmd_rounds(args) -> None:
    if args.action == "init":
        if not args.branch:
            die("rounds init needs --branch")
        resolve_me(root(), args.orch)
        top = home()
        if top is None:
            die("not inside a checkout")
        path = work(top) / args.feature / "reviews" / "ledger.md"
        if path.exists():
            die(f"{path} exists already")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(ledger_template().replace("<feature>", args.feature)
                         .replace("<branch>", args.branch).encode("utf-8"))
        print(path)
        return

    path = ledger_named(args.feature)
    led = read_ledger(path)
    if led["broken"]:
        die(f"{path} cannot be read: {led['broken'][0][:80]}")
    ref = led["branch"]
    if args.action in ("record", "reset"):
        named = [u.strip() for u in (args.unit or "").split(",") if u.strip()]
        unknown = [u for u in named if u not in scopes(led)]
        if unknown:
            die(f"no such unit: {', '.join(unknown)}. Known: {', '.join(scopes(led))}")
        held = session()

        def keep(scope: str, row: dict) -> None:
            """A recorded wave uses up the readers sent for its unit."""
            row["agents"] = " ".join(held.sent_for(led["name"], scope)) if held else ""
            add_wave(path, row)

        if args.action == "reset":
            if not args.note:
                die("say what was found: orch rounds reset <feature> \"what\"")
            for scope in named or scopes(led):
                keep(scope, {"n": "-", "scope": scope, "code": scope_state(led, scope, ref) or "-",
                             "readers": args.note, "faults": 1, "at": iso(), "result": "RESET"})
        else:
            if not args.clean and not args.faults:
                die("say the result: --clean, or --faults <n>")
            if args.milestone:
                named = [args.milestone]
            elif not named:
                if led["units"]:
                    die("this feature is read in units: --unit <name> ("
                        + ", ".join(scopes(led)) + ")")
                named = ["feature"]
            if args.clean and len(named) > 1:
                die("a green wave reads one unit: record each on its own")
            if args.faults and named == ["crossing"]:
                die("a fault between pages reopens its units: --unit crossing,<unit>,...")
            readers, carried = args.readers or "", args.carried or ""
            fresh = set(re.findall(r"\bP[123]\b", readers))
            business = fresh | set(re.findall(r"\bP[123]\b", carried))
            if args.clean and not args.milestone and (args.not_read or "").strip().lower() != "none":
                die("a unit with anything unread is not green: say --not-read none once every reader reports all "
                    "of its unit read, else cut the unit in two and read the unread part. "
                    f"Read {doc(REVIEW)}")
            if args.clean and not args.milestone and led["kind"] == "feature":
                crossing = named == ["crossing"]
                if crossing and not re.search(r"backend|frontend|code", readers + " " + carried, re.I):
                    die("the crossing also has a code reader for the seams between units: name it in --readers "
                        "(backend or frontend). "
                        f"Read {doc(REVIEW)}")
                if carried and (crossing or not any(
                        r["scope"] == named[0] and r["result"] != "RESET" for r in led["rows"])):
                    die(f"nothing is carried over into the first wave or into the crossing. Read {doc(LEDGER)}")
                if not fresh or len(business) < 2 or (
                        not crossing and "security" not in (readers + " " + carried).lower()):
                    die("a green wave names security and two business readers (P1, P2, P3) with "
                        "their organizations; angles not read again go in --carried, and a fresh "
                        f"business reader always reads. Read {doc(LEDGER)}")
            if args.clean and not args.milestone and held:
                require(held, led, named[0], carried)
            if carried:
                readers = f"{readers}; carried: {carried}"
            for scope in named:
                state = scope_state(led, scope, ref)
                number = "-" if args.milestone else str(
                    1 + sum(1 for r in led["rows"] if r["scope"] == scope and r["result"] != "RESET"))
                tip = ""
                if args.clean and not args.milestone and all(
                        have >= ROUNDS_NEEDED[led["kind"]] for one, have in counts(led, ref) if one != scope):
                    tip = git("rev-parse", "--verify", "--quiet", ref + "^{commit}") or ""  # all is green on it
                keep(scope, {"n": number, "scope": scope, "code": state or "-", "readers": readers,
                             "faults": args.faults or 0, "at": iso(),
                             "result": "CLEAN" if args.clean else "FAULTS", "tip": tip})
            if not args.milestone and git("status", "--porcelain", "--untracked-files=no"):
                print("orch: note - uncommitted changes are not part of the recorded code",
                      file=sys.stderr)
        led = read_ledger(path)
    need = ROUNDS_NEEDED[led["kind"]]
    words = [(s, "green" if h >= need else "open") for s, h in counts(led, ref)]
    what = ("; ".join(f"{s} {w}" for s, w in words) if led["units"] else
            ("green" if words[0][1] == "green" else "needs a green review wave"))
    print(f"{args.feature}: {what} on branch {led['branch']}  ({path})")


def rounds_owed(features: list[Path], idle: set = frozenset()) -> tuple[list[str], int]:
    """Features of this run that are built and still owe a review, and waves recorded."""
    owed, rows = [], 0
    for feature in features:
        path = feature / "reviews" / "ledger.md"
        led = read_ledger(path) if path.is_file() else None
        rows += len(led["rows"]) if led else 0
        if feature.name in idle:
            continue
        plan = feature / "plan.md"
        landed = plan.is_file() and any(
            "committed" in line and re.search(r"\b[0-9a-f]{7,40}\b", line)
            for line in plan.read_text(encoding="utf-8", errors="replace").splitlines())
        built = not open_milestones(feature) and (landed or any(path.parent.glob("*-wave-*.md")))
        if built and not led:
            owed.append(f"{feature.name}: green review wave owed (it has committed work and no review ledger)")
        if not built or not led or led["waiver"]:
            continue
        if led["broken"]:
            owed.append(f"{led['name']}: the review ledger cannot be read, mend reviews/")
            continue
        need = ROUNDS_NEEDED[led["kind"]]
        for scope, have in counts(led, led["branch"]):
            if have < need:
                label = "" if scope == "feature" else f" {scope}"
                owed.append(f"{led['name']}:{label} green review wave owed (reviews/)")
                break
    return owed, rows
def wave_owed(feature: Path) -> str:
    """The units of a feature whose review wave is not green."""
    path = feature / "reviews" / "ledger.md"
    if not path.is_file():
        return ""
    led = read_ledger(path)
    if led["broken"] or led["waiver"]:
        return ""
    return ", ".join(s for s, have in counts(led, led["branch"]) if have < ROUNDS_NEEDED[led["kind"]])
