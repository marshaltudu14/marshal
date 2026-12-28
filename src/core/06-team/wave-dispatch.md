---
id: 06-team/wave-dispatch
title: "Waves: the blocking work first, then everything it unblocks at once"
sections: ["3", "6-8"]
read-when: "Cutting a task list, and at the top of every layer before dispatching."
part-of: orchestrate
---

# Waves

> **Read when:** cutting tasks, and before dispatching a layer. Before it: the milestone is open.

**Serial work is the exception you justify.** Independent slices (no shared path, no data dependency) go out
in one message.

## The shape

- **W1, blocking only:** migration and schema, frozen contracts and shared types, design tokens, the
  authorization boundary. Often one agent. Keep it as small as it can be. It is proven alone (migration
  applied locally, its own tests run) and then frozen: a needed change is "stop and report".
- **W2 and later:** every slice whose needs are accepted.

Waves are for planning; **dispatch is rolling.** As soon as a return is accepted, what it unblocks goes out.

## The bounds

1. Two writers never share a path in one tree.
2. You read every diff, so send no more than you will read.
3. Stay within the agent limit of the project facts (held by the hook; without a line, six, three writing). Tests, type checks and servers are what load a machine: they run once, at the end of the batch
   ([`../05-stages/batch-build-and-check.md`](../05-stages/batch-build-and-check.md)).

A wave of one usually means the cut is wrong.

## Fake dependencies

| It feels like | What to do |
|---|---|
| Screens need the server's types first | freeze the contract in W1; server and screens both go in W2 |
| B is easier once A is done | send both |
| I want to see A's approach before briefing B | decide the approach yourself and brief both |
| A and B want the same file | cut the slices along files, or merge them; do not queue the wave |

## Across milestones and features

Two open milestones may send slices in one message when paths are disjoint and at most one writes the
database ([`../05-stages/artifacts/concurrent-milestones.md`](../05-stages/artifacts/concurrent-milestones.md)).
Read-only work (discovery, planning tracks, readers) runs beside anything.

## Agents that need to tell you or each other

- An agent reaches you while running (a message to `main`); you reach it by its id, which resumes it with
  its context. Resume only to mend or extend **its own** slice; a new task is a new agent. An agent the user
  stopped cannot be resumed: start a new one that reads the files first, and free any lock it held.
- Check what an agent says before relaying it to another.
- A wave of two or more also gets the shared channel: [`agent-channel.md`](agent-channel.md).

## → NEXT

Write each prompt: [`../01-protocol/sop-4-delegation-template.md`](../01-protocol/sop-4-delegation-template.md).
Returns: [`../01-protocol/sop-6-gate-record.md`](../01-protocol/sop-6-gate-record.md).
