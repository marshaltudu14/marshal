---
id: 05-stages/step-14.7-feature-ship
title: "§14.7 Ship the feature"
read-when: "The feature's last milestone is committed. Once per feature."
part-of: orchestrate
---

# `§14.7` Feature ship

> **Read when:** every milestone is committed and every `PRD-<n>` delivered. **A milestone is a commit, a
> requirements document is one pull request.**

## Before

1. Every milestone in `plan.md` is committed, none active or queued; `COVERAGE` is complete and demonstrated
   against `requirements.md`, read in full; no planned deferral is unbuilt.
2. Every milestone that is not internal has a `PASS` walk. A missing one is walked now.
3. **The integrated walk:** the PRD's journeys end to end across milestone borders on seeded data: state one
   part writes and another reads differently, entry points, doubled screens, rights that compose wrongly.
   `QA <feature> INTEGRATED: PASS — flows · roles · findings`. A fault goes to its milestone as a plan row and
   is built with that milestone's gates.
4. A green review wave on the code that will ship ([`review-rounds.md`](review-rounds.md)).
5. The standing audit over the combined change
   ([`../07-ship/final-acceptance-gate.md`](../07-ship/final-acceptance-gate.md)), and the product and project
   documents updated on the branch.

## Then

[`../07-ship/ship-via-pr.md`](../07-ship/ship-via-pr.md). Its body names every `PRD-<n>` and the milestone
commit ranges; `pr-reviewer` gets the ranges and returns a verdict per milestone.

The green wave is held by the hook; the other preconditions, nobody but you.

## → NEXT

[`../07-ship/ship-via-pr.md`](../07-ship/ship-via-pr.md). Coverage incomplete:
[`step-14.5-reground.md`](step-14.5-reground.md).
