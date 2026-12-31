"""A made-up five-month run, and what a lead reads after a context reset in it.

    python tests/context/large_run.py [--keep]

Builds 200 briefs, 100 review waves and 40 milestones in a temporary folder, with every file that is read after
a reset as large as `limits.json` allows (the full requirement documents at 56 KB, outside that reading), makes the indexes as records.md says, and fails over a limit. It also
checks that the records a program reads are still in the shipped templates.
"""
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "src" / "core"
ARTIFACTS = CORE / "05-stages" / "artifacts"
LIMITS = json.loads((CORE / "limits.json").read_text(encoding="utf-8"))
FULL = 56000  # the largest requirement documents of real features
FOLDER, RUN, CURRENT = ".marshal", "ORCH-shop-0900", "shop-F08"
FEATURES = [f"shop-F{n:02d}" for n in range(1, 9)]


def put(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


def filled(head, size):
    """`head` padded with plain lines to exactly `size` bytes."""
    body = head + "\n" + "one plain line of this file\n" * (size // 20)
    return body.encode("utf-8")[:size].decode("utf-8", "ignore")


def head(path):
    """The `key: value` lines before the first blank line or heading."""
    keys = {}
    for line in path.read_text(encoding="utf-8").split("\n"):
        if line == "---" and not keys:
            continue
        match = re.match(r"^([\w-]+):[ \t]*(.*)$", line)
        if not match:
            break
        keys[match.group(1)] = match.group(2).strip()
    return keys


def is_open(path):
    return head(path).get("state") != "done"


def title(path):
    for line in path.read_text(encoding="utf-8").split("\n"):
        found = re.match(r"^(?:# |BUSINESS BRIEF BB-\d+ \S )(.*)$", line)
        if found:
            return found.group(1)[:80]
    return path.stem


def index(lines, limit, folder):
    """The open lines that fit, and a count of those that do not."""
    out, used = [], 0
    for number, line in enumerate(lines):
        rest = f"+{len(lines) - number} more open in {folder}\n"
        more_follow = number + 1 < len(lines)
        if used + len(line.encode()) + 1 + (len(rest) if more_follow else 0) > limit:
            out.append(rest)
            break
        out.append(line + "\n")
        used += len(out[-1].encode())
    return "".join(out)


def build(project, briefs=200, waves=100, milestones=40, findings=60):
    base = project / FOLDER
    work, private = base / "work", base / "private"
    files = LIMITS["files"]
    put(base / "project.md", filled("Plan shared: yes", files["projectFacts"]))
    rows = "".join(f"| {name} | feat/{name} | home | {'active' if name == CURRENT else 'queued'} |\n"
                   for name in FEATURES)
    put(private / "runs" / RUN / "board.md", filled(
        f"ORCH: {RUN}\nNOW: §9 walk → 05-stages/step-9-validate.md\nFEATURE: {CURRENT}\n## Portfolio\n{rows}",
        files["board"]))
    for name in FEATURES:
        ids = [f"PRD-{n // 10 + 1}.{n % 10 + 1}" for n in range(100)]
        put(work / name / "feature.md", filled(f"state: open\nrun: {RUN}\n\n# {name}\n" + "".join(
            f"| {i} | the price is changed and shown at once | M01 |\n" for i in ids), files["requirement"]))
        put(work / name / "business.md", filled(f"# {name} business", FULL))
        put(work / name / "requirements.md", filled(f"# {name}\n" + "".join(f"| {i} | BRD-1 |\n" for i in ids), FULL))
        put(work / name / "plan.md", filled(f"# PLAN {name}", files["plan"]))
    for number in range(milestones):
        name = FEATURES[number * len(FEATURES) // milestones]
        state = "open" if number >= milestones - 2 or number % 5 == 0 else "done"
        put(work / name / "milestones" / f"shop-M{number + 1:02d}.md", filled(
            f"state: {state}\n\n# M{number + 1:02d}\n- [ ] M{number + 1:02d}-G01  QA walk", files["milestone"]))
    for number in range(briefs):
        name = FEATURES[number * len(FEATURES) // briefs]
        state = "done" if name < "shop-F06" else "open"
        put(work / "briefs" / f"2026-{number // 40 + 1:02d}-{number % 28 + 1:02d}-b{number:03d}.md", filled(
            f"state: {state}\nfeature: {name}\nid: BB-{number + 1:02d}\n\n"
            f"BUSINESS BRIEF BB-{number + 1:02d} — A shop owner changes price number {number} before opening, "
            "and the counter shows it at once\nEXAMPLE : a repair shop\nBECAUSE : the counter is busy",
            files["brief"]))
    reviews = work / CURRENT / "reviews"
    put(reviews / "ledger.md", "# REVIEWS\nBranch: feat/shop\nKind: feature\nWaiver: none\n"
                               + "".join(f"Unit: unit{n} = app/unit{n}/*\n" for n in range(10)))
    for number in range(waves):
        put(reviews / f"2026-05-01-wave-{number + 1:03d}-unit{number % 10}.md",
            f"kind: wave\nn: {number // 10 + 1}\nscope: unit{number % 10}\ncode: abc123\n"
            f"readers: security P1-shop P2-school\nfaults: {int(number < 90)}\n"
            f"at: 2026-05-01T{number // 60:02d}:{number % 60:02d}:00Z\n"
            f"result: {'FAULTS' if number < 90 else 'CLEAN'}\n")
    for number in range(findings):
        put(reviews / f"2026-05-02-finding-{number:03d}.md", filled(
            f"state: open\nkind: finding\nscope: unit{number % 10}\nseverity: MAJOR\n\n"
            f"# the total on page {number} is wrong after a price is changed twice", files["finding"]))
    make_indexes(project)


def make_indexes(project):
    base = project / FOLDER
    work, out = base / "work", base / "private" / "index"
    files = LIMITS["files"]
    briefs = [p for p in sorted((work / "briefs").glob("*.md"), reverse=True) if is_open(p)]
    briefs.sort(key=lambda p: head(p).get("feature") != CURRENT)
    put(out / "briefs.md", index([f"{head(p)['id']} {title(p)} | {p.name}" for p in briefs],
                                 files["briefsIndex"], "work/briefs/"))
    last, open_findings = {}, []
    records = [(p, head(p)) for p in (work / CURRENT / "reviews").glob("*.md") if p.name != "ledger.md"]
    for path, keys in sorted(records, key=lambda r: (r[1].get("at", ""), r[0].name)):
        if keys["kind"] == "wave":
            last[keys["scope"]] = "green" if keys["result"] == "CLEAN" else "open"
        elif keys["kind"] == "finding" and is_open(path):
            open_findings.append(f"{keys['severity']} {keys['scope']} {title(path)} | {path.name}")
    put(out / f"{CURRENT}-reviews.md", index(
        [f"{scope}: {state}" for scope, state in sorted(last.items())] + open_findings,
        files["reviewsIndex"], f"work/{CURRENT}/reviews/"))
    put(out / "milestones.md", index(
        [p.relative_to(base).as_posix() for p in sorted(work.glob("*/milestones/*.md")) if is_open(p)],
        files["milestonesIndex"], "work/*/milestones/"))


def reading_list(project):
    """(name, bytes, limit) of everything read after a reset."""
    base = project / FOLDER
    work, files = base / "work", LIMITS["files"]
    size = lambda path: path.stat().st_size
    # The router and step files are another slice's: counted at their limit until they are there.
    router, step = CORE / "router.md", CORE / "05-stages" / "step-9-validate.md"
    rows = [
        ("router.md", size(router) if router.is_file() else files["router"], files["router"]),
        ("RESUME.md", size(CORE / "RESUME.md"), files["carryOnStep"]),
        ("step file (at its limit)", max(files["stepFile"], size(step) if step.is_file() else 0), files["stepFile"]),
        ("project.md", size(base / "project.md"), files["projectFacts"]),
        ("board.md", size(base / "private" / "runs" / RUN / "board.md"), files["board"]),
        ("index/briefs.md", size(base / "private" / "index" / "briefs.md"), files["briefsIndex"]),
        ("index/milestones.md", size(base / "private" / "index" / "milestones.md"), files["milestonesIndex"]),
        ("feature.md", size(work / CURRENT / "feature.md"), files["requirement"]),
        ("plan.md", size(work / CURRENT / "plan.md"), files["plan"]),
        ("index reviews", size(base / "private" / "index" / f"{CURRENT}-reviews.md"), files["reviewsIndex"]),
    ]
    milestones = sorted((p for p in work.glob("*/milestones/*.md") if is_open(p)),
                        key=lambda p: -p.stat().st_mtime)[: LIMITS["openMilestones"]]
    return rows + [(p.name, size(p), files["milestone"]) for p in milestones]


def record_faults():
    """What a program reads must still be in what the lead copies."""
    text = lambda name: (ARTIFACTS / name).read_text(encoding="utf-8")
    milestone = text("templates/MILESTONE.template.md")
    wanted = {
        "open box": r"^- \[ \] M<NN>-CHECK\b.*batch check",
        "walk gate": r"^- \[ \] M<NN>-G\d+\s+.*QA walk",
        "scale gate": r"^- \[ \] M<NN>-G\d+\s+.*scale pass",
        "wave gate": r"^- \[ \] M<NN>-G\d+\s+.*green review",
    }
    faults = [f"milestone template lost its {name}" for name, pattern in wanted.items()
              if not re.search(pattern, milestone, re.M)]
    block = re.search(r"^```markdown\n(.*?)^```", text("reviews-ledger.md"), re.S | re.M)
    if not block or not all(f"\n{key}:" in block.group(1) for key in ("Branch", "Kind", "Waiver")):
        faults.append("reviews-ledger.md has no ledger block for `rounds init`")
    if "| MS |" not in text("templates/PLAN.template.md"):
        faults.append("plan template lost its milestone table")
    if not text("templates/FEATURE.template.md").startswith("state: open\nrun: "):
        faults.append("feature template lost its head")
    for path in list(ARTIFACTS.rglob("*.md")) + list((CORE / "05-stages" / "board").glob("*.md")) + [CORE / "RESUME.md"]:
        body = path.read_text(encoding="utf-8")
        if len(body.encode()) > LIMITS["files"]["stepFile"] or len(body.split()) > LIMITS["stepFileWords"]:
            faults.append(f"{path.name} is over the step file limit")
        if re.search(r"Claude|CLAUDE\.md|\.claude\b|SendMessage|TaskStop|AskUserQuestion", body):
            faults.append(f"{path.name} names a tool")
    return faults


def main():
    project = Path(tempfile.mkdtemp(prefix="large-run-"))
    faults = record_faults()
    try:
        build(project)
        rows = reading_list(project)
        total = sum(size for _, size, _ in rows)
        for name, size, limit in rows:
            print(f"{size:>7}  {name}")
            if size > limit:
                faults.append(f"{name}: {size} bytes, limit {limit}")
        print(f"{total:>7}  total (limit {LIMITS['totals']['afterReset']})")
        if total > LIMITS["totals"]["afterReset"]:
            faults.append("the reading after a reset is over its limit")
        work = project / FOLDER / "work"
        named = (project / FOLDER / "private" / "index" / "milestones.md").read_text(encoding="utf-8")
        unnamed = [p.name for p in work.glob("*/milestones/*.md") if is_open(p) and p.name not in named]
        if unnamed:
            faults.append(f"open milestones not named after a reset: {unnamed}")
        if any(name in ("business.md", "requirements.md") for name, _, _ in rows):
            faults.append("a full requirement document is in the reading after a reset")
        for listed, folder, everything in (
                ("briefs.md", work / "briefs", 200),
                (f"{CURRENT}-reviews.md", work / CURRENT / "reviews", 160)):
            lines = (project / FOLDER / "private" / "index" / listed).read_text(encoding="utf-8").splitlines()
            named = [line.rsplit("| ", 1)[1] for line in lines if "| " in line]
            left = re.match(r"\+(\d+) more open", lines[-1])
            open_now = sum(1 for p in folder.glob("*.md") if p.name != "ledger.md"
                           and head(p).get("kind") != "wave" and is_open(p))
            if len(named) + (int(left.group(1)) if left else 0) != open_now:
                faults.append(f"{listed}: listed and counted do not add up to the {open_now} open")
            if any(not is_open(folder / name) for name in named):
                faults.append(f"{listed} lists a closed one")
            if sum(1 for _ in folder.glob("*.md")) < everything:
                faults.append(f"{listed}: the run is smaller than meant")
    finally:
        if "--keep" in sys.argv:
            print(project)
        else:
            shutil.rmtree(project)
    for fault in faults:
        print("FAIL", fault)
    print("ok" if not faults else f"{len(faults)} fault(s)")
    return 1 if faults else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
