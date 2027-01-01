---
id: 05-stages/step-8.5-conformance
title: "§8.5 Conformance: built is what was written"
read-when: "A build report comes in, and once when a milestone's last build slice is read."
part-of: orchestrate
---

# `§8.5` Conformance: built is what was written

> **Read when:** a build report comes in, and once when a milestone's last build slice is read.

**Need:** a report, or a milestone's slices all read.

## Do: every report that comes in

1. Take it in: [`../01-protocol/sop-6-gate-record.md`](../01-protocol/sop-6-gate-record.md).
2. Read the diff against its brief and the requirements it delivers, read in `requirements.md` in full.
3. Each `ACCEPTANCE` line `MET`: open the evidence; the named test exists, is in the change and asserts the line.
   Prove one in three yourself, and every ruling and every refused or limited cell of the role matrix.
4. Send back an unticked line, an `N/A` without a reason or evidence you cannot find.
5. For each ruling the slice touched, search the other places of its class; an uncovered one is a new slice.
6. Act on `DECISIONS`, `NOT TRUE ANY MORE`, `RISKS` and `FOR YOU TO RUN`: keep them for the batch check.
7. **Write** the gate record and the slice's line in the milestone file
   ([`artifacts/milestone-file.md`](artifacts/milestone-file.md)); the agent brief and report go once committed.

**Once per milestone:** the conformance table is the `ACCEPTANCE` of the code reader of the review wave
([`review-rounds.md`](review-rounds.md)) or, where a milestone gets no wave of its own, of the server code reader and
the screen code reader. Every gap is mended in this milestone; an unverifiable item gets a test or is walked by hand.

## Done when

No `GAP` is open.

## → NEXT

[`step-6-8-build.md`](step-6-8-build.md): more slices; all in, it sends you to the batch check.
