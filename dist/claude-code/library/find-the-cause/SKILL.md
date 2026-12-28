---
name: find-the-cause
description: Debug by proof. Use for any bug, failing or flaky test, crash or "it works here but not there", before changing code, and whenever a first fix did not hold.
license: Not yet chosen
metadata:
  agents: backend-implementer frontend-builder
  kinds: "*"
---

# Find the cause

A change that makes the symptom go away proves nothing about why it happened; the cause then returns in another
place.

1. **State the gap**: what was done, what happened, what should have happened. Keep the exact message and the
   first error in the log, not the last.
2. **Reproduce it** in the smallest form you can: one input, one user, one call. If it happens only sometimes, run
   it repeatedly and count, so that you can tell a fix from luck.
3. **Narrow by halving**: find a case that works and one that fails, then remove half of the difference. Data,
   settings, versions, timing, order and the signed-in person are all differences. For "it used to work", search
   the history for the change that broke it.
4. **Write one guess that can be wrong**, with what you expect to see if it is right. Look before you edit: log
   the value, read the row, step through the line. Change one thing at a time and undo what did not help.
5. **Prove the cause** by switching the failure on and off with it. A guess that explains only part of what you
   saw is not yet the cause.
6. **Mend where the wrong value is made**, not where it is noticed. Then ask where else the same mistake was made
   and search for it.

Common hiding places: a cache or old build still served, a different setting in the failing place, time zones and
day edges, empty lists, a swallowed error, two requests in an unexpected order.

If you cannot reproduce it, say so, and add the logging that will explain the next occurrence instead of
guessing at a fix.
