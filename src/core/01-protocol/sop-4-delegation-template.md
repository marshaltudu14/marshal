---
id: 01-protocol/sop-4-delegation-template
title: "SOP-4: the delegation prompt, blocks 0 to 7"
read-when: "Before writing any delegation prompt, every time."
part-of: orchestrate
---

# SOP-4: the delegation prompt

> **Read when:** before every dispatch.

**Need:** a named task with acceptance lines, and its brief ([`sop-10-business-brief.md`](sop-10-business-brief.md)).
Which agent: [`../06-team/roster.md`](../06-team/roster.md).

## Do

An agent starts with no memory. Its prompt holds what is particular to this job; how to work and what to return
are in its definition. A role's prompt starts with the line `ROLE: <domain>/<name>` and goes to its runner. Write all blocks, in this order; a prompt missing one is not sent. **Stop:** a reviewer
gets only [the reviewer's brief](../05-stages/review/brief.md), none of these blocks. A builder with no brief that
names no decision and mends nothing is refused by the hook; the other blocks are only remarked on.

**0. MODE.** `MODE: DETAILED` or `MODE: QUICK` ([`../04-modes/README.md`](../04-modes/README.md)), never `AUTO`;
before the mode is settled write `DETAILED` unless the request said quick.

**1. TREE AND BRANCH.** The absolute path of the one tree and its branch. For `qa-technical-validator` only, add
**LIVE SURFACE**: the addresses of every surface and server **you brought up and fetched just now** · the changed
routes · a sign-in for every role that reaches them and one that must not · where mailed links land · **seeded
state**, one line per precondition with the row or route that reaches it. No other agent gets a live surface or
opens a browser or device.

**2. SKILLS.** Name the ones you know apply. Add at most three from `orch skills --agent <name>`, with their paths:
the agent reads only those, and the project's own win ([`sop-12-skills.md`](sop-12-skills.md)). Every plan, build
and walk brief carries the paths of the project's `domains/<id>/domain.json` files.

**3. BUSINESS CONTEXT.** The business brief of what this delivers, pasted whole between its `<brief>` tags (a fix
or check says `SERVES: BB-<nn>` or `NO DECISION: <why nobody notices>` instead). Then the excerpts of the
project's documents that bear on this slice; where there is none, say so.

**4. REQUIREMENT.** The requirement as you judged it, with its reason, never the user's sentence pasted as the
requirement (their words may stand beside it as the source). The problem, then acceptance lines `A1`, `A2`, each
checkable by a stranger. Paste the full text of each requirement this delivers, read in the feature's
`requirements.md` in full, never from the entrance `feature.md`. Quote the role-flow rows this delivers (every
denied or scoped cell is a test), every standing ruling whose scope matches, and for screens and interfaces the
screen-to-data rows. A matching row left out is a faulty prompt. Quote also what `orch lesson for <paths>` prints
for the slice ([`sop-11-lessons.md`](sop-11-lessons.md)), never to a reader of the feature a lesson is `from`.

**5. UPSTREAM.** The accepted results this consumes, pasted: flows, design, contract, schema plan, earlier slices.
For a shared surface, what other sessions declared and claimed there (`orch who`, `orch contracts`,
`orch decisions`): "stay compatible, or stop and report". For a wave of two or more, the wave block from
[`../06-team/agent-channel.md`](../06-team/agent-channel.md).

**6. THE SLICE.** One deliverable you can check in one reading. In quick mode a whole coherent piece rather than a
fragment. A UI prompt also lists by absolute path the plan, design notes, design and copy rules, matching rulings,
three sibling screens and the shared component folders; its report names them under `GROUNDING`.

**7. RETURN.** One line: "Return the fields of your definition, in their order."

Before sending: the brief stands in block 3 between its tags (the script shows its card to the user; you do not
wait); a path and a branch stand in block 1; page builders run together only when the shared parts and the
reference page they need are accepted.

## Done when

The prompt is sent (in a wave, all in one message: [`../06-team/wave-dispatch.md`](../06-team/wave-dispatch.md)).

## → NEXT

[`sop-6-gate-record.md`](sop-6-gate-record.md), when the report arrives.
