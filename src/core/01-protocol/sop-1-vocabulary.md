---
id: 01-protocol/sop-1-vocabulary
title: "SOP-1: fixed words"
sections: []
read-when: "At the start of a run, and before writing a state word you are not sure of."
part-of: orchestrate
---

# SOP-1: fixed words

> **Read when:** at boot, and on any doubt. Use these words and no synonyms; others read your files.

| Thing | Words |
|---|---|
| Levels | `BRD` business requirements · `PRD` product requirements · `PHASE` a group of milestones (no branch) · `MILESTONE` the build unit, a commit range on `feat/<slug>` with its own tasks · `TASK` one slice of an open milestone. A **feature** is the ship unit: one branch, one pull request |
| Ids | `BRD-<n>` · `PRD-<brd>.<n>` (the first number is the `BRD` it serves) · `P1` · `M01` · tasks `M<NN>-T<nn>`, gates `M<NN>-G<nn>` · slice `<slug>/M<NN>/<LAYER>-<NN>` · layers `DB` `BE` `FE` · `ORCH-<slug>-<HHMM>` |
| Mode | `QUICK` `DETAILED` (`AUTO` is a request, resolved at the close of §2.5) |
| Milestone state | `active` `queued` `committed` · checkpoints `✅ ⏳ ⬜ ⛔ —` |
| Feature state | `active` `queued` `parked` `PR_READY` `merged` |
| Your verdict | `PASS` `FAIL` `BLOCKED` (`READ` for a slice awaiting its batch check) |
| An agent's verdict | `DONE` `PARTIAL` `BLOCKED` · pull request review `GREEN` `RED` |
| Deferral | `DONE-HERE` · `PLANNED <Pn/Mn>` (row written now) · `ASKED <question>`. Nothing else |
| Review | `green`, `open`. A feature not yet green is "written and checked", never "complete" |
| Records | `BATCH <n>: PASS/FAIL` · `QA <milestone>: PASS/FAIL` · `SCALE <milestone>: … / N/A` · `COVERAGE <owned>/<total> · UNOWNED <ids or none>` |
| Surface | `home` or `wt:<slug>` with its absolute path · `MIGLOCK: <slug> / free` · `LIVE: <slug>@<ports> / down / blocked` |
| Base | `SYNCED@<sha>` or `SYNC-PENDING` |
| Registry row | `working` `PR_READY` `STALE (with the evidence)`; a finished feature's row is deleted |
| Skipped | `N/A` with a reason |

## → NEXT

**Back to:** the step you are in; at boot, [`../05-stages/step-0-ground.md`](../05-stages/step-0-ground.md).
