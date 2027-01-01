---
id: 05-stages/step-9-validate
title: "§9 The live QA walk"
read-when: "A milestone's types and tests are green in the batch check. Also when cutting milestones, for the QA column."
part-of: orchestrate
---

# `§9` Walk

> **Read when:** types and tests are green in the batch check. Also when cutting milestones, for the QA column.

**Need:** the batch check at its look. No pull request without this walk and a green review wave.

## What this walk covers

Every milestone walks the flows, roles and states **it** adds or changes, before it commits; a walk is never
deferred to a later one. The last milestone touching a surface also walks the finished surface. It is walked on
every surface of the project's kinds, or with no screen on `use`: run it as its user does (the command with good
and bad input, a small program that calls it, the game played), where "route" below reads as that act. Each
kind's `checked` and `proofs` (`domain.json`) are owed here; the requirements are read in `requirements.md` in
full. Only a milestone with nothing reachable changed (no route, right, state, text or data) writes `QA: N/A —
internal, reason`. In doubt it is walked.

## Do

1. Bring the app up and seed it ([`../03-surfaces/live-app-and-browser.md`](../03-surfaces/live-app-and-browser.md),
   [`step-6.5-seed.md`](step-6.5-seed.md)). Every route must open directly, by a role that exists.
2. Walk it yourself, or give the whole walk, every surface, to one `qa-technical-validator`: never both, never
   split by device. Its brief has the live addresses, a `ROLES` list with a sign-in per role (refused ones too), a
   `SEEDED STATE` list (which id reaches each state), the journeys of `role-flow.md`, the rulings for these
   screens, `DESIGN BAR: compare each screen with its siblings and judge it as a paying customer`, `COPY BAR: any
   text a customer would not understand or that speaks of how it was built is a finding`, and the project's UI
   checklist (the agent's own eight checks where there is none).
3. On the mature data: go to the last page, sort and filter the biggest column, search for many and for one,
   export and print a large record, as the widest and the narrowest role. Judge behaviour, not speed (speed is
   `§9.5`); a page that never finishes is a finding.
4. **You also look at the screens**: forms, pages with several sections, dialogs with long lists, print previews.
5. **Judge.** A report without a role matrix, a `UI/UX` line per screen and live evidence (addresses loaded,
   pictures) is sent back. Each finding is confirmed or dismissed with a reason, and tagged `NEW`, `RULING-MISS`
   (then add a guard, [`artifacts/standing-rulings.md`](artifacts/standing-rulings.md)) or `MATRIX-MISS`. A design
   fault is a fault. A fault older than this change is yours too. A `SEED GAPS` entry is a seed defect: mend the
   seed and send QA to the unwalked states.
6. Each confirmed bug gets a regression test. What code cannot prove (clicks, focus, layout, sizes, scrolling,
   timing) is looked at again live; the rest is proven by test and reading.
7. Ask yourself what no reader reports: what breaks first at 100 times the rows, who can reach this who should
   not, what did it replace and where did that go
   ([`../01-protocol/sop-8-standing-audit.md`](../01-protocol/sop-8-standing-audit.md)).
8. Stop servers and release `MIGLOCK` as soon as the walk returns, also when it failed. The pictures stay in the
   scratch folder until the unit is reviewed green.

**Stop:** a question of intent: [`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md).

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

The Board holds, replacing the last one for this milestone:

```
QA M<NN>: PASS — routes · roles (refused too) · devices · seeded states · MATURE: volumes · console,
network · findings <n>, mended and tested · not walked: <what, why>
```

`FAIL` or no record means no pull request. A tick without the record: held by the hook; the walk itself: nobody
holds this but you.

## → NEXT

[`batch-build-and-check.md`](batch-build-and-check.md), to mend and close the batch.
