---
id: 05-stages/artifacts/brd
title: "The business requirement"
read-when: "Writing or changing a feature's business requirements: at §1.5, after the interview, when scope widens, and when the user changes the requirement."
part-of: orchestrate
---

# `<feature>/business.md` (BRD)

> **Read when:** a business requirement is written or changes.

It holds why the feature exists: the problem, the outcome, the personas, one row per requirement (`BRD-<n>`,
priority MUST, SHOULD or COULD, who settled it), out of scope, business rules, business risk. Nothing about
schema, endpoints, screens to build or what happened. Template:
[`templates/BRD.template.md`](templates/BRD.template.md). The requirement is your judged one, not the user's
sentence.

It is written in full, however long; its lines in `feature.md` follow it in the same action
([`00-overview.md`](00-overview.md)).

Ids are permanent: never renumbered or reused; a dead one is deleted.

## A change

The only change that starts at the top, carried down in one action: the BRD (delete what is untrue, never
"changed from"), then which `PRD-<n>` change, appear or die, then which milestones; reset every check the
change invalidated; run the coverage check ([`prd.md`](prd.md)). Large enough to be a new requirement:
[`../step-1.5-business-case.md`](../step-1.5-business-case.md).

**Done when** every requirement is served or marked unowned.

## → NEXT

[`prd.md`](prd.md).
