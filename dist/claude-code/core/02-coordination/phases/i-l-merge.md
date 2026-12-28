---
id: 02-coordination/phases/i-l-merge
title: "Integration I to L: push, merge, release"
read-when: "At §13 and §14; the freshness check at the very moment of merging."
part-of: orchestrate
---

# I to L

> **Read when:** at §13 and §14. Before it: F to H done on the current base.

**I. Push** with `--force-with-lease` if rebased. The request says what was built, what came in from the
base, what was resolved and how, and what was checked after syncing.

**J. Fresh at the moment of merge.** Fetch again. If the base moved, do not merge: back to F.

**K. Several ready at once:** shared infrastructure, then schema and contracts, server, features, screens,
clean-up. Two requests on one surface are never merged independently: land one, rebase and check the other on
it.

**L. After the merge:** confirm the base holds it; look for damage; remove the tree and branch; `orch mergeq
done`, release the lock, `orch reap --apply`, `orch send ALL FYI "merged <branch>"`; rebase your other quiet
trees; `orch sweep` if it was your last feature.

## → NEXT

Teardown, in the same turn: [`../../07-ship/closeout.md`](../../07-ship/closeout.md).
