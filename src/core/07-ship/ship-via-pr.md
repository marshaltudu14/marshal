---
id: 07-ship/ship-via-pr
title: "§12.5 to §14: sync, push, pull request, review, merge"
read-when: "The feature's preconditions in step 14.7 are met. One pull request per requirements document."
part-of: orchestrate
---

# `§12.5` to `§14` Ship via pull request

> **Read when:** `§14.7` is satisfied. One pull request per requirements document.

**Need:** a green wave. You do the git work; reviewing is delegated. **Stop:** a repository without a
pull-request host writes `PR: N/A` and merges only with the wave green and the user's word. **No remote:** skip
the fetch and push; the pull request reader reads the branch against the local base, and you merge there on that word.

## Do

1. **Commit** only this feature, in its tree (`git -C <tree> …`, branch checked).
2. **`§12.5` sync and check again:** [`../02-coordination/phases/f-h-sync.md`](../02-coordination/phases/f-h-sync.md),
   now and before every later update. Board: `SYNCED@<sha>`.
3. `orch register --status PR_READY`; where another session touches the same surface, `orch mergeq add <surface>`
   and merge in queue order.
4. **`§13` Push** (`--force-with-lease` after a rebase; never to the base branch) and open the request, titled for
   the feature: what changed, why, risk, migrations, seed, every `PRD-<n>`, the `QA` and scale records, the review
   wave, tests run, the milestone commit ranges, what came in from the base and how it was resolved. The product
   document is already on the branch. A rebase that brought schema or data access changes re-earns the walk and
   scale records.
5. Required pipeline checks must pass on the current head; red is blocking; never merge to make one run.
6. **The pull request reader**, with [the reviewer's brief](../05-stages/review/brief.md): its `AREA: <feature>` line and the mode, the pull request's
   number, branches, repository path, where to write; it gets the milestone ranges and returns a verdict per milestone. It
   reads what no unit reader could: seams between units, order of migrations, checks, description. It never
   merges.
7. **`§14` You decide.** Spot-check its findings. `RED` or your own doubt: mend in small slices, push, review
   again; a repair reopens the units it touched ([`../05-stages/review-rounds.md`](../05-stages/review-rounds.md)).
8. **Freshness at the moment of merging** and merge order:
   [`../02-coordination/phases/i-l-merge.md`](../02-coordination/phases/i-l-merge.md).
9. **Merge and release** as the repository's convention says. A merge needs a person's approval on the pull
   request or the user's word: wait for the approval where people review, answer their comments, else ask.
   Migrations reach deployed databases only through the pipeline or with the user's word
   ([`../00-core/rules/git-and-release.md`](../00-core/rules/git-and-release.md)); check beforehand that yours
   sort above the base's newest and that none redefines what a landed one changed.

Held by the hook: the green wave, on `gh pr create` and `gh pr merge` only; a merge of a pull request without a
person's approval or the user's word; a release or deployment without that word. The rest, a `git merge` of a
feature too: nobody but you.

## Done when

The base holds the merge and the migration step succeeded: look.

## → NEXT

[`closeout.md`](closeout.md), at once.
