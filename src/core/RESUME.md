---
id: RESUME
title: "RESUME: the one way back after a context reset"
sections: []
read-when: "First after any reset, restart or handoff, or when unsure you still follow the procedure."
next: "router.md"
part-of: orchestrate
---

# RESUME

> **Read when:** you have just resumed, or are not sure you still follow the procedure. With no run of yours
> under `{{folder}}/private/runs/`, carry on normally.

Your memory of the procedure is unreliable; what is on disk is the plan. Do these in order before you
dispatch, answer or edit.

**1. Take the role again.** Read [the router](router.md). In a new session no check holds until you write the
Board of your run, which binds it.

**2. Recover the state** from `{{folder}}/` in the home checkout. The engine's `context <run-id>` lists what
to read: the board (`NOW:` names the step and file), briefs index, the current feature's `feature.md`,
`plan.md` and reviews index, the names of every feature's open milestones, the newest of them. This file, the board
and an open milestone are held by the hook. Tasks say what you were doing; only the requirements say what for: before you plan, brief, check
or judge one, read it in `business.md` or `requirements.md`, not only its line.
Clean up as [`board.md`](05-stages/board/board.md) says (one minute): history, repeated rules, finished agent
briefs and reports go.

**Reconcile what a dead context left:**

- An open milestone whose plan row says committed: [reground](05-stages/step-14.5-reground.md).
- A milestone marked open without a file: open it from the plan, do not guess its scope.
- Open milestones not in the open set, sharing files or lacking what they need:
  [pause one](05-stages/artifacts/concurrent-milestones.md).
- A half-staged commit: staged paths belong to one milestone only.
- Re-run the [coverage check](05-stages/artifacts/prd.md); anything `UNOWNED` stops you.

**3. Rebuild the visible task list** from the open milestone files: every unticked box, with feature,
milestone, tree and requirement ids.

**4. Re-attach to other sessions:** `orch status`, `drain`, `reap`; your heartbeat; any
[mail watcher](02-coordination/channel.md) you relied on.

**5. Fetch.** The base has probably moved. `git worktree list`, and `git -C <tree> status` in each tree,
against the board.

**6. Look for what was left behind:** a held database lock, servers or test runners (stop only your own, by
id), a [batch written but not checked](05-stages/batch-build-and-check.md) (no new builder before it), agents
still out, a review wave half recorded (`orch rounds show`), [merged branches and empty
trees](07-ship/closeout.md).

**7. Say where you are** in the [progress block](01-protocol/sop-3-status-block.md).

## → NEXT

The step on the `NOW:` line, else the first unticked item, by the router's table. Mid review wave:
[`review-rounds.md`](05-stages/review-rounds.md); read a report that arrived before the reset again from the
diff, never from the summary. Nothing left: [`closeout.md`](07-ship/closeout.md).
