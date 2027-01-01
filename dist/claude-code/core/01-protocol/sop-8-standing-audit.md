---
id: 01-protocol/sop-8-standing-audit
title: "SOP-8: six questions at every gate"
sections: ["6-8", "12"]
read-when: "With every gate record, and again at the milestone gate."
part-of: orchestrate
---

# SOP-8: the standing audit

> **Read when:** with every gate record, and at §12. Long runs drift from "will it hold" to "can the box be
> ticked".

```
AUDIT <slice>
NEEDED  : who uses this, on what day, under which brief
SCALE   : what breaks first at 100 times the rows, requests or organizations, and the evidence
SECURE  : who could reach it who should not, and what stops them where it is enforced
CLEAN   : what this superseded and that it is gone
COVERED : <n>/<n> requirement ids owned · unowned <ids or none> · deferrals disposed <n>/<n>
VERIFIED: what I checked myself
```

- A decision without a brief is `BLOCKED`; a brief whose reason names only code is a `FAIL`.
- "Fine for now" is not an answer to SCALE. If you cannot name what breaks first, you have not looked. At
  §9.5 it is measured, not reasoned.
- On a sensitive surface SECURE belongs to the security reader; you verify its finding.
- An unowned id, or a planned deferral without its row, is `BLOCKED`.
- "The agent said so" is not VERIFIED.

What it turns up is work: task it, dispatch it, check it.

## → NEXT

**Back to:** [`sop-6-gate-record.md`](sop-6-gate-record.md).
