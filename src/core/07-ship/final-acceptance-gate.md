---
id: 07-ship/final-acceptance-gate
title: "§12 The acceptance gate"
read-when: "A milestone's targeted tests are green, and again over the whole feature before it ships."
part-of: orchestrate
---

# `§12` Gate

> **Read when:** a milestone's targeted tests are green, and again over the whole feature before it ships.

**Need:** the milestone looks done. It is yours: **a box is green only because you checked it.** A report that is
your only evidence is not evidence. The same in every mode.

## Do

1. The exit check of the milestone file
   ([`../05-stages/artifacts/milestone-file.md`](../05-stages/artifacts/milestone-file.md)).
2. **Business:**
   - Acceptance lines met, checked against `requirements.md` read in full; every brief's `PROOF` played through;
     the planner's rules, what-ifs, states, data history, scope out and retirements walked line by line against
     the change.
   - No rule in the code was invented: each traces to a gated case, a checked answer or the user's decision (read
     the builders' assumptions). Overridden objections are recorded.
   - Product document and behaviour agree; every opportunity proposal has a disposition; what serves no working
     day is gone.
3. **Product:**
   - The `QA` record is `PASS` from your own reading, with roles, devices and seeded data; the servers are down.
     `N/A` only where nothing reachable changed.
   - Seed, scale record (or `N/A` with reason), edge cases (network lost, refresh, two at once, partial success,
     stale data, abuse), every failure recoverable, public pages' speed and search.
4. **Standing audit over the change** ([`../01-protocol/sop-8-standing-audit.md`](../01-protocol/sop-8-standing-audit.md)):
   what breaks first at 100 times; rights enforced on the server; migrations reviewed and not applied to any
   deployed database; tests present, with each omission named; no dead code, placeholders or grown files.
5. **Records and machine:**
   - Agents changed nothing outside their tree; `Base sync` is current and checked after syncing; claims and
     messages answered; `MIGLOCK` free.
   - Targeted tests green, run by you; documents to keep current updated or `not affected, because …`; run files
     say only what is true now; `COVERAGE` honest; no unticked finding; the commit holds this milestone's paths
     only.
   - Feature scope only: a green review wave (`orch rounds show`).
6. Anything red goes back and round again. Green, for a milestone: commit by owned path in small conventional
   commits, on the feature's branch (never partial or failing work).

**Stop:** this pass was over the whole feature: go to
[`../05-stages/step-14.7-feature-ship.md`](../05-stages/step-14.7-feature-ship.md).

## Done when

Every box is checked by you and the milestone is committed.

## → NEXT

[`../05-stages/step-14.5-reground.md`](../05-stages/step-14.5-reground.md).
