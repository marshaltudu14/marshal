---
id: 06-team/agent-channel
title: "The agent channel: a wave tells each other facts, and you read all of it"
sections: ["6-8"]
read-when: "Before dispatching a wave of two or more agents."
part-of: {{command}}
---

# The agent channel

> **Read when:** before a wave of two or more agents.

Agents in a wave share the tree, so they can see each other's files, but not why they changed or whether they
are finished. They tell each other over `orch`, each with a **child id** `<your ORCH id>.<slice>` in
`ORCH_ID`. No registration is needed; a child never shows as a session. An agent does not have your `orch`
function: write the full command ([`../02-coordination/orch-cli.md`](../02-coordination/orch-cli.md)) with the
real package path in its block, `<orch>` below.

**Before dispatch, prime each child**, or its first read returns the whole history:

```bash
ORCH_ID=<PARENT>.<SLICE> <orch> drain > /dev/null
```

## The wave block, pasted into every prompt of the wave

Never into a reviewer's brief.

```
CONCURRENT WAVE: you are one of these agents, running now in this tree:
  <slice> <task> owns <paths>     (one line each; mark "you")
SHARED CONTRACT (frozen): <signature>. Nobody changes it alone.
YOUR SEAM: <what you consume or provide>. Build against the contract; do not wait or rebuild it.
Their files are not yours: read, never edit.
YOUR CHANNEL ID: <PARENT>.<SLICE>
  Post a fact when it becomes true (a changed contract, a path you took, a shared helper, a finished seam,
  a trap in shared code):
    echo "<fact>" | ORCH_ID=<id> <orch> send ALL FYI "<subject>"
  Read on starting, before a shared seam, and before reporting:
    ORCH_ID=<id> <orch> inbox
  Never wait for a reply, never poll, use FYI only.
  Last act: send ALL FYI "SLICE CLOSED <SLICE>"
A collision, or a contract that does not fit, is a question for the lead (a message to "main"),
never for a peer.
```

## Yours

Read the channel at every return (`orch chat`). What two agents agree between themselves is a proposal until
you accept it. Delivery is not acknowledgement: what must be true for the wave belongs in the frozen
contract, not in a message. When the wave is accepted: `rm -f .git/orchestration/read/<PARENT>.*`. At the
milestone's close, `orch gc`.

## → NEXT

**Back to:** [`wave-dispatch.md`](wave-dispatch.md).
