---
id: 02-coordination/channel
title: "Messages between sessions"
read-when: "At §0.5, and before sending, answering or ignoring a message between sessions."
part-of: orchestrate
---

# Messages between sessions

> **Read when:** before you send, answer or ignore one.

| Type | Means | Reply owed |
|---|---|---|
| `FYI` | you should know | no |
| `ASK` | I need an answer | yes |
| `CLAIM` | I take this shared surface | yes |
| `HANDOFF` | this item is yours | yes |
| `CONFLICT` | our plans collide | yes |

- **Direct messages** (list the live peers to find one, message it to reach it) are the fast way; the types and
  their duties hold there too.
- **The channel file** (`orch send`) is the shared record every session reads in full. `orch drain` it at
  §0.5, before every dispatch, before syncing and before every merge.
- **Answering retires:** `orch ack <id>`. Answer yours before your next dispatch.
- **Silence is not consent.** A question to a session whose heartbeat is stale goes to the user.
- State the fact, the consequence and what you need.
- A watcher on the channel (`orch monitor-cmd`) is only for a peer that cannot be messaged directly; it dies
  at a compaction.

## → NEXT

A claim or ruling: [`decisions-and-contracts.md`](decisions-and-contracts.md). A conflict you cannot settle:
the user. Then back to your step.
