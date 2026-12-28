---
id: 01-protocol/returns/business-planner
title: "Return format — the business planner (§1.5)"
sections: ["1.5"]
read-when: "Dispatching business-planner at §1.5 or on any out-of-band business query, and when its block comes back."
part-of: orchestrate
---

# Return format — the business planner (`§1.5`)

> **Read when:** sending this planner, and when its block comes back.

> `business-planner` produces the business case, runs no tests, and changes nothing. It has its
> **own** block — not the planning one — because what it hands back is a set of business
> decisions rather than a technical specification.

```
BUSINESS CASE : <the feature in one line, as a business outcome>
MODE          : QUICK | DETAILED
SKILLS USED   : <names, or N/A — reason>
BRIEFS        : one BUSINESS BRIEF (SOP-10, full form) per part of the feature, with two unlike organizations
                and a day that goes wrong; the lines below summarize them
PROBLEM       : <the real problem under the request>
PERSONAS      : <role> — <what changes for them> — <what they must never be able to do>
OUTCOME       : <the business value, and how success is observed>
FIT           : COMPATIBLE | COMPATIBLE-WITH-CHANGES | CONFLICTS — <one line>
FITS PATTERN  : <the existing feature/flow this extends, and where it lives>  (or NONE — new ground)
CONFLICTS     : <existing documented rule or shipped flow this contradicts> → <what must give>
                (or NONE)
RETIRES       : <rule / flow / behavior this makes obsolete — so its code and doc entry die with it>
                (or NONE)
VERDICTS      : <each part> - keep | change | add | merge | remove | later - <the person and task>
RULES         : <who may do what, when, under which condition, and what happens>  (one per line,
                testable, with numbers and their boundaries)
STATES        : <state> → <state> on <event>   (or N/A — no lifecycle)
WHAT-IFS      : <condition> → <the behavior the business wants>   (or UNDECIDED → listed below)
DATA HISTORY  : <what happens to records that already exist>  (or N/A)
SCOPE IN      : <what this piece of work covers>
SCOPE OUT     : <deliberately excluded> — <why>
LATER         : <natural follow-on work>  (or NONE)
ANSWERED      : <question you would otherwise have asked> → <answer> — <evidence: doc section /
                file:line / live-schema fact>   (one per line)
OPEN DECISIONS: <what only the owner can decide> → <option A vs option B, trade-off in business
                terms> — RECOMMEND: <pick + one-line reason>   (one per line, or NONE)
RISK          : <who is hurt if this is wrong, and is it reversible>
SENSITIVE     : <money | authorization | personal data | changes an existing production flow |
                none> — <one line>
DOC DRIFT     : <where the product doc and the shipped code already disagree>  (or NONE)
HANDOFF TO    : the lead — §2 CLARIFY (the grill), carrying OPEN DECISIONS as its agenda
VERDICT       : DONE | PARTIAL | BLOCKED — <one sentence>
```

## How you use it

- `OPEN DECISIONS` is the agenda of §2; you do not settle one by taste.
- `SENSITIVE` and `FIT` decide `AUTO` mode: sensitive or conflicting work is `DETAILED`.
- `RULES`, `WHAT-IFS`, `STATES` and scope are pasted into later prompts.
- Spot-check the `ANSWERED` lines that would change the build; one you cannot verify is open.

## → NEXT

**Back to:** [`../../05-stages/step-1.5-business-case.md`](../../05-stages/step-1.5-business-case.md).
