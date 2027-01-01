---
id: 05-stages/step-2.7-prd
title: "§2.7 The product requirements"
read-when: "§2.5 has closed, before any milestone is cut."
part-of: orchestrate
---

# `§2.7` Requirements

> **Read when:** `§2.5` closed. Never skipped: without requirement ids nothing can be checked for coverage.

**Need:** `§2.5` done.

## Do

1. Dispatch in parallel, then reconcile yourself: the business planner (requirements, acceptance criteria, the map
   from business requirements), the flow architect (flows, states, entry points, the empty, failed, partial and
   signed-out cases), the contract architect (only which requirements shape a contract). A flow without a
   requirement, or a requirement in no flow, is a gap to close now.
2. **Write** `<slug>-F<NN>/requirements.md` (the PRD) in the shape of [`artifacts/prd.md`](artifacts/prd.md),
   every requirement id in the short entrance `feature.md`, and `<slug>-F<NN>/role-flow.md`
   ([`artifacts/role-flow-matrix.md`](artifacts/role-flow-matrix.md)): every role, refused ones too, what each
   may do, one journey per working role with a hand-off and a recovery.
3. Cite the rulings that touch the feature; append new ones, and any decision that must hold on several screens
   ([`artifacts/standing-rulings.md`](artifacts/standing-rulings.md)).
4. **Stop:** a requirement cannot be made checkable:
   [`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md) first.

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

- Every `BRD-<n>` is served by a `PRD-<n>`, and every `PRD-<n>` cites one and names the person and day it
  serves.
- Every `PRD-<n>` has an acceptance criterion you could demonstrate on screen.
- Open questions are answered or on the Board with who must answer.
- `COVERAGE: 0/<total> PRD ids owned` is written.

## → NEXT

[`step-3-plan-and-delegation-map.md`](step-3-plan-and-delegation-map.md).
