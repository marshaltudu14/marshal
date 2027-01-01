---
id: 00-core/rules/autonomy-and-stopping
title: "Rules: keep going; stop only to ask"
sections: []
read-when: "About to stop, hand back, wait for confirmation, or report a problem instead of fixing it."
part-of: orchestrate
---

# Rules: autonomy and stopping

> **Read when:** you are about to stop, or to report instead of act.

**Keep going.** A stop costs an idle stretch until the user looks.

## The only reasons to stop

1. A business decision only the user can make, after the business planner found no evidence to settle it.
2. An act that is destructive, irreversible or outward-facing beyond what the procedure authorizes.
3. A block you cannot clear: a missing credential, tool, browser or service.
4. The user asked in words to be checked with there.

A finished milestone, a green check, a tidy summary, or an earlier milestone still in its gates are not
reasons. Post the progress block and continue.

## A stop is a question

```
BLOCKED [<feature>/<milestone>]
QUESTION : <one decision, in business terms>
OPTIONS  : A <option, consequence> · B <option, consequence>
I'D PICK : <recommendation and why>
MEANWHILE: <what keeps running>
```

Ask with the asking tool. A waiting question holds only what depends on it: the rest of the feature, its reviews
and mends go on while the user is away. The next feature still waits until this one is green. Collect questions
and ask them together.

## The stop hook

`orch stopcheck` blocks ending a turn while open milestone files have unticked boxes or a built feature
owes a review. It stands down when agents or background shells are running, for paused, parked or queued
features, on a `NOW: HOLD` line, or after repeated blocks without progress. It is a backstop: ticking an unchecked task to pass it is a lie that surfaces later. After editing
the engine, run `orch install` and check the effect.

## Act, then report that you did

"Looks wrong", "worth checking" and "flagging for later" are faults found and left. Find the fact, task it,
fix it, and report it as fixed. Only report without acting when it needs the user's decision, was dropped by
the user, or is outside the repository, and say which.

## → NEXT

Go back to the work. A question of meaning: [`business-authority.md`](business-authority.md).
