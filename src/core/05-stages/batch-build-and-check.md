---
id: 05-stages/batch-build-and-check
title: "Batch: write first, check once at the end"
read-when: "Before the first build dispatch, when a builder hands in, and when the last slice of a batch is in."
part-of: orchestrate
---

# Batch: code first, one check at the end

> **Read when:** dispatching build slices, receiving one, or closing a batch.

A test run, type check, server start and look cost minutes and most of the machine; paid per slice by several
agents they cost more than the code.

## 1 · What a batch is

One milestone, or the active pair: at most about ten slices or twenty screens. A single fix or an emergency is
a batch of one.

## 2 · Foundation first

What everything stands on (migration, frozen contract, shared page part, rights rule) is read whole, applied
and tested before the rest is written.

## 3 · Write

- Two or three builders at a time on separate paths, within the project facts' limit; when one hands in, the
  next goes out.
- A builder runs only the small tests of its own files (no database, no server): once when complete, once
  after mending, one command at a time, one worker. It writes all tests and lists the rest under
  `FOR YOU TO RUN`.
- You read every hand-in the same turn ([`step-8.5-conformance.md`](step-8.5-conformance.md)). Its record says
  `READ, checks at batch <n>`; it may be committed as written, never called done.
- Readers of **other** features and help texts may run beside the writing. No servers or devices while anyone writes.

## 4 · Check: once, one heavy thing at a time

Starts when every slice is in and no builder runs.

1. Names and imports resolve, routes load, each app builds.
2. Type check of the changed packages, one at a time.
3. Lint, look guards, tests of files that import what changed: one background run.
4. Database and integration tests the builders listed: one run in the shared queue
   ([`step-11-targeted-tests.md`](step-11-targeted-tests.md)).
5. Mend by cause; small faults yourself, larger ones back to their author; rerun only what was red.
6. **The look**: one pair of eyes, by default one `qa-technical-validator`, each page on every device side by side, then the next
   ([`step-9-validate.md`](step-9-validate.md)). You read its pictures of new pages. Take the servers and the device by message first. Keep one picture of each
   page, on every surface and size, light and dark, in the scratch folder for the business readers.
7. Mend what it found, looking again only at what code cannot prove.

Read counts, not exit codes, and say what was not run.

## 5 · One look per page

`<feature>/pages.md` has one row per page a milestone touches: `page`, one column per surface id of the
project's kinds, `touched by`, `waits for` (`n/a` where the page has no such surface; the form:
[`artifacts/00-overview.md`](artifacts/00-overview.md)).

A page is looked at fully **once**, when everything planned for it is in; while it `waits for` a later
milestone it only has to open without an error. A look cell stays empty until that look, then
names the batch. A milestone or feature does not close while a page
it touched and that waits for nothing later has an empty cell. Held by the hook.

## 6 · Close

Write `BATCH <n>: PASS — slices · types · tests run/failed · look · not run` and the `QA` record (a tick
without its record: held by the hook). Tick the
slices, commit in small topic commits, delete the agent briefs and reports they came from
([`board/board.md`](board/board.md)), hand the machine over. Nothing is done or finished before this; never
let thousands of files pile up uncommitted.

## → NEXT

Dispatching: [`step-6-8-build.md`](step-6-8-build.md) with
[`../06-team/wave-dispatch.md`](../06-team/wave-dispatch.md). Closed:
[`step-9.5-db-scale.md`](step-9.5-db-scale.md).
