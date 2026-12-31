---
id: 05-stages/batch-build-and-check
title: "Batch: write first, check once at the end"
read-when: "Before the first build dispatch, when a builder hands in, and when the last slice of a batch is in."
part-of: orchestrate
---

# Batch check: once, at the end

> **Read when:** the last slice of a batch is in; also where one look per page is judged.

**Need:** every slice in and no builder running.

## Do: check once, one heavy thing at a time

1. Names and imports resolve, routes load, each app builds.
2. Type check of the changed packages, one at a time.
3. Lint, look guards, tests of files that import what changed: one background run.
4. Database and integration tests the builders listed: one run in the shared queue
   ([`step-11-targeted-tests.md`](step-11-targeted-tests.md)).
5. Mend by cause; small faults yourself, larger ones back to their author; rerun only what was red.
6. **The look** ([`step-9-validate.md`](step-9-validate.md)): one pair of eyes, by default one
   `qa-technical-validator`, each page on every device side by side, then the next. You read its pictures of new
   pages. Take the servers and the device by message first. Keep one picture of each page, on every surface and
   size, light and dark, in the scratch folder for the business readers.
7. Mend what it found, looking again only at what code cannot prove.
8. **Close:** write `BATCH <n>: PASS — slices · types · tests run/failed · look · not run` and the `QA` record (a
   tick without its record: held by the hook). Tick the slices, commit in small topic commits, delete the agent
   briefs and reports they came from ([`board/board.md`](board/board.md)), hand the machine over.

Read counts, not exit codes, and say what was not run. Nothing is done or finished before this; never let
thousands of files pile up uncommitted.

## One look per page

`<feature>/pages.md` has one row per page a milestone touches: `page`, one column per surface id of the project's
kinds, `touched by`, `waits for` (`n/a` where the page has no such surface; the form:
[`artifacts/00-overview.md`](artifacts/00-overview.md)).

A page is looked at fully **once**, when everything planned for it is in; while it `waits for` a later milestone
it only has to open without an error. A look cell stays empty until that look, then names the batch. A milestone
or feature does not close while a page it touched and that waits for nothing later has an empty cell. Held by the
hook.

## Done when

The `BATCH` line reads `PASS` and the slices are ticked.

## → NEXT

**A repair or emergency on the router's short route:** [`review-rounds.md`](review-rounds.md). Otherwise
[`step-9.5-db-scale.md`](step-9.5-db-scale.md).
