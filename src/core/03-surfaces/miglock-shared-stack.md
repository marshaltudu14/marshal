---
id: 03-surfaces/miglock-shared-stack
title: "The shared local stack and the MIGLOCK lease"
read-when: "Before applying a migration, writing in the migration folder, replaying the seed or serving a feature live, and when two milestones are paired."
part-of: orchestrate
---

# The shared local stack: the `MIGLOCK` lease

> **Read when:** before any of those four, every time. How this repository starts, applies and verifies:
> `{{folder}}/project.md`. No database: write `N/A, because…`; the lease then guards only shared
> generated folders.

Wherever a step says database, schema, migration, seed or `MIGLOCK`, it applies where the project has them,
and there as strictly.

**One local stack, and every worktree and session resolves to it.** It holds the user's own data and every
unmerged migration. `orch lock acquire MIGLOCK` is a **writer seat**, never a reset: it protects the
migration folder and the order migrations reach the database. A migrator that works from a high-water mark
silently skips whatever sorts below what another branch applied.

## Taking it

1. `orch drain`, `orch status`: who holds it, who waits.
2. `orch lock acquire MIGLOCK`, or queue and keep building against mocks. Never `--force` it.
3. **Announce before applying** (`orch send ALL FYI`), so a session whose migration sorts earlier can go
   first.
4. Check that the migration folder has no modified or untracked file, and that yours sort above the base's
   newest (restamp right before the merge, as the project facts say; a
   local database that ran the old stamps is not reset: prove the new ones on a fresh test database).
5. Read the SQL: a truncate, a new NOT NULL on filled rows or a narrower check can lose local data.
6. Apply forward only, from the feature's tree, with the project's own migrator.
7. **Verify against the database, never the migrator's output.**
8. Release the moment the apply and its proof end, also on failure. Never hold it across a fix loop, a
   review or a pause.

## When

| Window | When | Covers |
|---|---|---|
| Schema proof | right after the schema wave | apply, prove the behaviour, release |
| Live | the look of a batch | apply what is pending, serve, look, stop, release |
| Targeted tests | `§11` | apply what is pending, replay the seed, release |

## Rules

- The lease is assigned by you from the Board, first ready first served; agents never take it and never
  change the stack (no lifecycle command, no apply). Say so in every brief. Reading status, logs and data,
  and writing data through the UI, is allowed.
- Nobody resets the stack, removes its volumes or drops its data.
- Type checks, lint, unit tests and test-database runs need no lease (test runs take test slots).
- Prove access rules as the application's own role, never as a superuser.
- The local stack is not production: never state a deployed fact from it.
- Deployed databases are never changed by hand:
  [`../00-core/rules/git-and-release.md`](../00-core/rules/git-and-release.md).
- Two active milestones share the one seat: the migration queue in `plan.md` orders them.

## → NEXT

Release, then back: [`../05-stages/step-6-8-build.md`](../05-stages/step-6-8-build.md),
[`live-app-and-browser.md`](live-app-and-browser.md) or
[`../05-stages/step-11-targeted-tests.md`](../05-stages/step-11-targeted-tests.md).
