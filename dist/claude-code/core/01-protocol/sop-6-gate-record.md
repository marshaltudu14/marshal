---
id: 01-protocol/sop-6-gate-record
title: "SOP-6: taking in a report"
read-when: "Every time a report arrives, before anything else proceeds."
part-of: orchestrate
---

# SOP-6: taking in a report

> **Read when:** a report arrives, before anything else proceeds. The report is unverified; a confident one most of
> all.

**Need:** a report.

## Do, in the same turn, in this order

1. **Shape:** a report that lacks a field of the agent's definition goes back before you judge it: a missing field
   is how skipped work hides. The right shape is still only a claim.
2. **Split it into claims:** files changed, checks run, behaviour achieved, and every `OWED`, `NOT RUN`,
   `FOLLOW-UP`, `COULD NOT SHOW` or "I noticed" line.
3. **Read the diff** (`git -C <its tree> status` and `diff`), not the `CHANGES` list. Claimed files exist and say
   what was claimed.
4. **Look for what it does not say:** unreported files, weakened assertions, `skip` or `only`, swallowed errors,
   stubs, a dead copy left behind, a touched database or repository state. With several trees: no other tree
   gained a change. Work outside the slice, or a rule nobody decided, is a `FAIL`, and the question behind it goes
   to its owner ([`../06-team/roster.md`](../06-team/roster.md)).
5. **Play the brief:** its first example and its `GOES WRONG` line, as that person, and judge the report against
   the requirements it delivers, read in `requirements.md` in full. A page is compared with the reference page of
   the project's page patterns; a page that differs from it is a fault. A UI report whose `GROUNDING` line is
   empty, or that adds a look-alike of a shared part, goes back.
6. **Disbelieve by kind.**
   - Building: `CHANGES`, `DECISIONS: NONE` on a slice that drew a screen, `DELETED: NONE` on a slice that replaced
     something, `CHECKS RUN`, `RISKS: N/A` on a sign-in, money or data path.
   - Planning: an `ASSUMPTIONS` or `OPEN ISSUES` line that is really an undecided business rule is a `FAIL` and
     goes to the business planner; `SUPERSEDES: NONE` on a plan that replaces behaviour must say what survives and why.
   - Reading or walking: a `PASS` is a recommendation. See each finding in the code or try it; dismiss a wrong one
     with the reason. A report without `PROOF OF READING` does not count, and a clean report on a risky change
     with nothing tried is a rubber stamp: send it back with the attack you want traced. A QA pass with no look,
     routes or screenshots is not a QA pass. A review wave is then recorded
     ([`../05-stages/review-rounds.md`](../05-stages/review-rounds.md)).
7. **Start nothing.** Tests, types and the look happen in the batch check.
8. **Write every owed line and finding** as a row under `## Owed and findings` in the milestone file, before
   dispatching anything else. The hook says it once; nobody holds the rest of this but you.
9. **A fault that could happen again** gets its lesson ([`sop-11-lessons.md`](sop-11-lessons.md)); know-how that
   will be needed again, a skill ([`sop-12-skills.md`](sop-12-skills.md)).
10. Ask the six audit questions ([`sop-8-standing-audit.md`](sop-8-standing-audit.md)).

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
not done another way, by you or another agent: tell the user what is blocked. What you could not verify is `FAIL`.
A slice is `READ` until its batch check, then `PASS`: then it is committed and ticked. In quick mode one record per
wave, with every diff still read.

**Stop:** `FAIL`: re-send with precise corrections. A business question:
[`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md).

## Done when

The record is written and owed lines are in the milestone file.

## → NEXT

[`../05-stages/step-8.5-conformance.md`](../05-stages/step-8.5-conformance.md) for a build report; else back to
the step that sent the agent.
