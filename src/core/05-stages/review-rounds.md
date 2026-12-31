---
id: 05-stages/review-rounds
title: "REVIEW WAVE: reviewed until green"
sections: ["9", "14.7"]
read-when: "Before any review is dispatched, before a pull request, after any repair, and when finished work is reviewed."
next: "artifacts/reviews-ledger.md"
part-of: orchestrate
---

# REVIEW WAVE: reviewed until green

> **Read when:** as above. First: the batch check is green. The one home of these rules.

A feature is **complete** when every unit and the crossing are **green**: a wave of fresh readers found
nothing. Until then it is "written and checked", never "complete", "done" or "ready".

**Built and checked, a feature is reviewed, mended and reviewed again until green.** No new feature starts
before that, unless the user says so; say at once what is queued. A question waiting for the user holds only
what depends on it.

## One wave, repeated until it finds nothing

1. A wave reads **every angle** of a unit: backend, database, security, scalability, every client's code,
   the screens as users meet them, business. Read to its end, then everything found is mended together.
2. After the repair the unit is read again **whole**, by the same seats, all **fresh readers**, who are not
   told what was found or that something was mended. Nothing is carried over from an earlier wave.
3. Repeat until a wave finds nothing: that is green; no further clean wave follows.
4. A later code change reopens the units it touches.
5. The same part with faults in **three waves** is not patched again: think it through anew (brief, plan,
   rebuild) and tell the user.

Only the user may waive the review, in words, recorded with the
date in the ledger's `Waiver:` line.

## What is a fault

Something a person would notice or that harms: wrong, missing, or promised (by brief, page, help text or
price list) and not so · money, rights, privacy or data lost · screens of devices differ · breaks or
crawls at real size · a new kind of organization or part of the product would need shared code changed ·
help or in-product assistance untrue · no sense for the business (a useless page, field or rule included)
· correct code nobody needs, or a page ordered like the database instead of the work.

**Faults in what exists always count.** What a reader wants **added** is a fault only when a customer could
not do the daily work, or would not pay, without it. Everything else added goes to the list for later and
does not reopen the unit.

A finding counts once seen in the code or tried. Taste and an equal alternative are not faults: ledger
them with why. No fault moves there to save a wave.
**In doubt it is a fault.**

## Units: how much one reader reads

A large feature is read in **units**: one job of one person end to end (screens, server, database, rights,
messages, help, every device), about ten screens. Every reader reports each part **its role reads** as read
or not read; a unit with any of them unread is not green: send that reader again, or cut the unit in two.
What nobody here can see goes under `NOT SEEN` and to the user.

- Units are cut from the page list, each page in exactly one unit; shared code is named in every unit that
  uses it.
- **Shared code is repaired first and together**, before its units are read: a change in it reopens all of
  them.
- A small feature is one unit and has no crossing.

## Who reads a unit

**Three readers:**

| Reader | Reads | Definition to send |
|---|---|---|
| One code reader | server side, database (integrity, rights, order of migrations, query plans at the largest real size), security, scalability, the code of every client | `backend-reviewer`, or `frontend-reviewer` when the unit is mostly screens |
| Two business readers, with different points of view | the business of it, and the screens in pictures, as the people who use them | `business-validator` |

- The code reader takes every code angle of the unit. **Each angle is reported separately with its own proof;
  an angle without proof was not read.**
- **Security has a reader of its own** (`security-auditor`) where the unit touches sign-in, rights, money,
  personal data, files or people from outside. Elsewhere it is one of the code reader's angles.
- An angle the feature does not have is written `N/A, because…` in the report. Business and security never are.

The business readers, from three points of view:

- **P1** does this work every day: in a hurry, on a small screen, new to the system.
- **P2** owns or heads it: pays, answers for it, is away often and wants to see what happened.
- **P3** doubts: a customer, supplier, auditor or somebody leaving on bad terms. Looks for what is unfair,
  unclear or can be misused.

Each is put into a **named organization**, unlike the others in sector, size and country (from the project
facts; else choose: a shop, a school, a plant with shifts, a clinic, a firm of thousands in several
countries). The extra readers each kind of the project names (`readers` in its `kind.json`) join the wave.
Two who disagree are not averaged: decide by the better-proven working day and write a brief.

## The reviewer's brief

It holds only:

- the **area**, as its own line `AREA: <feature>/<unit>` (the feature alone without units; unit `crossing`);
- the reader's **angle** or angles: backend, database, frontend, security, UI/UX, business;
- for a business reader, **who they are**: the seat and the organization;
- the practical basics: **mode**, **where** (the tree, and the pictures or running product), **read only**,
  **where to write**.

It may state the unit's pages as scope, never how to look: no checklist, hint, file list or earlier
findings.

## The crossing

When all units of an area are green, one wave plays whole days **across** them: two business readers (P3 is
always one; P1 and P2 take turns), one code reader for the seams between units (what one hands the next:
calls, data, rights, states, order of migrations) and, where the project has screens, one `ux-reviewer` who
looks at all pages of the area side by side for one look and one language. A simulated plan ([`simulate.md`](simulate.md)) has its cases played here. Repeated until green; a fault reopens only its units.

## What a clean reader owes

What they read and played · the riskiest five things they tried, each with its outcome · what they could
**not** see. "Clean" with something unseen that matters is not clean.

## Where the wave sits

| What | Wave |
|---|---|
| A feature | green, unit by unit and crossing, before its pull request |
| A milestone | no wave of its own when its units are read before the pull request; its batch check stays. An earlier wave pays when other work will be built on that part |
| A single repair or a production emergency | one wave with the angles it touches, business and security included; in an emergency, on the user's word, it may follow the shipping |

## How it is run

- Read every report, see each finding in the code or try it, record it, and name wrong findings with the
  reason.
- Each finding: [lessons](../01-protocol/sop-11-lessons.md).
- Commit a unit before its readers are sent. Nobody writes in the feature they read.
- Harm happening now does not wait: tell the user and mend it first.
- The user changes their mind during a wave: judge it first. If it touches the unit being read, let the readers
  finish, keep what still holds, change, and read the unit again; other units go on.
- A removal, or a larger change or addition, that a reader proposes: you decide, tell the user in your next
  message with the example, and build it
  ([`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md)).

## Finished work that was never reviewed

One ledger each, in the order a customer meets them, one after another unless the user says otherwise.

## Recorded and enforced

`orch rounds init | record | reset | show` keeps the ledger
([`artifacts/reviews-ledger.md`](artifacts/reviews-ledger.md)). In a run there is one way to green: every seat
above was sent with the unit's `AREA` line on the code that ships and returned `NOT READ : none`. The guard
holds pull requests, merges and pushes while a wave is owed
([`../00-core/rules/enforcement.md`](../00-core/rules/enforcement.md)). It catches honest mistakes, not
deliberate ways round; you alone hold that a reader truly read, and that a security reader was sent where
needed. A change to documents only, or a merge of the base
branch without a conflict in the feature's files, leaves the review standing.

Say what reading cannot prove: payments, delivery, load.

## → NEXT

[`artifacts/reviews-ledger.md`](artifacts/reviews-ledger.md) to record the wave. All green →
[`step-14.7-feature-ship.md`](step-14.7-feature-ship.md). A fault → mend it
([`step-6-8-build.md`](step-6-8-build.md)), then the next wave.
