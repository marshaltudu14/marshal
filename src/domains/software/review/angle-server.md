---
id: domains/software/review/angle-server
title: "Angle: server"
read-when: "you are sent the server angle."
part-of: {{command}}
---

# Angle: server

> **Read when:** you are sent the server angle.

## What you read

Everything in your area, whole, as it stands today, code nobody touched in this change included: entry points,
orchestration, services, data access, jobs, mails, tests, and the contract it was built against. Read the
project's conventions for layering, the live schema read-only where behavior depends on it, and current library
documentation rather than memory.

## What you hunt

- **Correctness**: wrong logic, boundaries, missing branches, unhandled or swallowed errors, broken transactions,
  partial success, rounding, days and time zones.
- Check each part against its promise, follow each journey from its end back to its start, and try to break it:
  two at once, twice, too late, too many, taken back, no connection, wrong person, old data.
- **Contract**: field names, nullability, error shapes, status codes and paging exactly as given.
- **Security at this level**: input validated at every boundary, authorization in the service, another person's or
  tenant's record unreachable, parameterized queries, no secret or personal data in logs or errors.
- **Speed and resources**: repeated queries per row, unbounded reads, missing paging or index, leaked connections,
  state held in one instance's memory.
- **Architecture**: layering kept; data access only where the project allows it.
- **Upkeep**: a file grown or given a second job instead of a new module; duplicated logic; superseded or
  unreachable code, deprecation shims, commented blocks, orphaned tests, stale exports and flags. Each survivor is
  blocking: delete, not deprecate. Not dead: what you can show is reached, migration files, database objects,
  generated output, and what the project says to keep.
- **Tests**: changed logic, state changes, rights, data integrity and error paths are tested; a mocked green over
  schema or rights is unproven; a test that replays the whole migration history or makes a targeted run take over
  about 30 seconds is a fault. Report missing tests; write none.
- **Words returned for display** say what to do or know, never how it was built or decided.

**Back to:** your own definition.
