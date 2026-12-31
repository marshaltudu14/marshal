---
id: 05-stages/step-14.5-reground
title: "§14 Commit a milestone and reground (§14.5)"
read-when: "A milestone passed its exit gate, and before anything is planned or briefed on the next one."
part-of: orchestrate
---

# `§14.5` Reground

> **Read when:** right after a milestone's commit, before anything is planned or briefed on the next one. The code
> is no longer the one the plan was cut against.

**Need:** a milestone committed.

## Do

1. **Confirm the commits** are on the feature branch (look, not the exit code). The branch and tree stay.
2. **Read the committed diff yourself** over what the next milestone touches. Send an exploring agent only for a
   named unknown (a surface never read, an unexpected blast radius, other sessions' merges).
3. **Cut the rest of the plan anew** against it: does the next scope still make sense; does the PRD
   (`requirements.md`, read in full) need something no remaining milestone covers; is every planned deferral a
   row; which milestone now closes each surface; each `QA` column.
4. **Coverage gate:** `COVERAGE: <owned>/<total> · UNOWNED: <ids>`. Anything unowned, or committed and never
   demonstrated, gets a milestone or goes to the user. Never a note.
5. **Registers:** re-read `role-flow.md` and the rulings (`work/decisions/`) against what merged; every ruling or
   matrix miss gets a guard or a reason. What no one needs on a real day becomes a removal task.
6. **The other open milestone:** update its brief, paths, contracts and queues
   ([`artifacts/concurrent-milestones.md`](artifacts/concurrent-milestones.md)).
7. **Fill the free seat:** the lowest queued milestone that passes the pair test, with a new milestone file and
   task list cut into waves; else write the failing condition in `SEAT 2:`.
8. **Clean:** write the commit range on the milestone's plan row, move what is owed into the plan, close the
   milestone file (`state: done`), delete its old tasks, agent briefs and reports
   ([`board/board.md`](board/board.md)).
9. **Keep what it taught:** write or replace the project skill owed
   ([`../01-protocol/sop-12-skills.md`](../01-protocol/sop-12-skills.md)) and tell the user; run `orch lesson
   check` ([`../01-protocol/sop-11-lessons.md`](../01-protocol/sop-11-lessons.md)).

A milestone with a page unlooked cannot be closed: held by the hook. The rest: nobody holds this but you.

**Stop:** milestones remain: go to [`step-6-8-build.md`](step-6-8-build.md). The requirement itself moved: go to
[`step-1.5-business-case.md`](step-1.5-business-case.md).

## Done when

Written: `§14.5: M<n> committed <sha>..<sha> · plan <unchanged | re-cut: why> · COVERAGE · opening M<n> · seat`.

## → NEXT

[`step-14.7-feature-ship.md`](step-14.7-feature-ship.md), after the last milestone.
