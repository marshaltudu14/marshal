---
id: 05-stages/step-10-cleanup
title: "§10 Cleanup"
read-when: "The fix loop is closed, before the targeted test pass. Every feature."
part-of: orchestrate
---

# `§10` Cleanup

> **Read when:** findings are mended and `§11` has not run. Every feature. Never `N/A`.

**Need:** the fix loop closed.

## Do

1. `dead-code-cleaner` removes what the feature superseded or left unreachable, and what that search uncovers;
   `refactor-optimizer` on its trigger, beside it on other paths, else after it. Quick mode narrows the radius,
   never the evidence. What nobody needs on a real day goes too, with its texts and tests. Rules:
   [`../00-core/rules/craft-and-code.md`](../00-core/rules/craft-and-code.md).
2. **Gate it harder:** every deletion carries proof that nothing reaches it (dynamic imports, string keys,
   convention-loaded entry points, type-only imports, outside consumers). One you cannot verify is put back.
   `DELETED: NONE` counts only with what was searched. What it reports without deleting (migrations, database
   objects, generated output) becomes a task or a recorded reason.
3. **Documents:** for every document of the project facts' "Documents to keep current", the milestone file records
   the update or `not affected, because …`. One with neither blocks the exit.

## Done when

Every deletion is proven and every document has its line. Nobody holds this but you.

## → NEXT

[`step-11-targeted-tests.md`](step-11-targeted-tests.md).
