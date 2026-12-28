---
id: 00-core/rules/enforcement
title: "Rules: what the hook holds and what only you hold"
read-when: "A hook refused or remarked, an exception is needed, or a mandatory step changes."
part-of: {{command}}
---

# What holds each mandatory step

> **Read when:** as above. This table is the one home. A step file says in half a line "held by the hook"
> or "nobody holds this but you". The hook holds a run only in a session bound to it (`orch bind`).

## Refused (eight kinds, no more)

| Kind | Refused | Until |
|---|---|---|
| `release` | a push to a release branch, a deployment, a migration of a deployed database, by anyone | the user's word is recorded |
| `wave` | a pull request opened or merged without a green review wave | the wave is recorded green |
| `unread` | after a compaction: sending an agent, committing or writing outside the run files (`{{folder}}/work/`, `private/`). At any time: sending an agent, a pull request or closing a milestone before the file on the `NOW:` line was read | the named files are read |
| `close` | ticking a batch check, QA walk, scale pass or review gate without its record; closing a milestone while a page it touched has no look | the record is written |
| `helper-git` | an agent changing this repository (commit, stash, switch, reset, push and the like) | never; you do it |
| `script-edit` | an inline script, `sed -i` or a redirect that rewrites fewer than ten existing files of the repository, by you or an agent | never; read, then edit or write |
| `agents` | an agent above the number, or the writers, the project facts allow | one hands in or is stopped |
| `brief` | a builder that carries no brief, names no decision and mends nothing; a brief without example or `BECAUSE` | the prompt says which |

## Said once, never refused

| Remark | When |
|---|---|
| a report is not in the plan | a builder or reader handed in and nothing was written to the run files before the next dispatch |
| the brief lacks a block | `MODE`, the tree or the return format is missing |
| a reader is not fresh | a reader that handed in is asked to read again |
| the step's file | a commit or a tick before the file on the `NOW:` line was read |
| files piling up | uncommitted files above the project facts' number |
| heavy beside heavy | a command of the project facts' heavy list starts while one runs in the background |
| no page ledger | a milestone closes and its feature has no `pages.md` |
| the folder was not cleaned | at a commit: `work/` and `private/` above 20 MB, Board above its words, closed milestones left |
| declared by another session | a write to a file a live session declared |

## Recorded without a word

Decision cards are shown to the user from the brief itself; refusals, remarks and exceptions go to
`gates.log`; the coordination folder drops read messages and landed sessions once a day.

## Nobody holds this but you

A hook sees acts and files, not judgement: judging the user's message, business use case first, reading a
report against its diff, what a look or a review found, whether a test is the right one, asking instead of
guessing, telling the user what was decided, what a brief's text asks an agent to run, documents kept
current, cleanup of dead code, the order of merges.

## How it works

- Proof is what happened: files read in this context (a read, `cat`, or a file the tool puts back after a
  compaction), the ledger, the run files, running processes. A sentence claiming it counts for nothing.
- An exception is the user's word or an emergency: `orch allow <kind> "<why>"` lets one call of that kind
  through and stands in `gates.log`.
- `orch state` shows the run in ten lines. `gates.log` in the coordination folder keeps refusals, remarks
  and exceptions; after a week, a rule that fires for nothing is removed.
- A paused, parked or queued feature (its row on the Board says so) and a run whose `NOW:` begins with
  `HOLD` or `PAUSED` are not unfinished work.
- Any error lets the call through and leaves a line in `gates.log`.

## Where the tool cannot refuse

A tool may enforce only part of this, and with no hooks nothing is refused. Every rule still binds: the step
is done and recorded, you say that nothing but yourself holds it there, and you check `orch rounds show` and
`orch state` by hand.

## → NEXT

Back to your step.

**Back to:** [`process-and-phases.md`](process-and-phases.md).
