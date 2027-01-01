---
id: 05-stages/review-rounds
title: "REVIEW WAVE: reviewed until green"
read-when: "Before any review is dispatched, before a pull request, after any repair, and when finished work is reviewed."
part-of: orchestrate
---

# REVIEW WAVE: reviewed until green

> **Read when:** before any review, pull request or re-read after a repair, and for finished work.

**Need:** the batch check green. This file and the three in `review/` are the home of the review rules.

A feature is **complete** when every unit and the crossing are **green**: a wave of fresh readers found nothing.
Until then it is "written and checked", never "complete", "done" or "ready". **Built and checked, a feature is
reviewed, mended and reviewed again until green.** The next feature or new work waits for that, unless the user
says otherwise. A question waiting for the user holds only what depends on it: reviews and mends carry on while
the user is away.

## Do

1. **Cut units.** A large feature is read in **units**: one job of one person end to end (screens, server,
   database, rights, messages, help, every device), about ten screens. Units are cut from the page list, each page
   in exactly one unit; shared code is named in every unit that uses it. **Shared code is repaired first and
   together**, before its units are read: a change in it reopens all of them. A small feature is one unit and has
   no crossing. Every reader reports each part **its role reads** as read or not read; a unit with any of them
   unread is not green: send that reader again, or cut the unit in two.
2. **Send a wave** of fresh readers for every angle of the unit: backend, database, security, scalability, every
   client's code, the screens as users meet them, business. Who reads and what each brief holds:
   [`review/brief.md`](review/brief.md). Readers never work while somebody writes in the feature they read. The
   code angles a reader opens: [server](review/angle-server.md), [client](review/angle-client.md),
   [database](review/angle-database.md), [scalability](review/angle-scalability.md),
   [security](review/angle-security.md).
3. **Take in every report** to its end. See each finding in the code or try it
   ([`review/faults.md`](review/faults.md) says what a fault is), record it, and name wrong findings with the
   reason. Taste and an equal alternative are ledgered with one line why; nobody moves a fault into that list to
   save a wave. Each finding: [lessons](../01-protocol/sop-11-lessons.md). A removal, or a larger change or
   addition, that a reader proposes: you decide, tell the user in your next message with the example, and build it
   ([`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md)).
4. **Record** with `orch rounds init | record | reset | show`
   ([`artifacts/reviews-ledger.md`](artifacts/reviews-ledger.md)). Each wave ends with one line to the user:
   wave number, readers sent, faults, what is left; from the third wave on, also where the faults differ, and
   that the user may waive the review with the open faults listed (the work goes on meanwhile).
5. **Stop, a fault:** mend everything found together ([`step-6-8-build.md`](step-6-8-build.md)), then the unit is
   read again by **fresh readers**, who are not told what was found or that something was mended. Read again: the
   code reader's angles that had a fault or whose code the repair touched, and one business reader; **both**
   business readers when what people see or can do changed. Angles that were clean and untouched stay clean. **In
   doubt whether it was touched, it was.** A page whose looks changed is pictured again first. Back to 2.
6. A later code change reopens the units it touches. **The same part with faults in three waves in a row** is not
   patched again. With the user there, think it through anew (brief, plan, rebuild) and tell them. **Unattended,
   stop mending it:** list its open faults under the Board's "awaiting the user", mark the feature `parked` on its
   Board row, tell the user, and go on only with what does not depend on it.
7. **The crossing**, when all units of an area are green: one wave that plays whole days across them
   ([`review/brief.md`](review/brief.md)); repeated until green; a fault reopens only its units.

The bar is never lowered to meet a date. Only the user may waive the review, in words, recorded with the date in
the ledger's `Waiver:` line. **The user changes their mind during a wave:** judge it first. If it touches the unit
being read, let the readers finish, keep what still holds, change, and read the unit again; other units go on.

**Where a wave sits.** A feature: green, unit by unit and crossing, before its pull request. A milestone: no wave
of its own when its units are read before the pull request (its batch check stays); an earlier wave pays when
other work will be built on that part. A single repair or a production emergency: one wave with the angles it
touches, business and security included; in an emergency it may follow the shipping at once. Finished work that
was never reviewed: one ledger each, in the order a customer meets them, one after another unless the user says
otherwise.

**The rule: nothing reaches the base or a release branch unreviewed.** **Enforced:** the guard refuses
`gh pr create` and `gh pr merge` while a green wave is owed; the stop hook names a built feature that owes one.
**The review gate does not check git merges or pushes:** there you hold the rule. Fresh readers only you hold. A change to
documents only, or a merge of the base branch without a conflict in the feature's files, leaves the review standing. Say at the end what reading cannot prove: payments, delivery, load.

Send also what a roster of the project's kinds lists for this step ([roster](../06-team/roster.md)).

Each name is a role, sent with its runner; send also what a further domain's roster lists for this step ([roster](../06-team/roster.md)).

## Done when

The ledger shows every unit and the crossing green.

## → NEXT

[`step-14.7-feature-ship.md`](step-14.7-feature-ship.md).
