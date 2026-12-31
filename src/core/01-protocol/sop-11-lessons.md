---
id: 01-protocol/sop-11-lessons
title: "SOP-11: lessons, so that a fault does not come back"
sections: []
read-when: "A reader reports a finding, a check is red, the user says something is wrong, or a brief covers paths that have lessons."
part-of: orchestrate
---

# SOP-11: lessons

> **Read when:** a finding is recorded or closed, and before a brief whose paths have lessons.

A fault that can happen again ends in a check of the project's own tooling; one short file says what holds it.
A how-to is a skill ([`sop-12-skills.md`](sop-12-skills.md)), a product decision stays in `work/decisions/`, and
a rule already in the project's instruction file is not copied.

## When

On each of these triggers ask "can this happen again?", and when the finding is recorded write the answer in
its head: `lesson: <file>` or `lesson: none, <why>`. A finding without that line cannot be closed: held by the
hook. The builder who mends writes the guard in the same slice.

## The file

`{{folder}}/work/lessons/<fault-in-words>.md`, one per lesson, shared or private as the plan is.
`orch lesson new` first shows the lessons on the same paths: the same fault means rewrite that file. `--separate`
says it is another fault; `--private` writes it uncommitted.

```
# <what goes wrong, one line>
held: guard <path of the check> | hook | text
applies: <path patterns>
from: <feature>
until: <the reason it exists, so one sees when it is gone>

<the rule, one or two sentences>
```

Take the strongest form that works:

1. **guard**: a test, lint or type rule. It holds everyone, on any tool.
2. **hook**: for an agent's act that leaves nothing to test. A line `refuse-command: <text>` or
   `refuse-write: <path pattern> :: <text>`, with `refused:` and `passes:` examples. Plain matching; a lesson
   file never runs anything.
3. **text**: only where neither can be made, with `no-check: <why>`.

**Proof that it refuses.** A guard fails on the unmended code or a planted example and names the fault, passes
on the mended code, and fails too when it finds nothing to inspect: the report quotes both. A hook rule:
`orch lesson check` plays both examples; a pattern that fails them is not applied, and you say so.

The hook holds only sessions in a run; one refusal passes with `orch allow lesson "<the user's words>"`. Where
the tool cannot refuse, say so.

## Who gets which

- A guarded lesson goes into no prompt: the check speaks when hit.
- `orch lesson for <paths>` prints the text and hook rules that match; quote them in block 4 of the brief,
  beside the rulings. A reviewer's brief quotes none: the reader looks them up itself, and
  `--reading <feature>` leaves out that feature's own.
- **A reader never reads a lesson `from` the feature it reads**, or it learns what was found and mended.
- Lessons are in no start or after-reset reading list.

## Kept small

One lesson at most 1 KB, 2 KB of lessons in one prompt, 40 open `text` lessons: above that, merge, make a
check, or retire. A guard replaces the text. Retired means the file is deleted; git keeps the old. No index,
counter or history is committed. `orch lesson check` runs with the batch check, at each reground and at
closeout: it names a missing guard, an `applies` that matches nothing and anything over a limit. With two
people, merge one fault under two names, losing no rule. No secrets or personal data; a security lesson stays
private until mended.

## Only with the user's word

- a refusal that today's untouched code or ordinary work would hit;
- a change to CI, deploy steps, git hooks, branch rules or lint severity;
- a lesson that limits what the product or a customer may do (that is a decision);
- one drawn from a preference, not a fault;
- loosening, skipping or retiring any guard or hook lesson;
- anything near release, money, rights or deleting data beyond today's gates.

Other guards are ordinary test work, told in the report. No pattern may refuse reading, asking the user,
`orch allow`, or mending a lesson. A fault of {{name}} itself is not a project lesson: draft the report for
the user to send.

## → NEXT

**Back to:** [`sop-6-gate-record.md`](sop-6-gate-record.md), or the step that sent you.
