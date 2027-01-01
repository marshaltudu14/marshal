---
id: 05-stages/step-1-explore
title: "§1 Explore before asking"
read-when: "After §0.5, before you ask the user a single question."
part-of: orchestrate
---

# `§1` Explore

> **Read when:** after `§0.5`, before any question to the user.

**Need:** the message judged ([`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md)).

## Do

1. Read-only, yourself or with read-only agents in one parallel wave: the code, the data layer and contracts,
   the real user journey, the business rules, the existing tests, and the live database read-only (local
   migrations are not production).
2. A collision with work in flight:
   [`../02-coordination/decisions-and-contracts.md`](../02-coordination/decisions-and-contracts.md), then go on.

**Domains:** run `orch domains`, take those the requirement needs (`software`, and any other), write `domains:` in
the feature's head and one line why on the Board. A domain that holds a study: [`study.md`](study.md).

## Done when

What is left to ask cannot be answered from any of these. The findings go into block 5 of the planner's brief.

## → NEXT

[`step-1.5-business-case.md`](step-1.5-business-case.md), always.
