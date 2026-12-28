---
id: 02-coordination/00-overview
title: "Other sessions work in this repository too"
sections: ["0.5"]
read-when: "At §0.5, and whenever you catch yourself assuming you are alone."
part-of: orchestrate
---

# Other sessions work in this repository too

> **Read when:** at §0.5, before any branch is cut.

Other sessions run this procedure on the same repository, merge into the same base and cannot see your
context. Assume one exists even when you find none.

- **The base moves.** `origin/<base>`, freshly fetched, is the only truth; your local ref is stale.
- **Unmerged work is real.** A branch not yet in the base has not landed yet. Design around it.
- **Build side by side, integrate one at a time.**

| File | When |
|---|---|
| [`orch-cli.md`](orch-cli.md) | The tool, your id and heartbeat |
| [`channel.md`](channel.md) | Before sending, answering or ignoring a message |
| [`decisions-and-contracts.md`](decisions-and-contracts.md) | Shared surfaces, claims, rulings |
| [`phases/a-e-start.md`](phases/a-e-start.md) | Discover, register, cut, build |
| [`phases/f-h-sync.md`](phases/f-h-sync.md) | Before a pull request is opened or updated |
| [`phases/i-l-merge.md`](phases/i-l-merge.md) | Push, merge, release |
| [`cleanup-and-reaping.md`](cleanup-and-reaping.md) | Reaping and end of session |
| [`non-negotiables.md`](non-negotiables.md) | Before anything that can overwrite or discard |

## → NEXT

[`orch-cli.md`](orch-cli.md), then [`../05-stages/step-0.5-coordinate.md`](../05-stages/step-0.5-coordinate.md).
