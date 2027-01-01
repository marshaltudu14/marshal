---
id: 05-stages/step-1.5-business-case
title: "§1.5 The business case"
read-when: "Every requirement: the first, each added later, and each that changes materially. After §1."
part-of: orchestrate
---

# `§1.5` Business case

> **Read when:** a requirement arrives or changes materially. Never skipped, never merged into the interview.

**Need:** `§1` done.

## Do

1. Dispatch the business planner ([`../01-protocol/sop-4-delegation-template.md`](../01-protocol/sop-4-delegation-template.md))
   with the brief template of [`../01-protocol/sop-10-business-brief.md`](../01-protocol/sop-10-business-brief.md)
   pasted in. Give it: the aim and the open doubts as you judged the message, never the user's sentence as a
   fixed solution; the product document and related paths; what `§1` found (block 5); the features on the Board it
   may collide with; `MODE: DETAILED` unless the user said `quick`. It begins from real working days: who, on
   which device, how often, what goes wrong.
2. **Gate its report.** A failed gate is re-dispatched with precise corrections.
   - Every `ANSWERED` line cites evidence you can check, else move it to `OPEN DECISIONS`; spot-check the ones
     that would change the build.
   - Every rule in `RULES` traces to the document, to shipped behaviour or to a decision the user is about to
     make. An invented rule that passes here looks real for the rest of the session.
   - `CONFLICTS` returns both options with trade-offs and a recommendation: a requirement quietly narrowed to fit
     the document is rejected, as is a report that ignores the document.
   - `FIT` is argued, `WHAT-IFS` ran the list, `SENSITIVE` matches the surfaces `§1` showed, `DOC DRIFT` becomes
     a task.
3. **Write:** one business brief per part, numbered, each a file in `{{folder}}/work/briefs/`; the business
   requirements in the feature's `business.md` ([`artifacts/brd.md`](artifacts/brd.md)) and their ids in its
   `feature.md`.
4. Use it: the gated case is the interview's agenda (`OPEN DECISIONS`) and block 3 of every later brief;
   `RULES`, `WHAT-IFS`, `STATES` and scope are pasted into later prompts; `SENSITIVE` and `FIT` decide `AUTO`
   mode (sensitive or conflicting work is `DETAILED`). The planner is dispatched again whenever a new business
   question appears; there is no point after which you answer one yourself.
5. A case with money, limits, stock, capacity or rights that meet each other over time is lived through before
   anything of it is built: [`simulate.md`](simulate.md).

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

The case is gated and written.

## → NEXT

[`step-2-clarify.md`](step-2-clarify.md), with the gated `OPEN DECISIONS`.
