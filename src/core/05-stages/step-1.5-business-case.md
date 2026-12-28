---
id: 05-stages/step-1.5-business-case
title: "§1.5 The business case"
read-when: "Every requirement: the first, each added later, and each that changes materially. After §1."
part-of: orchestrate
---

# `§1.5` Business case

> **Read when:** a requirement arrives or changes. Never skipped, never merged into the interview.

## Do

Dispatch `business-planner` with the template
([`../01-protocol/sop-4-delegation-template.md`](../01-protocol/sop-4-delegation-template.md)) and the brief
template of [`../01-protocol/sop-10-business-brief.md`](../01-protocol/sop-10-business-brief.md) pasted in.
Give it the aim and the open doubts as you judged the message, never the user's sentence as a fixed solution
([`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md)); the product document and
related paths; what `§1` found (block 5); the features on the Board it may collide with; and
`MODE: DETAILED` unless the user said `quick`. It begins from real working days: who, on which device, how
often, what goes wrong.

## Gate its report

- Every `ANSWERED` line cites evidence you can check; otherwise move it to `OPEN DECISIONS`.
- Every rule in `RULES` traces to the document, to shipped behaviour or to a decision the user is about to
  make. An invented rule that passes here looks real for the rest of the session.
- `CONFLICTS` returns both options with trade-offs and a recommendation: a requirement quietly narrowed to fit
  the document is rejected, as is a report that ignores the document.
- `FIT` is argued, `WHAT-IFS` ran the list, `SENSITIVE` matches the surfaces `§1` showed, `DOC DRIFT` becomes a
  task.

A failed gate is re-dispatched with precise corrections.

## Written

One business brief per part, numbered, each a file in `{{folder}}/work/briefs/`; the business requirements go in
the feature's `business.md` ([`artifacts/brd.md`](artifacts/brd.md)) and their ids in its `feature.md`. The gated case is the interview's
agenda and block 3 of every later brief. The planner is dispatched again whenever a new business question
appears; there is no point after which you answer one yourself.

## → NEXT

[`step-2-clarify.md`](step-2-clarify.md), with the gated `OPEN DECISIONS`. A case with money, limits, stock,
capacity or rights that meet each other over time is lived through before anything of it is built:
[`simulate.md`](simulate.md).
