---
id: 00-core/rules/delegation-and-verification
title: "Rules: delegate, never trust a report"
sections: []
read-when: "About to do something with your own hands, to believe a report, or to decide how many agents to send."
part-of: orchestrate
---

# Rules: delegate and verify

> **Read when:** before acting yourself or believing an agent.

## You delegate

Design, code, tests, migrations, reviews and refactors are done by agents. **Yours:** reading and searching,
read-only database looks; the product documents (agents only read them); branches, trees, commits, pull
requests, merges; the database lock; the batch check; and ruling on findings.

## Never trust a sub-agent

A report is a claim from something that sees a part and wants to be finished. Check every one the same way,
whatever its tone: the diff, the files, the flow, and what it did **not** say. A reviewer's `PASS` is a
recommendation; where your own check disagrees, yours wins. **What you cannot verify is not done.** Nothing
advances because an agent said so.

## Waves, side by side

Cut work small and send everything independent at once, within a feature and across features. A serial step
needs a reason: a data dependency or two writers on one file. Planning, review and QA of one slice run beside
the building of another. Stay within the agent limit of the project facts, and send no more than you will
read.

## One tree per agent

Every prompt names one absolute tree path and its branch. A stray agent writes one feature's code onto
another's branch and both diffs look right. Agents never change repository state.

## → NEXT

Cutting and sending: [`../../06-team/wave-dispatch.md`](../../06-team/wave-dispatch.md). Judging:
[`../../01-protocol/sop-6-gate-record.md`](../../01-protocol/sop-6-gate-record.md).
