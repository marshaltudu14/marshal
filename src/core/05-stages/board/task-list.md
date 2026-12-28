---
id: 05-stages/board/task-list
title: "The task list and the checkpoints of the open milestones"
sections: ["4", "14.5"]
read-when: "When a milestone opens, before each dispatch, when a task is ticked, and when new work arrives mid-milestone."
part-of: orchestrate
---

# The task list and the checkpoints

> **Read when:** a milestone opens, before a dispatch, at a tick, or when new work arrives. Only an open
> milestone has tasks; a queued one is a row in the plan.

## Two copies, one action

- **The built-in task tools** are the list the user can watch. Put feature, milestone, wave, owned paths and
  requirement ids in each task's metadata; use blocked-by for real dependencies only.
- **The milestone file** holds the same list as checkboxes, because the built-in list does not survive a
  restart.

A task is completed and its box ticked **in one step**, the moment your own check of it passes, never on an
agent's word and never in a batch of ticks. Build slices are ticked together when their batch check is
recorded ([`../batch-build-and-check.md`](../batch-build-and-check.md)). Keep `Progress: <done>/<total>` equal
to the boxes. The stop hook counts unticked boxes in the open milestone files.

## Checkpoints

Each open milestone runs one fixed track, shown in its row of the plan:

`DB · SEED · BE · FE · DEV-DONE · QA · SCALE · CLEAN · SUITE · GATE · COMMIT`

`✅` done · `⏳` running · `⬜` not started · `⛔` blocked · `—` not applicable, with the reason in the row.
Flip a mark in place. Once per feature, after the last milestone: integrated pass, review, feature gate,
sync, PR, PR review, merge.

Orders that nothing changes:

- `DEV-DONE` before `QA`; the batch check before `DB`, `BE` or `FE` show done.
- `QA` before `COMMIT`: a reader of a diff cannot see a broken screen.
- A green review before the pull request ([`../review-rounds.md`](../review-rounds.md)).
- `SCALE` before the pull request for every milestone that touched data.

A change that invalidates work (a re-scope, a rebase that moved the ground, a finding that reopens the
build) puts the affected marks back to `⬜`.

## New work while a milestone is open

It takes one of the three dispositions of
[`../artifacts/milestone-file.md`](../artifacts/milestone-file.md). Only work inside this milestone becomes
a task here. Also tasks: every confirmed finding, test failure and merge conflict, every planner question
you owe, every unanswered question to another session.

## → NEXT

Back to the step you are in.

**Back to:** [`../step-4-board-and-tasks.md`](../step-4-board-and-tasks.md) ·
[`../step-6-8-build.md`](../step-6-8-build.md).
