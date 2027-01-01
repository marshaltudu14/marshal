---
id: 05-stages/artifacts/role-flow-matrix
title: "role-flow.md: who may do what, and the journeys"
read-when: "Writing it at §2.7, cutting milestones, pasting rows into a build brief, briefing QA, and when a role or journey changes."
part-of: orchestrate
---

# `<feature>/role-flow.md`

> **Read when:** roles, scope or journeys are written or used.

Written with the PRD, before any milestone is cut, by the flow architect and the business planner.

1. **Roles**, refused ones too (signed out, no access, read only, another tenant): how they arrive, the set of
   records they may touch, what they can never do, the permission key.
2. **Capability by screen and role:** `allow`, `deny` or `scoped (how)`. For every `deny` also what the person
   sees and what the server answers when the action is forced.
3. **One journey per working role:** `J-<n> <role>: goal`, the screens in order, what they see, an edge
   (empty, failed, interrupted, no right), the state left and who sees it next. At least one hand-off and one
   recovery journey.

**Done when** every requirement is in a journey, every journey step maps to a requirement and every `allow` is
used by one.

**Used:** each milestone declares the rows and journeys it delivers (unowned rows stop the run); briefs quote
them and every `deny` or `scoped` cell is a test; the seed has a user per role; QA's roles and walk are parts
1 and 3; a finding against a cell is `MATRIX-MISS`; at each reground it is re-read against the merged code.

## → NEXT

Back to [`../step-2.7-prd.md`](../step-2.7-prd.md) or your step.
