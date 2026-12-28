---
id: 02-coordination/phases/f-h-sync
title: "Integration F to H: sync, resolve, check again"
read-when: "At §12.5, before a pull request is opened or updated, every time."
part-of: orchestrate
---

# F to H

> **Read when:** at §12.5. Before it: the feature's gate is green.

**F. Sync.** `git fetch origin <base>`; `git -C <tree> log --oneline HEAD..origin/<base>`; if it moved,
`git -C <tree> rebase origin/<base>`.

**G. Resolve as one product.** Read both changes and why each exists, then keep both intents. Where the other
side is unfinished and unmerged, message its owner and design to disturb least. **A change of agreed
behaviour is a business question**, not a hand edit.

**H. Check again.** The rebased branch is new code: types, lint, tests, build, and database tests where the
merge met your schema or data access. Migrations of yours must sort above the base's newest, measured now.
If it fails because of what came in, mend the combination; never revert the other work. A conflict or repair
that touched reviewed code reopens its units (`orch rounds show`).

## → NEXT

Clean and checked: [`i-l-merge.md`](i-l-merge.md). Behaviour changed:
[`../../00-core/rules/business-authority.md`](../../00-core/rules/business-authority.md). Review reopened:
[`../../05-stages/review-rounds.md`](../../05-stages/review-rounds.md). A failure: task it, then F again.
