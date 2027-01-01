---
id: 05-stages/step-6-8-build
title: "§6 to §8 Build: database, server, screens"
read-when: "Entering the build of a milestone, and before each layer's wave."
part-of: orchestrate
---

# `§6` to `§8` Build

> **Read when:** entering a milestone's build, and before each layer's wave.

**Need:** branch and tree ready; the slices cut.

## Do

1. **A batch** is one milestone, or the active pair: at most about ten slices or twenty screens. A single fix or
   an emergency is a batch of one. A test run, type check, server start and look cost minutes and most of the
   machine, so code is written first and checked once, at the end.
2. **Order:** database, seed, server, screens ([`../00-core/rules/process-and-phases.md`](../00-core/rules/process-and-phases.md)).
   A layer a milestone does not touch is written `N/A` with the reason.
3. **Foundation first:** what everything stands on (migration, frozen contract, shared page part, rights rule) is
   read whole, applied and tested before the rest is written.
4. **Send** each layer's slices ([`../06-team/wave-dispatch.md`](../06-team/wave-dispatch.md), prompts:
   [`../01-protocol/sop-4-delegation-template.md`](../01-protocol/sop-4-delegation-template.md); a wave of two or
   more shares [`../06-team/agent-channel.md`](../06-team/agent-channel.md)). Judge diffs by
   [`../00-core/rules/craft-and-code.md`](../00-core/rules/craft-and-code.md).
   - Builders at a time on separate paths, as many as the work splits into cleanly; when one hands in, the next
     goes out.
   - A builder runs only the small tests of its own files (no database, no server). It writes all tests and lists
     the rest under `FOR YOU TO RUN`.
   - Readers of **other** features and help texts may run beside the writing. No servers or devices while anyone
     writes.
5. **`§6` Database:** schema, constraints, access rules, indexes, migration files and types. Agents write files
   only. **Prove it on the local database before anything is built on it**, under `MIGLOCK`
   ([`../03-surfaces/miglock-shared-stack.md`](../03-surfaces/miglock-shared-stack.md)): apply, check that the
   tables, constraints, policies, grants and indexes behave, run the narrow schema tests, seed, release.
6. **`§6.5` Seed**, in the same window: [`step-6.5-seed.md`](step-6.5-seed.md).
7. **`§7` Server:** contracts, services, rights, errors against the settled schema, test first (`tdd`, where installed). Screens
   may start once the contract is frozen and gated, not when the server is finished.
8. **`§8` Screens:** built to the settled design and the real contracts, every state handled, no invented visuals.
9. **Each hand-in**, the same turn: [`step-8.5-conformance.md`](step-8.5-conformance.md). Its record says
   `READ, checks at batch <n>`; it may be committed as written, never called done.

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when (`DEV-DONE`)

Every slice read; the seed replays clean; the feature is reachable end to end with no stub or "wired up later"
a user could meet; conformance has no open gap.

## → NEXT

[`batch-build-and-check.md`](batch-build-and-check.md), when every slice is in.
