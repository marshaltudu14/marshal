---
id: 01-protocol/sop-3-status-block
title: "SOP-3: status block and progress block"
sections: []
read-when: "After a gate and at a step change, when unsure of the lines."
part-of: orchestrate
---

# SOP-3: status and progress blocks

> **Read when:** writing either block. The user follows the run through them.

**After a gate** (in quick mode one per wave):

```
[<feature>/<milestone>/<slice>] <agent> @ <tree> → <DONE|PARTIAL|BLOCKED>
GATE   : <PASS|FAIL|BLOCKED|READ> — <why>
REVIEW : <units green/total | not yet>
AUDIT  : NEEDED · SCALE · SECURE · CLEAN · COVERED <n>/<n> UNOWNED <ids> · VERIFIED <what>
NEXT   : <next task or step>
TASKS  : <done>/<total> · MODE <…>
LIVE   : <…>  MIGLOCK: <…>  TREES: <n>
EXTERN : base origin/<base>@<sha> (<n> new) · others: <ORCH:branch …, or none observed>
MAIL   : <unread> · awaiting <ids, or clear>
```

`EXTERN` is never left out: a session that stops printing it has started assuming it is alone.

**At a step change:**

```
━━ <slug> <P/M> · §<n> <name> · milestone <m>/<n> · feature <a>/<b>
PAIR   : M<a> <done>/<total> + M<b> <done>/<total> (or M<a> alone: <reason>)
SEATS  : database writer <M> · test server <M> · QA walk <M>
READ   : <files opened for this step>
DONE   : <what the last step produced>
NOW    : <what this one will do>
COVER  : <owned>/<total> · UNOWNED <ids> · open deferrals <n>
BLOCKED: <what, on whom, or nothing>
```

A step without a `READ` line was improvised. Update the task list and the Board's `NOW:` line in the same
action.

## → NEXT

**Back to:** the step you are in.
