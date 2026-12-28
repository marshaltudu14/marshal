---
id: 05-stages/step-8.5-conformance
title: "§8.5 Conformance: built is what was written"
read-when: "A build report comes in, and once when a milestone's last build slice is read."
part-of: orchestrate
---

# `§8.5` Conformance

> **Read when:** a builder hands in, and when a milestone is complete.

## Every report that comes in

1. Read the diff against its brief and the requirements it delivers, read in `requirements.md` in full.
2. Each `ACCEPTANCE` line `MET`: open the evidence; the named test exists, is in the change and asserts the
   line. Prove one in three yourself, and every ruling and every refused or limited cell of the role matrix.
3. Send back an unticked line, an `N/A` without a reason or evidence you cannot find.
4. For each ruling the slice touched, search the other places of its class; an uncovered one is a new slice.
5. Act on `DECISIONS`, `NOT TRUE ANY MORE`, `RISKS` and `FOR YOU TO RUN`: keep them for the batch check.

Written: the gate record ([`../01-protocol/sop-6-gate-record.md`](../01-protocol/sop-6-gate-record.md)) and the
slice's line in the milestone file; the agent brief and report go once committed.

## Once per milestone

The conformance table (every matrix cell, journey step, ruling, acceptance line and screen-data row with its
enforcing code and test) is filled by the code reader of the review wave
([`review-rounds.md`](review-rounds.md)) or, where a milestone gets no wave of its own, by
`backend-reviewer` and `frontend-reviewer` reading only:

```
ITEM | MET / GAP / UNVERIFIABLE | file:line or test | note
```

`MET` without a place is `UNVERIFIABLE`. Every gap is mended in this milestone; an unverifiable item gets a
test or is walked by hand.

**Done when** no `GAP` is open.

## → NEXT

More slices: [`step-6-8-build.md`](step-6-8-build.md). All in:
[`batch-build-and-check.md`](batch-build-and-check.md) §4.
