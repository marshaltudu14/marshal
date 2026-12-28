---
id: 02-coordination/non-negotiables
title: "What is never done to shared work"
read-when: "Before forcing, rebasing over, discarding, reaping or overwriting anything, and before any decision about the base branch."
part-of: orchestrate
---

# Never

> **Read when:** you are about to change something another session could be standing on.

1. Treat anything but the freshly fetched `origin/<base>` as integrated code.
2. `git pull` blindly, or sync a tree in the background.
3. Move a tree (rebase, reset, merge) while an agent works in it.
4. Open or update a pull request without syncing first, or merge without a last freshness check.
5. Resolve with a blind "ours" or "theirs", leave a marker, or drop valid work because someone else touched
   the file.
6. `--force` (only `--force-with-lease`), or push to the base branch.
7. Modify, reset, enter or delete another session's tree, branch, agents, session file, locks or mail.
8. Dispatch against a surface before its claim and `orch overlap` are clear.
9. Reap on a missing or old heartbeat alone: only git evidence that the work landed or vanished justifies it,
   and unmerged work goes to the user.
10. Take silence for consent.
11. Ignore a recorded ruling because you did not see it made.
12. Use a pipeline to coordinate sessions, or add, weaken or bypass one. Required checks of an existing
    pipeline pass before a merge; without one your local checks are the only gate.

## → NEXT

Where a rule says no, ask the peer ([`channel.md`](channel.md)) or the user. Then back to your step.
