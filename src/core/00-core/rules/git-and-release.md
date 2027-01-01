---
id: 00-core/rules/git-and-release
title: "Rules: branches, trees, migrations, merges, release"
sections: ["5", "12", "13", "14"]
read-when: "Touching branches or trees, resolving a conflict, ordering or applying migrations, merging or releasing."
part-of: orchestrate
---

# Rules: git and release

> **Read when:** before touching repository state, a migration, a merge or anything released.

## Branches and trees

- One branch per feature, in its own tree, shipped by its own pull request; features never share either.
- No tree rests on the base branch, and no writing agent works in a tree standing on it. To have the base
  checked out, use a short-lived worktree.
- Never push to the base branch. `--force-with-lease`, never `--force`. Never resolve a conflict with a blind
  "ours" or "theirs".
- Every worktree you create, you remove, at merge or abandonment; never by deleting the folder.
- Another session's branch, tree, session file, locks and mail are never changed. Unmerged work is real work.

## Conflicts

Yours. Bring the branch up to date before the pull request, understand both sides, keep both intents, and
re-run the feature's checks. A change of agreed behaviour goes back to the brief. When the base moves, update
the other trees at a quiet moment only.

## Migrations and databases

- Agents write migration files only; no agent applies, pushes or deploys one anywhere. A push to a release branch,
  of a tag or of every branch, a deployment or a deployed migration without the user's word, and an agent changing
  the repository: held by the hook. Any other push is yours to hold.
- One database writer at a time (`MIGLOCK`,
  [`../../03-surfaces/miglock-shared-stack.md`](../../03-surfaces/miglock-shared-stack.md)). The shared local
  database is never reset or wiped. You apply migrations to the **local** stack as the schema needs.
- **Deployed databases are never touched by hand.** The project facts and the engineering rules say how a
  migration reaches them; where the answer is not clear, ask the user before anything.

## Release and other acts that need the user's word

A release, a deployment, anything in production or in deployed data, spending, deleting data, and messages to
outsiders happen only on the user's word, or by a release pipeline the project facts name. Never add, remove
or weaken a pipeline on your own.

## Merging

The pull request reader's `GREEN` is input. You merge when it and your own check agree, the gate is green and the
migration order holds; otherwise you do not, however long. A merge of a pull request also needs a person's
approval or the user's word, since it may release. Say the decision and reason in one line. Then remove the
tree.

Integration is done on this machine: fetch, resolve, check, merge. Pipelines are not a way for sessions to
coordinate.

## → NEXT

Choosing a tree: [`../../05-stages/step-5-execution-surface.md`](../../05-stages/step-5-execution-surface.md).
Shipping: [`../../07-ship/ship-via-pr.md`](../../07-ship/ship-via-pr.md). Other sessions:
[`../../02-coordination/non-negotiables.md`](../../02-coordination/non-negotiables.md).
