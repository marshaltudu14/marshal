---
id: 05-stages/artifacts/prd
title: "The product requirements and the coverage check"
read-when: "Writing the PRD at §2.7, and every time coverage is checked."
part-of: orchestrate
---

# `<feature>/requirements.md` (PRD)

> **Read when:** writing it, or running the coverage check. Template:
> [`templates/PRD.template.md`](templates/PRD.template.md).

Personas and entry points, flows end to end, non-goals, open questions, and one row per requirement:
`PRD-<brd>.<n>` (the number names the business requirement it serves), acceptance criterion you could show on
screen, its states, owned by which milestone. "Saving works well" is not a requirement; "doing it twice
returns to the first state and survives a reload" is.

- Every `PRD-<n>` serves one `BRD-<n>`; otherwise it is invented scope.
- Every `PRD-<n>` is owned by exactly one milestone, filled at `§3`.
- Ids are permanent.
- It is written in full. About 120 lines is where you ask whether the feature was cut too large; no
  requirement is shortened or dropped to fit.

## Coverage

`COVERAGE: <owned>/<total> PRD ids owned · UNOWNED: <ids | none>`. Owned means claimed by a queued milestone,
or by a committed one **that demonstrated it in QA**. Run it at `§3`, at every gate, at every reground (a hard
stop) and after any BRD change. It also compares the ids: each `BRD-<n>` of `business.md` and each
`PRD-<n>` of `requirements.md` has its line in `feature.md`, and `feature.md` has no other; a difference is
mended from the full file before anything else ([`00-overview.md`](00-overview.md)). What is unowned gets a milestone or goes to the user; never a note.

## → NEXT

[`plan-file.md`](plan-file.md), from [`../step-3-plan-and-delegation-map.md`](../step-3-plan-and-delegation-map.md).
