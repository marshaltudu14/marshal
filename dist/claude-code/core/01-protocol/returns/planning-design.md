---
id: 01-protocol/returns/planning-design
title: "Return format: planning and design agents"
sections: []
read-when: "Writing block 10 for a planner, and when its specification comes back."
part-of: orchestrate
---

# Return: planning and design

> **Read when:** Writing block 10 for a planner, and when its specification comes back.

For `ux-flow-architect`, `ui-architect`, `architect-tech-lead`, `database-migration-architect`,
`design-director`. They run no tests.

```
DELIVERABLE : <what was produced, in one line>
MODE        : QUICK | DETAILED
SKILLS USED : <names, or N/A - reason>
BRIEFS      : <every choice a person would notice, as a business brief>   (or NONE)
FILE PLAN   : <new module> - <what lives there> - <what imports it>
              <or: extends <path> - why it belongs to that file's one job>
SUPERSEDES  : <path or symbol retired> - <replacement> - delete, do not deprecate   (or NONE)
TEST PLAN   : <happy, error, edge, boundary and rights cases>
ASSUMPTIONS : <where the brief was silent>   (or N/A)
OPEN ISSUES : <what the lead must decide>   (or N/A)
HANDOFF TO  : <which agent, and what it needs>
VERDICT     : DONE | PARTIAL | BLOCKED - <one sentence>
```

Lines of a trade, after `BRIEFS`:

| Agent | Lines |
|---|---|
| `architect-tech-lead` | `CONTRACT : FREEZABLE \| EXPLORATORY - unknowns` |
| `database-migration-architect` | `RISK FLAGS : destructive, locking, multi-step, backfill, alters a table production reads, or NONE` |
| `design-director` | `DISPATCH : EXTENDING COMMITTED DESIGN \| NEW OR REPLACED` |
| `ux-flow-architect`, `ui-architect` | `REUSED : existing flows, screens or components by path` · `STATE MATRIX : per screen, with triggers` |

An `ASSUMPTIONS` or `OPEN ISSUES` line that is really an undecided business rule is a `FAIL` and goes to
`business-planner`. `SUPERSEDES: NONE` on a plan that replaces behaviour must say what survives and why.

## → NEXT

**Back to:** [`../sop-6-gate-record.md`](../sop-6-gate-record.md). Contract complete and frozen:
[`../../05-stages/step-4-board-and-tasks.md`](../../05-stages/step-4-board-and-tasks.md).
