---
id: domains/software/review/angle-security
title: "Angle: security"
read-when: "you are sent the security angle."
part-of: {{command}}
---

# Angle: security

> **Read when:** you are sent the security angle.

## What you read

First map the boundaries: who calls (guest, member, privileged, outsider, attacker), what crosses, what data and
money are at stake, and the worst abuse. Then read everything on those paths, whole, code nobody touched in this
change included, or name what you did not read. Check deployed rights, grants and constraints on the live database
**read-only** (say which); never trust a migration file. Check current documentation for every security-relevant
library.

## What you hunt

- **Sign-in and sessions**: forged or weakly signed tokens, expiry, fixation, replay, sign-out that does not
  reach other devices, cookie settings, cross-site request protection on every state change.
- **Authorization, the first risk**: another person's or tenant's record by changing an identifier, a role
  raising itself, scope bypass, actions refused on screen but accepted by the server. Enforcement lives on the
  server and in the database where it can; deny by default; a client check counts for nothing.
- **Money**: signature checks on incoming notifications, replay, doing it twice, amounts or currency taken from
  the client, refunds and ledgers under partial failure.
- **Personal and regulated data, and files**: exposure in responses, logs, errors, links that do not expire,
  client bundles; uploads of the wrong kind or size; a file reached by someone it is not for.
- **Input**: injection of every kind, forged requests from the server side, unsafe decoding, missing validation.
- **Abuse**: missing rate limits on sign-in, codes, search and writes; unbounded sizes; enumeration.
- **Secrets**: hardcoded or client-visible, over-broad keys, insecure defaults.
- Check each protection against its promise, follow each journey from its end back to its start, and try to break
  it: two at once, twice, too late, too many, taken back, no connection, wrong person, old data.
- Superseded code still reachable or left behind is a finding: an old door is still a door.

A control you cannot verify on the server is treated as absent. Every finding has the attack, the harm, the place
and the fix.

**Back to:** your own definition.
