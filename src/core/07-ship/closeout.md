---
id: 07-ship/closeout
title: "§14 and §15 Closeout: tear down and verify by looking"
read-when: "Right after a feature merges or is abandoned, and once at the end of the session before the final report."
part-of: orchestrate
---

# Closeout

> **Read when:** right after a feature merges or is abandoned, and once at the end of the session before the final
> report. Skipped most often, since nothing later fails when it is.

**Need:** a feature merged or abandoned. Verify by looking, not by having run the command.

## Do: a feature merged or abandoned

1. The tree: nothing uncommitted you want; `git worktree remove <path>` (never delete the folder by hand),
   `git worktree prune`, confirm with `git worktree list`.
2. Its test databases dropped, with the project's prune for that checkout.
3. Local and remote branch deleted, confirmed after a fetch. An abandoned pull request is closed with the reason.
4. `MIGLOCK` released, its servers stopped and ports free.
5. `orch mergeq done`, `orch reap --apply`, `orch send ALL FYI "merged <branch>"`.
6. Quiet trees rebased and checked; a tree with a live agent is marked `SYNC-PENDING`. A home checkout on the
   merged branch moves to the next feature's branch, or a detached `origin/<base>`.
7. Its folder: open work handed to the Board, lasting content to the product document or rulings, the feature and
   its milestones closed with `state: done`, run leftovers deleted. The Board row says `merged` and its blockers
   go.
8. What it taught: skills written or deleted ([`../01-protocol/sop-12-skills.md`](../01-protocol/sop-12-skills.md)),
   and `orch lesson check` clean ([`../01-protocol/sop-11-lessons.md`](../01-protocol/sop-11-lessons.md)).

## Do: end of session

1. `git worktree list`, `git branch`, `git branch -r`, `gh pr list`: nothing of yours left without a named reason.
2. Test-database prune as a dry run, then apply for what belongs to no live checkout; development and QA databases
   are dropped only with the user's word. Report counts and free disk.
3. Your run folder `{{folder}}/private/runs/<run-id>/` deleted after open work has a new owner; look that it is
   gone. Folders of dead sessions as [`../05-stages/board/board.md`](../05-stages/board/board.md) says, only with
   `orch reap` proof and git showing the work landed; an `ORPHANED` one goes to the user.
4. `orch sweep`. It refuses with unmerged commits: report the branch, do not force it.

**Stop:** more milestones: go to [`../05-stages/step-14.5-reground.md`](../05-stages/step-14.5-reground.md). More
features: go to [`../05-stages/step-5-execution-surface.md`](../05-stages/step-5-execution-surface.md).

## Done when

Nothing of the feature, or of the session, is left without a named reason.

## → NEXT

[`final-report.md`](final-report.md), with the Board clear.
