---
id: 01-protocol/sop-4-delegation-template
title: "SOP-4: the delegation prompt, blocks 0 to 10"
sections: []
read-when: "Before writing any delegation prompt, every time."
part-of: orchestrate
---

# SOP-4: the delegation prompt

> **Read when:** before every dispatch. Before it: the work is a named task with acceptance lines, and its
> brief exists ([`sop-10-business-brief.md`](sop-10-business-brief.md)).

An agent starts with no memory. Its prompt is complete in itself and holds only what its job needs. All
eleven blocks, in this order; a prompt missing one is not sent. A builder with no brief that names no
decision and mends nothing is refused by the hook; the other blocks are only remarked on.

**0. MODE.** `MODE: DETAILED` or `MODE: QUICK` ([`../04-modes/README.md`](../04-modes/README.md)), never
`AUTO`; before the mode is settled write `DETAILED` unless the request said quick.

**1. TREE AND BRANCH.** The absolute path of the one tree and its branch. "Read, write and run only there.
Other trees belong to other features and other sessions: off-limits. Never change repository state (no
checkout, stash, commit, push, fetch, merge or worktree). Never start, stop, reset or migrate the shared
stack; read the live database only read-only, in the way the project facts name."
For `qa-technical-validator` only, add **LIVE SURFACE**: the addresses of every surface and server **you
brought up and fetched just now** · the changed routes · a sign-in for every role that reaches them and one that must not ·
where mailed links land · **seeded state**, one line per precondition with the row or route that reaches it,
and "open these directly; never walk earlier flows to create a precondition; one that is missing is a finding
against the seed" · "never change the stack, the database or git; if the address does not answer or there is
no browser, return `BLOCKED`, never a pass you did not see" · emulate devices and check the viewport width.
No other agent gets a live surface or opens a browser or device.

**2. SKILLS FIRST.** "Check your skills and use every relevant one before starting; say which." Name the
ones you know apply. Add at most three from `orch skills --agent <name>`, with their paths: the agent reads
only those, and the project's own win ([`sop-12-skills.md`](sop-12-skills.md)).

**The kinds.** Every plan, build, read and walk brief carries the paths of the project's `kinds/<id>/kind.json`
files; a code reader's brief also the definitions of the agents whose angles it reads.

**3. BUSINESS CONTEXT.** First the business brief of what this delivers, pasted whole between its `<brief>`
tags (a fix, check or review says `SERVES: BB-<nn>` or `NO DECISION: <why nobody notices>` instead). Then: "Work from this brief, not from
what the code does today. The code tells you the cost of a change, never what is right. If a choice a person
would notice is not settled here, stop and ask, with your recommendation and an example. If something you are
asked to build or keep serves nobody in the brief, say so before building it." Then the excerpts of the
project's documents that bear on this slice; where there is none, say so. They describe what the product is
today; where they differ from the brief, the brief wins and the agent reports it.

**4. REQUIREMENT.** The requirement as you judged it, with its reason, never the user's sentence pasted as
the requirement (their words may stand beside it as the source). The problem, then acceptance lines `A1`, `A2`, each checkable by a stranger. Paste the full
text of each requirement this delivers, read in the feature's `requirements.md` in full, never from the
entrance `feature.md`. Quote the
role-flow rows this delivers (every denied or scoped cell is a test), every standing ruling whose scope
matches, and for screens and interfaces the screen-to-data rows. A matching row left out is a faulty prompt. Quote also what
`orch lesson for <paths>` prints for the slice ([`sop-11-lessons.md`](sop-11-lessons.md)), never to a reader of
the feature a lesson is `from`.

**5. UPSTREAM.** The accepted results this consumes, pasted: flows, design, contract, schema plan, earlier
slices. For a shared surface, what other sessions declared and claimed there (`orch who`, `orch contracts`,
`orch decisions`): "stay compatible, or stop and report". For a wave of two or more, the wave block from
[`../06-team/agent-channel.md`](../06-team/agent-channel.md).

**6. THE SLICE.** One deliverable you can check in one reading. In quick mode a whole coherent piece rather
than a fragment.

**7. FILES AND DEAD CODE.** Builders: "New behavior goes in new, purpose-named files. Delete what you
supersede, with its tests, fixtures, exports, imports, types, styles and dead conditions; never comment out,
rename `old`, or mark. What you cannot prove unreachable, report. Never delete a migration or database
object. List every new file and deletion." Planners: name the new files and all that is superseded.
Reviewers: a grown file and every dead-code survivor are faults.
**Screens, on every surface**, add: "`PP1` Build only from the shared parts of the project's page-pattern rules,
copied from the reference page named there; a missing part is changed in the shared part or asked for, never
drawn again in the page." "`PP2` The look it replaces, and every part that did the same job, is deleted."
**Anything a customer reads:** "Say what to do or know, never where data comes from, how it was decided,
internal status words or implementation words."

**8. TEST POLICY.**
- Builders: "Write every test with the code. Run only the small tests of your own files (no database, no
  server), once when done and once after mending, one command at a time with one worker. No type check, lint,
  guards, server, browser or device. End with `FOR YOU TO RUN`: exact commands and files for the batch check."
- Planners: run no tests; hand back the test plan.
- Reviewers: read, do not run; to confirm a finding, run the single most targeted thing and say so.
- `qa-technical-validator`: driving the running app is its instrument and mandatory.

**9. STANDING RULES.** Paste from [`../06-team/delegation-craft.md`](../06-team/delegation-craft.md).

**10. RETURN FORMAT.** The block of the agent's role ([`sop-5-return-formats.md`](sop-5-return-formats.md)):
"Return exactly these fields, in this order." Every build and review return has `ACCEPTANCE`, one line per
`A` and per quoted ruling or row: `MET (evidence)`, `NOT MET (why)` or `N/A (reason)`.

## Before sending

- The brief stands in block 3 between its tags: the script shows its card to the user. You do not wait.
- A path and a branch stand in block 1.
- Page builders run together only when the shared parts and the reference page they need are accepted.
- A UI prompt lists by absolute path the plan, design notes, design and copy rules, matching rulings, three
  sibling screens and the shared component folders; its report names them under `GROUNDING`.

## → NEXT

Send it (in a wave, all in one message: [`../06-team/wave-dispatch.md`](../06-team/wave-dispatch.md)). When
the report arrives: [`sop-6-gate-record.md`](sop-6-gate-record.md).
