---
id: 05-stages/review/brief
title: "Who reads a unit, and the reviewer's brief"
read-when: "Sending a review wave or a pull request reader."
part-of: {{command}}
---

# Who reads, and their brief

> **Read when:** sending a wave.

## Who reads a unit

| Reader | Reads | Duty to send |
|---|---|---|
| One code reader | server side, database (integrity, rights, order of migrations, query plans at the largest real size), security, scalability, the code of every client | the server code reader, or the screen code reader when the unit is mostly screens |
| Two business readers, with different points of view | the business of it, and the screens in pictures, as the people who use them | The business reader |

- The code reader takes every code angle of the unit. **Each angle is reported separately with its own proof; an
  angle without proof was not read.**
- **Security has a reader of its own** (the security reader) where the unit touches sign-in, rights, money,
  personal data, files or people from outside. Elsewhere it is one of the code reader's angles.
- An angle the feature does not have is written `N/A, because…`. Business and security never are.

The business readers, from three points of view:

- **P1** does this work every day: in a hurry, on a small screen, new to the system.
- **P2** owns or heads it: pays, answers for it, is away often and wants to see what happened.
- **P3** doubts: a customer, supplier, auditor or somebody leaving on bad terms.

Each is put into a **named organization**, unlike the others in sector, size and country (from the project facts;
else choose: a shop, a school, a plant with shifts, a clinic, a firm of thousands in several countries). The extra
readers each kind of the project names (`readers` in its `domain.json`) join the wave. Two who disagree are not
averaged: decide by the better-proven working day and write a brief.

## The reviewer's brief

It holds only:

- the **area**, as its own line `AREA: <feature>/<unit>` (the feature alone without units; unit `crossing`);
- where the feature has units, **the unit's pages** from the page list: always, as the scope (the crossing:
  the area's pages);
- the reader's **angle** or angles: backend, database, frontend, security, UI/UX, business;
- for a business reader, **who they are**: the seat and the organization;
- the practical basics: **mode**, **where** (the tree, and the pictures or running product), **read only**,
  **where to write**.

Two senders add what their reader cannot find: a simulation ([`../simulate.md`](../simulate.md)) gives the
rules, cases and events, under `AREA: <feature>/plan`; a pull request reader also gets the number, branches and
milestone ranges ([`../../07-ship/ship-via-pr.md`](../../07-ship/ship-via-pr.md)).

It never says how to look: no checklist, hint, file list or earlier findings. How to review is in the reader's
definition; the rest the reader finds in the project.

## The crossing

Two business readers (P3 is always one; P1 and P2 take turns), one code reader for the seams between units (what
one hands the next: calls, data, rights, states, order of migrations) and one page-set reader who looks at all pages
of the area side by side for one look and one language. A simulated plan ([`../simulate.md`](../simulate.md)) has
its cases played here.

**Back to:** [`../review-rounds.md`](../review-rounds.md).
