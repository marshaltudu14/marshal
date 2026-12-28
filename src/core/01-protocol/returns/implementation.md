---
id: 01-protocol/returns/implementation
title: "Return format: implementation agents"
sections: []
read-when: "Writing block 10 for a building agent, and when its report comes back."
part-of: orchestrate
---

# Return: implementation

> **Read when:** Writing block 10 for a building agent, and when its report comes back.

For `backend-implementer`, `frontend-builder`, `test-engineer`, `refactor-optimizer`, `dead-code-cleaner`.

```
SLICE      : <id> - <one line>
MODE       : QUICK | DETAILED
SKILLS USED: <names, or N/A - reason>
DECISIONS  : <each choice a person would notice> - <brief line | ASKED>   (or NONE; chosen from code = ASKED)
CHANGES    : <path> - <what> - <+added/-removed>
NEW FILES  : <path> - <why a new module>   (or N/A)
DELETED    : <path or symbol> - <what superseded it> - <proof nothing reaches it>   (or NONE - superseded nothing)
TESTS      : <covered> | SKIPPED: <what, and why it cannot be wrong>   (DETAILED: SKIPPED: none)
CHECKS RUN : <exact commands and results; no suite run>
FOR YOU TO RUN : <exact commands, files by name>
NOT TRUE ANY MORE : <help, assistant answers, documents this change made wrong>   (or NONE)
NOT DONE   : <left out, why>   (or N/A)
RISKS      : <problems outside the slice, not mended>   (or N/A)
ACCEPTANCE : <A<n> or quoted row: MET - evidence | NOT MET - why | N/A - reason>
VERDICT    : DONE | PARTIAL | BLOCKED - <one sentence>
```

Lines of a trade, before `VERDICT`:

| Agent | Lines |
|---|---|
| builders of server and screens | `CONTRACT : HELD \| NEEDS CHANGE - what and why` |
| `frontend-builder` | `GROUNDING : plan, rules, rulings read; sibling screens; shared parts; new look-alike none` · `FIDELITY : tokens, states, access, where the design was silent` · `ROUTES BUILT : route, states, seeded record that opens it` |
| `dead-code-cleaner` | `SUSPECTED, NOT DELETED` · `KEPT DESPITE APPEARANCE` · `DEAD DATABASE OBJECTS` (reported, not dropped) · `MISNAMED SURVIVORS`; no `NEW FILES` |
| `refactor-optimizer` | `BEHAVIOR : PRESERVED - the tests that prove it` |

Disbelieve first: `CHANGES` (read the diff), `DECISIONS: NONE` on a slice that drew a screen, `DELETED: NONE`
on a slice that replaced something, `CHECKS RUN`, `RISKS: N/A` on a sign-in, money or data path.

## → NEXT

**Back to:** [`../sop-6-gate-record.md`](../sop-6-gate-record.md).
