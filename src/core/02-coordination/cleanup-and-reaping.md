---
id: 02-coordination/cleanup-and-reaping
title: "Reaping and sweeping shared state"
read-when: "At §0.5, after a merge, at the end of the session, and when you find state of a session you cannot see."
part-of: orchestrate
---

# Reaping

> **Read when:** at §0.5, after a merge, at the end, or on finding orphaned state.

A crashed session cleans nothing, so peers do it. `orch reap` judges each session by heartbeat and by git:

| Heartbeat | Work | State | Do |
|---|---|---|---|
| fresh | unmerged, or merged with its run in use | `LIVE` | leave |
| fresh | merged or gone | `LEAKED` | ask the owner to sweep |
| old | merged or gone, its run in use | `HELD` | leave; see below |
| old | merged or gone | `DEAD` | `--apply` reaps |
| old | unmerged | `ORPHANED` | never delete; ask the user |
| old | cannot be told | `UNCLEAR` | check the branch by hand first |
| none | any | `LEGACY` | treat as live; never reap |

A run is in use while it has an open feature or its Board changed in the last seven days. When a `HELD` run's
owner is gone for good, ask the user; on their word, `ORCH_ID=<its id> orch sweep`.

- Run it at §0.5 and at each integration point; `--apply` when sure of the base you pass.
- An old shared notes file of an earlier scheme may hold intent nobody received: resend it through the
  channel, record rulings and claims, and keep the file until nothing depends on it.
- Messages everybody has read and dead sessions are cleared by `orch gc` and `orch reap --apply`.
- The run files (`{{folder}}/work/` and `private/`) have their own keep, close and delete table:
  [`../05-stages/board/board.md`](../05-stages/board/board.md).
- `orch sweep` at your end releases locks, stops the heartbeat and removes your files; it refuses while your
  branch has unmerged commits.

## → NEXT

After a merge: `orch mergeq done`, release the lock, then [`../07-ship/closeout.md`](../07-ship/closeout.md).
At §0.5: [`../05-stages/step-0.5-coordinate.md`](../05-stages/step-0.5-coordinate.md).
