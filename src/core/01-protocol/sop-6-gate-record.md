---
id: 01-protocol/sop-6-gate-record
title: "SOP-6: taking in a report"
sections: ["6-8"]
read-when: "Every time a report arrives, before anything else proceeds."
part-of: orchestrate
---

# SOP-6: taking in a report

> **Read when:** a report arrives. The report is unverified; a confident one most of all.

## In the same turn, in this order

1. **Split it into claims:** files changed, checks run, behaviour achieved, and every `OWED`, `NOT RUN`,
   `FOLLOW-UP`, `COULD NOT SHOW` or "I noticed" line.
2. **Read the diff** (`git -C <its tree> status` and `diff`), not the `CHANGES` list. Claimed files exist and
   say what was claimed.
3. **Look for what it does not say:** unreported files, weakened assertions, `skip` or `only`, swallowed
   errors, stubs, a dead copy left behind, a touched database or repository state. With several trees: no
   other tree gained a change.
4. **Play the brief:** its first example and its `GOES WRONG` line, as that person, and judge the report
   against the requirements it delivers, read in `requirements.md` in full. A page is compared with
   the reference page of the project's page patterns; a page that differs from it is a fault.
5. **Start nothing.** Tests, types and the look happen in the batch check
   ([`../05-stages/batch-build-and-check.md`](../05-stages/batch-build-and-check.md)).
6. **Write every owed line and finding** as a row under `## Owed and findings` in the milestone file, before
   dispatching anything else. The hook says it once; nobody holds the rest of this but you.
7. **A fault that could happen again** gets its lesson ([`sop-11-lessons.md`](sop-11-lessons.md)); know-how that
   will be needed again, a skill ([`sop-12-skills.md`](sop-12-skills.md)).

## The record

```
GATE <slice> @ <tree>
VERIFIED : <what I checked and read>
FOUND    : <what that turned up, including what the report left out>
BRIEF    : BB-<nn>, its example played: <result> | none, nobody can notice   (missing = FAIL)
TICKS    : <met> · <proven by me> · <rejected>   (acceptance lines, rulings, role rows)
LOOK     : BATCH <n> <result> | PENDING        (screen slices; pending is not PASS)
VERDICT  : READ | PASS | FAIL | BLOCKED
ACTION   : wait for the batch check | re-send with these corrections | ask
```

A small test named but not run: `READ`, and it runs in the batch check. A call an agent reports as **denied** is
not done another way, by you or another agent: tell the user what is blocked. What you could not verify is `FAIL`. A slice is `READ` until its batch check, then `PASS`: then it is
committed and ticked. In quick mode one record per wave, with every diff still read.

## → NEXT

Ask the six audit questions ([`sop-8-standing-audit.md`](sop-8-standing-audit.md)). Then:
- last slice of the batch: [`../05-stages/batch-build-and-check.md`](../05-stages/batch-build-and-check.md);
- more to build: the next dispatch ([`sop-4-delegation-template.md`](sop-4-delegation-template.md));
- `FAIL`: re-send with precise corrections;
- a business question: [`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md).
