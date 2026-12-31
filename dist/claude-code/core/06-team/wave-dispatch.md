---
id: 06-team/wave-dispatch
title: "Waves: the blocking work first, then everything it unblocks at once"
read-when: "Cutting a task list, and at the top of every layer before dispatching."
part-of: orchestrate
---

# Waves: the blocking work first, then everything it unblocks at once

> **Read when:** cutting tasks, and before dispatching a layer.

**Need:** the milestone open.

## Do

**Serial work is the exception you justify.** Independent slices (no shared path, no data dependency) go out in
one message.

1. **W1, blocking only:** migration and schema, frozen contracts and shared types, design tokens, the
   authorization boundary. Often one agent. Keep it as small as it can be. It is proven alone (migration applied
   locally, its own tests run) and then frozen: a needed change is "stop and report".
2. **W2 and later:** every slice whose needs are accepted. Waves are for planning; **dispatch is rolling**: as
   soon as a return is accepted, what it unblocks goes out.
3. **Cut:** one slice, one deliverable, one layer, its own paths ("the add service and its tests", then "the list
   screen with its states"), never "build the feature". Agents keep nothing: fold the accepted result of one slice
   into the next prompt. A fixed defect gets a test that fails without the fix. A schema change over live data is
   cut as expand, fill, contract, across milestones.
4. **Bounds:** two writers never share a path in one tree. You read every diff, so send no more than you will
   read. Tests, type checks and servers load a machine: they run once, at the end of the batch. A wave of one
   usually means the cut is wrong.
5. **Fake dependencies:**

   | It feels like | What to do |
   |---|---|
   | Screens need the server's types first | freeze the contract in W1; server and screens both go in W2 |
   | B is easier once A is done | send both |
   | I want to see A's approach before briefing B | decide the approach yourself and brief both |
   | A and B want the same file | cut the slices along files, or merge them; do not queue the wave |

6. Two open milestones may send slices in one message when paths are disjoint and at most one writes the database
   ([`../05-stages/artifacts/concurrent-milestones.md`](../05-stages/artifacts/concurrent-milestones.md)).
   Read-only work (discovery, planning tracks, readers) runs beside anything.
7. An agent reaches you while running (a message to `main`); you reach it by its id, which resumes it with its
   context. Resume only to mend or extend **its own** slice; a new task is a new agent. An agent the user stopped
   cannot be resumed: start a new one that reads the files first, and free any lock it held. Check what an agent
   says before relaying it to another. A wave of two or more also gets the shared channel:
   [`agent-channel.md`](agent-channel.md).
8. Write each prompt: [`../01-protocol/sop-4-delegation-template.md`](../01-protocol/sop-4-delegation-template.md).

## Done when

Every slice whose needs are accepted is out.

## → NEXT

[`../01-protocol/sop-6-gate-record.md`](../01-protocol/sop-6-gate-record.md), as returns come in.
