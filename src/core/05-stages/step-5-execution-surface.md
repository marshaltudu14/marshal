---
id: 05-stages/step-5-execution-surface
title: "§5 Where the feature runs, and its branch"
read-when: "Before the first implementation agent of a feature."
part-of: orchestrate
---

# `§5` Tree and branch

> **Read when:** the run files exist.

## Choose the tree

**The home checkout by default**, unless a live session works in it (`orch who`, `git status`, ask by message). A worktree costs a second install and build; open one only when the user
wants a feature beside one in flight, you can name why their code and tables do not overlap, this one is big enough to repay
the setup, their database needs do not collide, and you can still read every returned diff. Overlapping features are done one after the other. Note `SURFACE: home | wt:<slug>, reason` on
the Board. Shared by all trees and so always one at a time: the local database and migrations, the merge into
the base, shared contracts and generated code.

## Cut the branch

1. Detect the base branch once; after that "base" means `origin/<base>` after a fetch just run. With no remote
   it is the local `<base>`, in every command below, and nothing is fetched.
2. **Register first**: `orch register`, `orch claim`, `orch overlap`
   ([`../02-coordination/phases/a-e-start.md`](../02-coordination/phases/a-e-start.md)). A hit is settled with
   the peer before any dispatch.
3. Home: clean tree, no agent in it, `git fetch`, `git switch -c <branch> origin/<base>`.
4. Worktree: `git worktree add <short path beside the repository> -b <branch> origin/<base>`, never inside it.
   Install, build shared packages, copy untracked local files, and prove it with one narrow check before an
   agent enters.

## Then

Every commit of the feature goes on that branch in that tree (check the branch before staging); no push yet.
A parked feature keeps its tree. Every tree you open is removed when its branch merges or is dropped
([`../07-ship/closeout.md`](../07-ship/closeout.md)).

**Done when** the branch exists from the fetched base and the tree builds.

## → NEXT

[`batch-build-and-check.md`](batch-build-and-check.md), then [`step-6-8-build.md`](step-6-8-build.md).
