---
id: 05-stages/step-0.5-coordinate
title: "§0.5 Coordinate with other sessions"
read-when: "After §0, before any branch is cut. Once per session, never skipped."
part-of: orchestrate
---

# `§0.5` Coordinate

> **Read when:** right after `§0`. Run it also when you believe you are alone.

**Need:** `§0` done.

## Do

With [`../02-coordination/orch-cli.md`](../02-coordination/orch-cli.md).

**A new repository** takes these paths here and in every later step:

- **No repository:** ask the user, then `git init`.
- **No commit yet:** first exclude secrets, installed packages and build output in `.gitignore`, then commit
  what is there as the base. In an empty folder that commit holds only that file.
- **No remote:** skip every fetch and push; `origin/<base>` reads as the local `<base>`. There is no pull
  request (`PR: N/A`). Never add a remote or publish the repository without the user's word.

1. `orch init <slug>`, `orch heartbeat start` (beside another live session: `ORCH_ID=<the id init printed>
   orch heartbeat start`). Writing your Board binds this session to the run, and the hook holds its steps from
   then on ([`../00-core/rules/enforcement.md`](../00-core/rules/enforcement.md)).
2. List the live peers ([`../02-coordination/channel.md`](../02-coordination/channel.md)).
3. `git fetch origin`; note the base tip as an observation that goes stale.
4. `orch status`, `orch drain`; answer what is owed a reply before you plan.
5. `orch decisions`: they bind you.
6. Compare with reality: `git worktree list`, recent remote branches, recent base commits. Unregistered work
   belongs to a live session whose intent you read from its diff; say hello.
7. `orch reap` and act on it ([`../02-coordination/cleanup-and-reaping.md`](../02-coordination/cleanup-and-reaping.md));
   put every `ORPHANED` to the user.
8. Write the other sessions, their branches, files, claims, the base tip and the `MIGLOCK` holder on the
   Board.

A surface a peer declared is one you plan around or queue behind. Fetch and drain again at every later
integration decision.

## Done when

The Board shows that picture and no message is owed.

## → NEXT

[`step-1-explore.md`](step-1-explore.md).
