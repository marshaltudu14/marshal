---
id: 05-stages/step-14.7-feature-ship
title: "§14.7 Ship the feature"
read-when: "The feature's last milestone is committed. Once per feature."
part-of: orchestrate
---

# `§14.7` Feature ship

> **Read when:** the feature's last milestone is committed. Once per feature. **A milestone is a commit, a
> requirements document is one pull request.**

**Need:** every milestone committed and every `PRD-<n>` delivered.

## Do

1. Every milestone in `plan.md` is committed, none active or queued; `COVERAGE` is complete and demonstrated
   against `requirements.md`, read in full; no planned deferral is unbuilt. **Stop:** coverage incomplete: go to
   [`step-14.5-reground.md`](step-14.5-reground.md).
2. Every milestone that is not internal has a `PASS` walk. A missing one is walked now.
3. **The integrated walk:** the PRD's journeys end to end across milestone borders on seeded data: state one part
   writes and another reads differently, entry points, doubled screens, rights that compose wrongly. `QA <feature>
   INTEGRATED: PASS — flows · roles · findings`. A fault goes to its milestone as a plan row and is built with
   that milestone's gates.
4. A green review wave on the code that will ship: [`review-rounds.md`](review-rounds.md).
5. The standing audit over the combined change
   ([`../07-ship/final-acceptance-gate.md`](../07-ship/final-acceptance-gate.md)), and the product and project
   documents updated on the branch.

The green wave is held by the hook on `gh pr create` and `gh pr merge` only; the rest, nobody but you.

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

All five hold.

## → NEXT

[`../07-ship/ship-via-pr.md`](../07-ship/ship-via-pr.md).
