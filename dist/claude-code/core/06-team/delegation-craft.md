---
id: 06-team/delegation-craft
title: "Standing rules for every prompt, and how to cut work"
sections: []
read-when: "Filling block 9 of a prompt, or when an agent returns something you did not ask for."
part-of: orchestrate
---

# Standing rules and craft

> **Read when:** filling block 9, or when a return surprised you.

## Block 9: paste these

- Work only in the tree named. Never change repository state.
- Never touch the shared stack: no start, stop, reset, migration or new database. Migrations are files only;
  nobody applies or pushes them to any database.
- Never run the whole test suite or a repository-wide test, type check or lint. Never fix an unrelated failure
  you meet: report it.
- A targeted run that takes more than about half a minute is a defect to report, not to wait out. Database
  tests use the prepared test database; no test replays all migrations.
- Leave no database and no process behind; one heavy process at a time.
- Test first: a failing test that states the requirement, then the code, then clean-up. A fixed bug gets a
  test.
- Keep the project's layering. Fetch current documentation for a library before using it.
- Never invent a business rule and never build what you were not asked: stop and report the question. A
  blocked slice costs one round trip; an invented rule ships and then looks decided.
- The product documents are read-only to you.
- Data changes are backward compatible and forward-only.
- Edit with the read, edit and write tools; a script only for one mechanical change across many files.
- When something blocks you, tell the lead at once (a message to `main`) and go on with what is
  unblocked.

## Cutting the work

- One slice, one deliverable, one layer, its own paths: "the add service and its tests", then "the list
  screen with its states". Never "build the feature".
- Agents keep nothing: fold the accepted result of one slice into the next prompt.
- A fixed defect gets a test that fails without the fix.
- A schema change over live data is cut as expand, fill, contract, across milestones.

## After a return

It is a claim. Read the diff, including what the report leaves out
([`../01-protocol/sop-6-gate-record.md`](../01-protocol/sop-6-gate-record.md)). Work outside the slice, or a
rule nobody decided, is a `FAIL`, and the question behind it goes to its owner
([`roster.md`](roster.md)). A UI report whose `GROUNDING` line is empty, or that adds a look-alike of a
shared part, goes back.

## → NEXT

**Back to:** [`../01-protocol/sop-4-delegation-template.md`](../01-protocol/sop-4-delegation-template.md).
