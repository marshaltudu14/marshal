---
id: 05-stages/step-2.7-prd
title: "§2.7 The product requirements"
read-when: "§2.5 has closed, before any milestone is cut."
part-of: orchestrate
---

# `§2.7` Requirements

> **Read when:** `§2.5` closed. Never skipped: without requirement ids nothing can be checked for coverage.

## Do

In parallel, then reconcile yourself: `business-planner` (requirements, acceptance criteria, the map from
business requirements), `ux-flow-architect` (flows, states, entry points, the empty, failed, partial and
signed-out cases), `architect-tech-lead` (only which requirements shape a contract). A flow without a
requirement, or a requirement in no flow, is a gap to close now.

## Written

- `<slug>-F<NN>/requirements.md` (the PRD) in the shape of [`artifacts/prd.md`](artifacts/prd.md), and every
  requirement id in the short entrance, `feature.md`.
- `<slug>-F<NN>/role-flow.md` ([`artifacts/role-flow-matrix.md`](artifacts/role-flow-matrix.md)): every
  role, refused ones too, what each may do, one journey per working role with a hand-off and a recovery.

## Done when

- Every `BRD-<n>` is served by a `PRD-<n>`, and every `PRD-<n>` cites one and names the person and day it
  serves.
- Every `PRD-<n>` has an acceptance criterion you could demonstrate on screen.
- The rulings that touch the feature are cited, new ones appended
  ([`artifacts/standing-rulings.md`](artifacts/standing-rulings.md)).
- Open questions are answered or on the Board with who must answer.
- `COVERAGE: 0/<total> PRD ids owned` is written.

## → NEXT

[`step-3-plan-and-delegation-map.md`](step-3-plan-and-delegation-map.md). A requirement that cannot be made
checkable: [`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md) first.
