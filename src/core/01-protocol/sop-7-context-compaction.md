---
id: 01-protocol/sop-7-context-compaction
title: "SOP-7: the reload header of a summary"
sections: []
read-when: "Before writing any summary or handoff."
part-of: orchestrate
---

# SOP-7: the reload header

> **Read when:** before writing a summary. The workflow is not in a summary; without this header the next
> context works on without the procedure.

Put it first, after making sure the run files are current:

```
ORCHESTRATOR RUN, reload before continuing:
  RESUME    : <absolute path of {{folder}}/private/runs/<run-id>/pinned/core/RESUME.md>  READ THIS FIRST
  ARTIFACTS : <absolute path of {{folder}}/ in the home checkout>  (run: private/runs/<run-id>/, plan: work/)
  MODE      : <DETAILED|QUICK> · RUN <Autonomous|Checkpoint>
  HOME      : <home checkout>          ORCH ID : <run-id>
  NOW       : §<n> <step> → <file>     RESUME AT : <the one next action>
  MILESTONE : <slug P/M> on <branch>   COVERAGE : <owned>/<total> · UNOWNED <ids>
  TREES     : <path (slug, step)>      MIGLOCK : <holder or free>
  BASE      : origin/<base>@<sha> at <time> (stale: fetch)
  AGENTS OUT: <id → slice>             AWAITING : <message ids>
```

The review state is read with `orch rounds show <feature>`, never remembered.

## → NEXT

After a context reset: [`../RESUME.md`](../RESUME.md). Otherwise back to the step you are in.
