---
id: 05-stages/artifacts/standing-rulings
title: "Rulings: decisions that hold on every screen"
read-when: "A decision is wider than the screen it was made on, before a build brief, when QA returns, and at each reground."
part-of: orchestrate
---

# `work/decisions/`: one ruling a file

> **Read when:** as above. A rule that lives only in a conversation is applied only where someone remembered
> it.

`{{folder}}/work/decisions/<date>-<name>.md`; the open ones are listed in `private/index/decisions.md`.

```
state: open
id: R-<nn>
kind: ruling | decision | proposal | override
applies: <a class of things>
affects: <milestones, or ->
decided: <who, date>
enforced: none yet

<one testable sentence, with its brief BB-<nn>>
```

- `applies` names a class ("every list that pages"), not a screen.
- `enforced` starts `none yet` and is driven to a guard test.
- A ruling a working day overturns is replaced in its file.

## Flow

1. Write the file **before the next dispatch**; announce it with `orch decide`
   ([`../../02-coordination/decisions-and-contracts.md`](../../02-coordination/decisions-and-contracts.md)).
2. Every build brief quotes the rulings that match, and a reviewer looks them up itself; the report ticks
   each with evidence.
3. A ruling added after screens exist gets one sweep slice over its whole class.
4. A QA `RULING-MISS` asks why it was not a guard: add one in the fix or record why it cannot be.
5. At reground retire (`state: done`) and tighten. At closeout the rulings in force are listed in the final
   report; the user decides where they live afterwards.

It holds decisions not to be made twice, not preferences.

## → NEXT

Back to your step: [`../step-4-board-and-tasks.md`](../step-4-board-and-tasks.md) or
[`../step-9-validate.md`](../step-9-validate.md).
