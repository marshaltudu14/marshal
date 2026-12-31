---
id: 05-stages/step-6.5-seed
title: "§6.5 Seed data"
read-when: "A milestone's schema is proven, and again before the app is brought up for the look."
part-of: orchestrate
---

# `§6.5` Seed

> **Read when:** after `§6` proves the schema, and before the look.

**Need:** a proven schema, or a new state a user can reach.

## Do

A change to the schema or a new state a user can reach owes seed data: an update to the **project's own seed
script**, committed with the migration, never rows typed by hand or hidden in a test. `N/A` only when the
milestone adds no schema, state or surface.

**It holds:**

- **Every state the walk needs, already set up**, so the walk starts at the feature's own address. Earlier,
  shipped flows are never performed by hand to get there; a state the seed cannot express is a seed defect.
- Every role and scope, one of them refused, ready to sign in.
- Every state of the state machine; empty, one, many (past one page) and the awkward values (longest text, other
  scripts, zero, nulls).
- Earlier milestones' data: the seed is cumulative and safe to run twice.
- Data a person would recognise, so a wrong total can be seen.

**Years of real use.** Every new or changed list, search, report, tile, export, print or job owes a **mature
profile** of the same script (`--profile mature`): one test workspace per app with about ten years of one
realistic customer, computed per table from stated rates, shaped like real life (closed periods, leavers,
corrections, the heavy tail), with the walk's named states layered into it and a fast reload of those alone. It
has its own local database, dropped at the end. Where it would exceed the machine budget, scale all of it by one
stated ratio.

**Stop:** the schema cannot hold a real state: back to `database-migration-architect`.

## Done when

You ran it yourself in the `§6` window and **read what it made**: counts per table against the stated volumes,
one row per state, the refused role present.

## → NEXT

[`step-6-8-build.md`](step-6-8-build.md) (`§7`).
