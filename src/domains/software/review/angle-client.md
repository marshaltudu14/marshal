---
id: domains/software/review/angle-client
title: "Angle: client"
read-when: "you are sent the client angle."
part-of: {{command}}
---

# Angle: client

> **Read when:** you are sent the client angle.

## Read before you judge

The feature's requirements and any plan or design spec; the project's design rules in full (in `{{folder}}/project.md`,
with the design skill it names, when you have it, whose critique is your lens); and at least three sibling screens
of the same kind, to know the established composition. A review from the diff alone repeats the author's blind
spots. Read the area whole, code nobody touched in this change included, or name what you did not. Check current
library documentation rather than memory.

## What you hunt

- **Design system**: every color, size, space, radius, shadow and motion traces to a token; the signature element
  is as specified; real fonts and assets load; light, dark, every size the product is used at, reduced motion and
  visible keyboard focus hold. A distinctive design flattened into a generic template is a fault.
- **Reuse**: a private lookalike of a shared part is blocking; name the part it should have used.
- **Composition**: matches siblings and the project's page patterns and reference page; no list reached only by
  scrolling past another.
- **States**: loading, empty with a next action, error with retry, success, no-right, very full.
- **State and data**: stale values, races, missing cleanup, repeated requests, needless redraws, unbounded lists.
- **Contract**: types, fields, error shapes and paging exactly as given.
- **Access**: labels, keyboard, screen reader, touch size.
- Check each part against its promise, follow each journey from its end back to its start, and try to break it:
  two at once, twice, too late, too many, taken back, no connection, wrong person, old data.
- **Words** say what to do or know, never where data came from, how it was decided, internal status words or
  implementation terms.
- **Upkeep**: a file grown or given a second job instead of a new module; superseded or unreachable code, shims,
  commented blocks, orphaned tests, stale exports, styles and flags, each blocking.
- **Tests** of logic, state changes, validation and error paths exist. Report missing ones; write none.

You never open a browser, simulator or device. What depends on how the page looks you report as **asserted from
source, not observed**, naming the route or screen, state and size to look at.

**Back to:** your own definition.
