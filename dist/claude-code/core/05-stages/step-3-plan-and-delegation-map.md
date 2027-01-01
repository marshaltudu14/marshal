---
id: 05-stages/step-3-plan-and-delegation-map
title: "§3 Break down: phases, milestones, slices"
read-when: "The PRD is gated. Nothing is built before this is done."
part-of: orchestrate
---

# `§3` Breakdown

> **Read when:** the PRD exists. Nothing is built before this is done.

**Need:** the gated PRD.

## Do

1. When existing flows are touched, first audit them (`qa-technical-validator`, `security-auditor` on sensitive
   surfaces) and plan the repairs before new work, usually as `M1`.
2. Cut the PRD (`requirements.md`, read in full) into ordered phases and milestones
   ([`artifacts/plan-file.md`](artifacts/plan-file.md)). Each milestone is vertical, shippable and small enough to
   check in one sitting; every `PRD-<n>`, matrix row and journey belongs to exactly one.
3. Order them so blockers (schema, contract, rights, design tokens) come early and two can be open together
   ([`artifacts/concurrent-milestones.md`](artifacts/concurrent-milestones.md)).
4. Planners and architects run in parallel and are gated one by one
   ([`../06-team/roster.md`](../06-team/roster.md)). Where rules, money or capacity meet over time, or two such
   plans compete, play it out first: [`simulate.md`](simulate.md).
5. Write slices for the **first milestone or pair only**; the next is planned on the merged code. A slice:
   - One layer (`DB`, `BE`, `FE`), one wave, the paths it owns, an id `<slug>/M<NN>/<LAYER>-<NN>`, its agent,
     its input, its deliverable, its acceptance lines, the person and day it serves. A slice spanning layers is
     split. Two slices sharing a path are cut again.
   - Wave 1 holds only what blocks: migration, frozen contract, tokens, rights boundary. Once the contract is
     frozen, server and screen slices share a wave ([`../06-team/wave-dispatch.md`](../06-team/wave-dispatch.md)).
   - For every screen, one row per field and action: where the value comes from and who produces it. A field
     without a producer is a missing slice. The table goes into both sides' briefs.
   - The contract is complete before server and screens build at once.
   - List what is removed because nobody needs it.
6. **Stop:** a spec hides a business question:
   [`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md).

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

`COVERAGE: <n>/<n> PRD ids owned · UNOWNED: none`; every milestone has its `QA` column (`OWN`,
`OWN + closing <surface>`, `N/A — internal`); dependencies are marked `MANDATORY` or `PARTIAL`; the first
milestone's slices have waves and paths.

## → NEXT

[`step-4-board-and-tasks.md`](step-4-board-and-tasks.md).
