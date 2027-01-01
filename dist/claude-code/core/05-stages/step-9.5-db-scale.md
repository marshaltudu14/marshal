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

## Do

Each domain taken says how its data is grown and what fails: `orch roster <domain>` lists its scale pages. Read
them and follow them. A domain without one owes nothing here.

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

The Board holds, replaced on rerun: `SCALE M<NN>: ladder <rungs>, stopped <why> · <path> <times> · dropped
(shown)`. Ticking without it is held by the hook.

## → NEXT

[`step-10-cleanup.md`](step-10-cleanup.md).
