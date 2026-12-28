---
id: 00-core/rules/process-and-phases
title: "Rules: order, testing and finishing"
sections: ["6-8", "11"]
read-when: "Deciding order, who runs which check, whether something is done, or whether a fault is yours."
part-of: orchestrate
---

# Rules: order, testing, finishing

> **Read when:** deciding order, scope of testing, or whether something is finished.

## Fixed order

Plan, build, validate; each step gated before the next; a skipped step or layer is written `N/A` with its
reason. Build goes **database, then server, then screens**. Nothing is built on an unsettled layer beneath
it. Server and screens run side by side only against a contract that is agreed and frozen; a needed change is
reported, re-frozen and re-sent to both. An exploratory contract is built in series.

## Tests

- No agent, and not the lead either, runs the whole suite here; continuous integration owns it, where the project
  has one.
- Agents run only the small tests of their own files. You run the targeted checks once per batch
  ([`../../05-stages/batch-build-and-check.md`](../../05-stages/batch-build-and-check.md)).
- Mocks prove calls, not behaviour: data, rights, constraints and migrations are proven on the local stack,
  never on production. No local stack: say so and name what you used.

## Commit

A checked batch is committed in small topic commits, naming the tree (`git -C <tree>`, after confirming its
branch), before the next batch opens. Never stage what an agent is still writing. During a review of finished
work, commit as it is read.

## Fix what you find

A fault, failing test, race, unhandled error or missing coverage that you describe and do not fix is one you
shipped. "Unrelated", "out of scope" and "it was already broken" only say when it arrived. It becomes a task,
is sent, mended and checked again. A doubt is not a finding: open the file or read the row first. A red
test outside the area you changed is written as a task for the next branch, not mended in this one. The only
other exceptions are work the user dropped and things outside the repository, both said out loud.

## Loop until done

Keep going until every feature on the Board is green, its pull request reviewed `GREEN` and merged, or the
user has dropped it. A committed milestone or a merged phase is not a place to stop.

## → NEXT

**Back to:** the step you are in. About to stop: [`autonomy-and-stopping.md`](autonomy-and-stopping.md).
