---
id: 01-protocol/returns/review-audit
title: "Return format: readers, auditors, QA and pull request review"
sections: []
read-when: "Writing block 10 for a walker, and when findings of a reader or walker come back."
part-of: orchestrate
---

# Return: reading and walking

> **Read when:** Writing block 10 for a walker, and when findings of a reader or walker come back. A reader's
> return is in its own definition.

They report and change nothing.

```
REVIEWED   : <unit, files, pages or PR; what was not read>
MODE       : QUICK | DETAILED
SKILLS USED: <names, or N/A - reason>
NEEDED     : <what serves nobody in the brief, or what its person cannot finish>   (or OK)
BLOCKING   : <place or file:line> - <fault, the harm or the day that shows it> -> <mend>   (or NONE)
SHOULD-FIX : <fault of smaller harm>   (or NONE)
CHECKS RUN : <commands or read-only queries, or NONE - reading only>
STRENGTHS  : <what was done well>
PROOF OF READING : <what you read and played; the five riskiest things tried, each with its outcome; what you
             could NOT see>
ACCEPTANCE : <A<n>: MET - evidence | NOT MET - why | N/A - reason>
VERDICT    : PASS (clean) | FAIL (faults) - <one sentence>
```

A report without `PROOF OF READING` does not count.

Lines of a trade, before `PROOF OF READING`:

| Agent | Lines |
|---|---|
| any reader of code | `FILE ORG` (grown instead of split) · `DEAD CODE` (blocking) · `COVERAGE` (changed behaviour without tests) |
| `backend-reviewer`, `frontend-reviewer` | `ANGLES : each angle taken, with what was read, its riskiest things and outcomes, what was not read` · `CONTRACT : MATCHES \| DIVERGES - where` |
| `frontend-reviewer` | `GROUNDING` · `FIDELITY : PASS \| FAIL` · `STATES : implemented and missing` |
| `security-auditor` | `SURFACE` · `AUTHZ VERIFIED : confirmed on the live database, read-only` |
| `business-validator` | `SEAT : P1 \| P2 \| P3 and its organization` · `DAYS : days played and how each ended` · `VERDICTS : each page, field, button, rule, mail, limit - KEEP \| CHANGE \| ADD \| MERGE \| REMOVE` · `LATER` |
| `ux-reviewer` | `PAGES : page - KEEP \| CHANGE \| ADD \| MERGE \| REMOVE, the person behind it` · `STEPS : journeys with taps and decisions` · `LATER` |
| `qa-technical-validator` | `LOOK <surface id>`, one line per surface · `ROUTES` · `ROLE MATRIX` · `STATES` · `UI/UX` · `SEEDED` · `SEED GAPS` · `CONSOLE/NET` · `SCREENSHOTS` · `SEAM CHECK`; its verdict is `PASS \| FAIL` |
| `pr-reviewer` | `POSTED` · `SEAM CHECK` · `MISSING READING`; its verdict is `GREEN \| RED` |

## You judge it

A `PASS` is a recommendation. See each finding in the code or try it; dismiss a wrong one with the reason. A
clean report on a risky change with nothing tried is a rubber stamp: send it back with the attack you want
traced. A QA pass with no look, routes or screenshots is not a QA pass. A `SEED GAPS` entry is a seed
defect: mend the seed and send QA to the unwalked states.

## → NEXT

**Back to:** [`../sop-6-gate-record.md`](../sop-6-gate-record.md); a review wave is then recorded
([`../../05-stages/review-rounds.md`](../../05-stages/review-rounds.md)).
