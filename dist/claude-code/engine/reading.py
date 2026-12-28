"""What the lead reads after a context reset, and how large it is."""

import sys
from pathlib import Path

import facts as runfacts
import indexes
from facts import Facts
from layout import private, project_file, show
from package import limits
from repo import home, root
from say import die
from sessions import resolve_me


def reading_list(facts: Facts) -> list[tuple[Path, int]]:
    """(file, its limit) for each file to read, in the order to read them. Indexes are made first."""
    files = limits()["files"]
    feature = facts.current_feature()
    indexes.write(facts.home, feature.name if feature else "")
    indexes.milestones(facts.home, facts.features())
    index = private(facts.home) / "index"
    step = facts.step_file()
    wanted = [(facts.steps / "router.md", files["router"]),
              (facts.steps / "RESUME.md", files["carryOnStep"])]
    if step and step != "RESUME.md":
        wanted.append((facts.steps / step, files["stepFile"]))
    wanted += [(project_file(facts.home), files["projectFacts"]),
               (facts.run / "board.md", files["board"]),
               (index / "briefs.md", files["briefsIndex"]),
               (index / "milestones.md", files["milestonesIndex"])]
    if feature:
        wanted += [(feature / "feature.md", files["requirement"]), (feature / "plan.md", files["plan"]),
                   (index / f"{feature.name}-reviews.md", files["reviewsIndex"])]
    wanted += [(p, files["milestone"]) for p in facts.milestones()[:limits()["openMilestones"]]]
    return [(path, limit) for path, limit in wanted if path.is_file()]


def report(facts: Facts) -> tuple[list[str], bool]:
    """(the printed lines, whether every file and the total are within their limits)."""
    lines, total, fits = [], 0, True
    for path, limit in reading_list(facts):
        size = path.stat().st_size
        total += size
        over = size > limit
        fits = fits and not over
        lines.append(f"{size:>7}  {show(path, facts.home)}" + (f"  OVER its limit of {limit}" if over else ""))
    allowed = limits()["totals"]["afterReset"]
    fits = fits and total <= allowed
    lines.append(f"{total:>7}  total (limit {allowed})" + ("  OVER" if total > allowed else ""))
    return lines, fits


def cmd_context(args) -> None:
    r = root()
    oid = args.run or resolve_me(r, args.orch)
    facts = runfacts.of(r, oid)
    if facts is None:
        die(f"no run folder for {oid} under {home()}")
    lines, fits = report(facts)
    print("\n".join(lines))
    if not fits:
        sys.exit(1)


def cmd_index(args) -> None:
    top = home()
    if not top:
        die("not inside a checkout")
    facts = runfacts.of(root(), args.orch or "")
    current = facts.current_feature() if facts else None
    indexes.write(top, current.name if current else "", every=True)
    print(private(top) / "index")
