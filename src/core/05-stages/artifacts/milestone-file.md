---
id: 05-stages/artifacts/milestone-file
title: "The milestone file: tasks, deferrals, exit check"
read-when: "A milestone opens, a task passes, unplanned work appears, a finding arrives, and at the exit check."
part-of: orchestrate
---

# `<feature>/milestones/<slug>-M<NN>.md`

> **Read when:** as above. Template: [`templates/MILESTONE.template.md`](templates/MILESTONE.template.md).

One per **active** milestone: brief, tasks, deferrals, definition of done. A queued one is only a plan row. It
is closed (`state: done` in its head) at the reground once its commits are confirmed and everything owed has
moved ([`../board/board.md`](../board/board.md)). Closing it needs the same page looks as committing its row.

## Tasks

`M<NN>-T<nn>` for build, `M<NN>-G<nn>` for gates; the gates of the template are never removed. Tick the moment
it passes **your** gate, here and in the live list in one action
([`../board/task-list.md`](../board/task-list.md)), with `Progress: <done>/<total>`. Each batch has a `CHECK`
task; its slices tick with it.

Before a task is briefed or ticked, read its requirements in `requirements.md`, not their lines in
`feature.md`.

## New work: three dispositions, "later" is not one

| Disposition | Means | Written |
|---|---|---|
| `DONE-HERE` | in this milestone's scope | a task here |
| `PLANNED — M<NN>` | a later milestone | a row in `plan.md`, now |
| `ASKED — question` | a scope or business decision | the board's blocked part |

Work that would stop the milestone being vertical or checkable in one sitting is `PLANNED`.

## Owed and findings

Every finding and owed item (review, QA, test, an agent's `NOT DONE` or `RISKS`, a user question) is a
checkbox line with id, severity, layer and `OPEN → FIXED → VERIFIED` or `DEFERRED → <plan row>`, written the
turn it appears. Ticked only on your own verification. No exit while a line is unticked. A security finding's
line names only its file in `{{folder}}/private/findings/`.

## Done, by slice type

| Slice | Evidence |
|---|---|
| Server | tests first and green for touched files and importers; layering; tenant and right predicates, the empty list written out; error and refusal paths |
| Screens | design rules and guards; loading, empty, error, success; every surface and size of the project's kinds and both themes in the batch look |
| Every further surface | same states, same data sent on each, seen in the look |
| Migration | made as the project facts say, destructive steps guarded, applied locally and verified in the database, order checked at `§12.5` |
| Seed | replays clean; every role (one refused), states, empty, one, many; you read the rows |
| Texts | every document to keep current updated, or `not affected, because …` |

## Exit check (at `§12`)

Every task and gate ticked (`N/A` with reason); every owned `PRD-<n>`, read in `requirements.md`, demonstrated in this milestone's walk;
every deferral in one of the three; nothing half-built that a user can reach; no `TODO`, `FIXME`, `HACK` in the
change. Failing it is finished or re-cut openly, never trimmed to fit.

The records of the batch check, walk, scale and review gates, and a look at every page: held by the hook. The
rest of this check: nobody holds this but you.

## → NEXT

[`../../07-ship/final-acceptance-gate.md`](../../07-ship/final-acceptance-gate.md), then
[`../step-14.5-reground.md`](../step-14.5-reground.md).
