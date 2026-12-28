---
id: 05-stages/step-6-8-build
title: "§6 to §8 Build: database, server, screens"
read-when: "Entering the build of a milestone, and before each layer's wave."
part-of: orchestrate
---

# `§6` to `§8` Build

> **Read when:** before each layer. How writing and checking are batched:
> [`batch-build-and-check.md`](batch-build-and-check.md).

Order: database, seed, server, screens. A layer a milestone does not touch is written `N/A` with the reason.

## `§6` Database

Schema, constraints, access rules, indexes, migration files and types. Agents write files only. **Prove it on
the local database before anything is built on it**, under `MIGLOCK`
([`../03-surfaces/miglock-shared-stack.md`](../03-surfaces/miglock-shared-stack.md)): apply, check that the
tables, constraints, policies, grants and indexes behave, run the narrow schema tests, seed, release.

## `§6.5` Seed

In the same window: [`step-6.5-seed.md`](step-6.5-seed.md).

## `§7` Server

Contracts, services, rights, errors against the settled schema, test first (`tdd`). Screens may start once the
contract is frozen and gated, not when the server is finished.

## `§8` Screens

Built to the settled design and the real contracts, every state handled, no invented visuals.

## Done: `DEV-DONE`

Every slice read and committed; the seed replays clean; the feature is reachable end to end with no stub or
"wired up later" a user could meet; the batch check passed; conformance has no open gap
([`step-8.5-conformance.md`](step-8.5-conformance.md)).

## → NEXT

Each hand-in: [`step-8.5-conformance.md`](step-8.5-conformance.md). Batch complete:
[`batch-build-and-check.md`](batch-build-and-check.md) §4, which includes
[`step-9-validate.md`](step-9-validate.md).
