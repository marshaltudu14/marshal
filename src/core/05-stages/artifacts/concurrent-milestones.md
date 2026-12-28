---
id: 05-stages/artifacts/concurrent-milestones
title: "Two milestones at a time"
read-when: "Cutting the order at §3, opening any milestone, when a seat is free, and when two open milestones clash."
part-of: orchestrate
---

# Two milestones at a time

> **Read when:** as above.

**Two active milestones is the default and the most.** While one is checked, walked or mended, the other is
built. One is the exception, with its reason in `SEAT 2:`. A milestone's gates delay its commit, never the
other seat.

## The pair test

Seat 1 is the lowest-numbered ready milestone (every `MANDATORY` need committed, or met by a frozen and tested
contract). Seat 2 is the next ready one that passes all:

- neither needs the other's unfrozen output (a single task may wait: `STARTS AFTER`);
- owned paths do not overlap, registries and generated types included;
- at most one writes schema, or its first database task waits for the other's;
- one is named owner of the warm test runner;
- neither changes a shared surface the other reads, unless it owns it;
- you can say in one line what the pair shortens.

No pass: seat 2 stays empty with the failing condition; try again at every returning wave and reground.
"Waiting for the other's QA" is never a failing condition. Research and design for a queued milestone needs no
seat.

## While two are open

Each has its own file, waves, gates and commit; a milestone never borrows the other's evidence. One database
writer, one test run at a time, one look for both when both are written. A red in the other's files is noted
`SIBLING-OWNED` and left to it.

**Shared files** have one owner. The other writes a hand-off row (`file · change · owner · after <task>`);
only a one-line addition may be applied by the requester, and it says so. More than that means the cut was
wrong.

**Commits** are by owned path (`git add <paths>`, read `git diff --cached --stat`), never a commit holding
both. After one commits, reground re-checks the other against it and refills the seat. Migrations are
restamped for the whole branch at once.

## A clash

The clashing task pauses, the other goes on; never stash, reset or edit the other's file. Sequence, hand off or
re-cut. If they keep colliding, fall back to one: the higher number stops at a building state and does only
work outside the contested paths until the other commits.

## The ledger in `plan.md`

```
## Open set
| Seat | MS | Owns | Needs | Hand-offs | Test runner | QA queue | State |
## Migration queue
1. <task> — <what> — running | waiting
```

## → NEXT

[`plan-file.md`](plan-file.md); at a reground [`../step-14.5-reground.md`](../step-14.5-reground.md).
