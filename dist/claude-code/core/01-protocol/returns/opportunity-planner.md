---
id: 01-protocol/returns/opportunity-planner
title: "Return format — the opportunity planner (§2.5)"
sections: ["2.5"]
read-when: "Dispatching the §2.5 opportunity planners, and when their blocks come back."
part-of: orchestrate
---

# Return format — the opportunity planner (`§2.5`)

> **Read when:** sending this planner, and when its block comes back.

> Same agent as `§1.5`, **different question**, and therefore its own block. One per domain, in
> parallel. It is asked what the product *should* have, not what the request means. It proposes
> only; it decides nothing and builds nothing.

```
DOMAIN        : <the one domain / surface / role this planner was given>
MODE          : QUICK | DETAILED
SKILLS USED   : <names, or N/A — reason>
GROUNDING     : <what you actually read to form these — doc sections, files, live-schema facts>
TODAY         : <what a real user of this domain can do now, and where the day gets manual,
                repetitive, blind, or error-prone>   (evidence, not impression)
UNLOCKED      : <what the feature being built now makes newly possible or newly worth doing>
RECOMMEND     : <NN. title> — WHAT: <one line> — WHY: <the business value, whose day it improves,
                what it prevents> — TRIGGERED BY: <what in TODAY/UNLOCKED makes this worth doing
                now> — EFFORT: S | M | L — DEPENDS ON: <what must exist first, or NONE> —
                SENSITIVE: <money | authorization | personal data | changes an existing production
                flow | none> — CONFIDENCE: <how sure you are this is genuinely wanted, and why>
                (one block per recommendation, ordered by value-to-effort, best first)
FOLD-IN       : <any recommendation that is materially cheaper built WITH the current feature than
                after it, and why>   (or NONE)
NOT RECOMMEND : <the plausible-sounding thing you deliberately did NOT propose> — <why it would
                hurt: complexity, conflict with an existing rule, wrong for this business>
                (or NONE — this is what proves you filtered rather than brainstormed)
GAPS FOUND    : <existing product gap, defect, or friction you found while looking — reported so
                the lead can task it>   (or NONE)
NOTHING MORE  : <state it plainly if this domain genuinely needs nothing else, and say what you
                searched to justify that>   (or N/A — recommendations above)
VERDICT       : DONE | PARTIAL | BLOCKED — <one sentence>
```

## Check it: grounded or invented?

`GROUNDING` is real; `TODAY` describes the product as it is; each `TRIGGERED BY` rests on something observed;
an empty `NOT RECOMMEND` on a rich domain is a brainstorm, send it back. Drop what has no ground before the
user sees it.

## → NEXT

**Back to:** [`../../05-stages/step-2.5-opportunity.md`](../../05-stages/step-2.5-opportunity.md).
