---
id: 05-stages/step-9.5-db-scale
title: "§9.5 Database scale"
read-when: "After the walk passes, for a milestone that touched the schema, a query or a data access path."
part-of: orchestrate
---

# `§9.5` Scale

> **Read when:** the walk passed, for a milestone that touched the schema, a query or a data access path.

**Need:** `§9` passed. **Stop:** data access unchanged: write `SCALE: N/A, <reason>` and go to NEXT.

**Bar:** every added or changed query keeps the same plan and index as its table grows, and its time grows with
the page returned, not with the table. Measured, never argued.

## Do: the ladder

1. Write per table the largest volume one customer realistically reaches, with the reason.
2. Rungs: the fixtures, then the mature workspace ([`step-6.5-seed.md`](step-6.5-seed.md)), then each ten times
   larger in a throwaway database, up to that ceiling.
3. Stop when two rungs ten times apart keep the plan and less than double the time (the higher one at least 100k
   rows and within ten times of the ceiling), at the ceiling, or at the budget. Re-measure only what is not yet
   flat. A path not flat at the end fails.

**Budget:** free disk over three times the load, at most 1.5 GB per run and 10 minutes per rung, one measuring
process with two connections, everything in the foreground with a timeout.

**The throwaway database.** Announce it first. Name it `scale_<feature>_<milestone>`, create it from the
**migrated test template** (never from the shared database, never write synthetic rows there). Drop secondary
indexes while loading, recreate, `ANALYZE`. Measure with `EXPLAIN (ANALYZE, BUFFERS)` (or the database's own
equivalent) through the real services, as the application role with its context set: reads, writes, counts, sorts
and what triggers and policies run. Keep it only while a finding needs it, then drop it and show that no
`scale_%` database, session or loader is left.

**Fails:** a sequential scan or an unusable index on a hot path; a changed plan; `OFFSET` paging, an unbounded
result or count on a growing table; a query per row; an access predicate evaluated per row; a lock that grows
with the table; growth with no retention; a left-over database. Each is a slice, closed by a new plan measured on
the rung where it failed. **Stop:** a schema change is needed: `database-migration-architect`, then schema, seed
and walk again. A design trade-off: [`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md).

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

The Board holds, replaced on rerun: `SCALE M<NN>: ladder <rungs>, stopped <why> · <path> <times> · dropped
(shown)`. Ticking without it is held by the hook.

## → NEXT

[`step-10-cleanup.md`](step-10-cleanup.md).
