---
id: 05-stages/step-11-targeted-tests
title: "§11 Targeted tests"
read-when: "In the batch check for database and integration tests, and when the milestone is otherwise complete after cleanup."
part-of: orchestrate
---

# `§11` Targeted tests

> **Read when:** before you run tests: in the batch check, and after cleanup. Runners and limits:
> `{{folder}}/project.md`.

**Need:** nothing else heavy running.

## Do

**Never a full suite, folder or package here.** Local evidence is the type check of changed packages, the tests of
changed files and of their importers, and the look. The full suite belongs to the project's pipeline. Reds outside
the changed area go to the next branch; inside it they are yours, old ones too.

1. Take `MIGLOCK` only to apply pending migrations and replay the seed, then release; test runs need none.
2. You run it from the milestone's tree: the targeted files (integration ones against the real local database),
   lint, type check, the production build if any.
3. In the background, one log per batch and one summary line in a result file; keep working.

**Do not be fooled.** Read counts and the log, not the exit code; a run of seconds ran nothing. A path argument
may match more than meant, an empty list may run everything: compare listed with ran. File lists need LF endings.
A killed run is not a failed one; kill only your own runner's process tree. Say what was not run. A red is mended
and only the red files are run again.

**Stop:** you are inside a batch check: go back to [`batch-build-and-check.md`](batch-build-and-check.md).

## Done when

Counts are green and recorded in the gate line. Nobody holds this but you (the hook remarks on heavy work beside
heavy work).

## → NEXT

[`../07-ship/final-acceptance-gate.md`](../07-ship/final-acceptance-gate.md), with the milestone complete.
