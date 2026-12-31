---
id: 07-ship/final-report
title: "§15 Final report"
read-when: "Once, at the end, after the end-of-session sweep."
part-of: orchestrate
---

# `§15` Report

> **Read when:** once, at the end, after the end-of-session sweep.

**Need:** the Board clear and closeout run; every line below is looked up, not remembered. It is the user's only
view of a run they did not watch.

## Do

Say what shipped, what did not, what is pending and what is left on disk.

```
ORCH · BOARD (feature, mode, tree, status, PR) · PENDING · AWAITING (unanswered messages)
TREES · BRANCHES · OPEN PRS · STACK (lock, services, data) · BASE <sha> · RULINGS in force (`work/decisions/`)
```

Per feature, in this order, in the user's language:

1. What existed, and what was found.
2. The business case: problem, decisions with their example, what was retired, what was settled from evidence,
   what you advised against and what the user chose.
3. What was proposed beyond the request and what became of it.
4. What changed by layer, migrations, tests added and deliberately not written, deletions.
5. What **you** verified, and where an agent's claim was wrong.
6. What breaks first at 100 times and who could reach what they should not.
7. Documents updated; skills and lessons written, changed or retired, and what holds each lesson.
8. Branch, pull request, review verdicts and waves, your merge decision, tree removed.
9. Other sessions: conflicts resolved, nothing of theirs overwritten.
10. What is queued next, remaining risks, and everything you could not verify.

## Done when

The report is given. Anything left to do is under PENDING with its owner.

## → NEXT

None: the session ends. Leftovers: [`closeout.md`](closeout.md).
