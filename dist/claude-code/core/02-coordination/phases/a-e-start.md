---
id: 02-coordination/phases/a-e-start
title: "Integration A to E: discover, register, cut, build"
read-when: "At §0.5, before a feature's first dispatch, when cutting its branch, while agents run, and at its gate."
part-of: orchestrate
---

# A to E

> **Read when:** at §0.5, §4, §5, during the build and at §12.

**A. Discover.** Fetch; `orch init`, heartbeat, `status`, `drain`, `reap`; then look at reality: `git
worktree list` and the recent remote branches. A tree or branch without a session file is still somebody's.

**B. Register before dispatching.** `orch register` branch, tree, task and files; `orch claim` every shared
surface; `orch overlap`. A hit is a gate: message the peer and get an answer, or queue behind: plan meanwhile, and run `orch overlap` again at
every message from the peer and before each dispatch.

**C. Cut from the fetched base:** `git fetch origin <base>` and
`git worktree add <path> -b <branch> origin/<base>`. Building on another branch is written on the Board with
its reason.

**D. Build and leave busy trees alone.** No background sync. A base that moves is dealt with at integration.
Rebase other trees of yours only when no agent is in them; otherwise mark `SYNC-PENDING`. An agent whose
slice touches a shared surface is told what others declared there.

**E. Green is `PR_READY`, not merged.** The branch is provisional until F to H.

## → NEXT

Before the pull request: [`f-h-sync.md`](f-h-sync.md). Otherwise back to your step.
