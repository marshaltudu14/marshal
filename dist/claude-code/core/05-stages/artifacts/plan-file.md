---
id: 05-stages/artifacts/plan-file
title: "plan.md: phases, milestones, order"
read-when: "Cutting the plan at §3, cutting it again at a reground, and on any change of plan."
part-of: orchestrate
---

# `<feature>/plan.md`

> **Read when:** the plan is cut or changed. Template: [`templates/PLAN.template.md`](templates/PLAN.template.md).

A **phase** only groups. A **milestone** is the build unit: a commit range on `feat/<slug>`, no branch and no
pull request of its own. One requirements document is one pull request.

Cut and re-cut it from `requirements.md` and `business.md` read in full, never from the lines of `feature.md`.

## A good milestone

1. **Vertical:** database, seed, server and screens in one. Only groundwork that nothing shipped refers to may
   have no screen, declared in its brief.
2. Small enough to check and review in one sitting.
3. Owns its `PRD-<n>` outright, demonstrable at its commit.
4. The product makes sense with its commits and nothing after: it can be reverted alone.

## Order

- `M<n>` depends only on lower numbers. Each edge is `MANDATORY` (cannot start without it) or `PARTIAL` (one
  task waits: `STARTS AFTER <task>`), with one clause of reason; an edge you cannot justify is a wrong cut.
- Pull shared blockers (schema, contracts, rights, tokens) into the earliest milestones, riskiest first, so
  later ones are wide: name each queued milestone's likely wave 1 and move what an earlier one could settle.
- Cut neighbours so they can run as a pair ([`concurrent-milestones.md`](concurrent-milestones.md)).
- Audit repairs of existing flows are `M1`.
- Map surfaces: which milestones touch each, the highest closes it.

## Holds

`ACTIVE:` and `SEAT 2:` lines; per milestone `Owns PRD`, `Needs`, `QA` (`OWN`, `OWN + closing <surface>`,
`N/A — internal`, never blank), state (`active`, `queued`, `committed` with range); the dependency and surface
ledgers and the open-set ledger.

Rewritten whole, never appended; what a change made untrue is deleted. Uncommitted milestones may be
renumbered. Every `PLANNED` deferral is a row before work goes on.

**Done when** coverage is complete ([`prd.md`](prd.md)).

## → NEXT

[`milestone-file.md`](milestone-file.md), from
[`../step-4-board-and-tasks.md`](../step-4-board-and-tasks.md).
