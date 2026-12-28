---
id: 02-coordination/decisions-and-contracts
title: "Shared surfaces: claims and rulings"
read-when: "Before a feature's first dispatch, at §4 to name the shared surfaces, and when a ruling binds other sessions."
part-of: orchestrate
---

# Claims and rulings

> **Read when:** before a feature's first dispatch, or when a decision outlives its feature.

## Surfaces many features touch

Find this repository's in its own layout. They fail silently:

- schema, migrations and anything replaced in place (functions, views, seeds): two branches revert each
  other without an error;
- shared types, contracts and generated code: a clean merge can still be wrong;
- index, route and registration files;
- package manifests, lock files, build configuration;
- sign-in and middleware, routing, core utilities, shared components, deployment configuration.

## Claims

What git cannot show: two features that merge cleanly and are wrong together. Claim before you dispatch:

```
orch claim route //gallery "replacing /samples"
orch claim contract "api.workspace.*" "reshaping the router"
orch claim identifier "reserved-slugs" "adding entries"
```

A claim lives as long as its branch. A contested one is a `CONFLICT` message and a decision, never a race to
merge. When overlap is real: record it, read the other's intent, compose instead of competing, and test the
**combined** behaviour.

## Rulings that bind every session

`orch decide <scope> <text>` records and announces one; `orch decisions` at §0.5 binds you. It is a holding
place: once the repository's own documents say it, `orch promote <n>` removes it.

## → NEXT

Run `orch overlap` and treat a hit as blocking: [`phases/a-e-start.md`](phases/a-e-start.md). Write the
surfaces on the Board: [`../05-stages/step-4-board-and-tasks.md`](../05-stages/step-4-board-and-tasks.md).
