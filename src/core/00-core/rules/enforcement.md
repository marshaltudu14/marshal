---
id: 00-core/rules/enforcement
title: "Rules: what the hook holds and what only you hold"
read-when: "A hook refused or remarked, an exception is needed, or a mandatory step changes."
part-of: {{command}}
---

# What holds each mandatory step

> **Read when:** as above. This table is the one home. A step file says in half a line "held by the hook"
> or "nobody holds this but you".

**Only inside a run.** The hook holds a session bound to an open run: one that wrote the run's Board, or
`orch bind`. Outside a run nothing is refused or said. It ends when the run is closed, or when the user asks to
leave it: record their words with `orch allow leave "<what the user said>"`. To take it up again:
`orch init <run-id>`, then write the Board.

**What it is for.** It catches the obvious slips of the lead and its agents, in the ordinary ways a command is
typed. It is **not tamper-proof**.

## Refused

| Kind | Refused | Until |
|---|---|---|
| `release` | a push to `main`, `master` or a release branch, of a tag or of every branch; publishing or deploying by the usual commands and the project's; a migration of a deployed database; a merge of a pull request no person approved | the user's word is recorded |
| `own-files` | a change of the run's pinned copy or of a session's binding | never |
| renewing | an agent of a run renewing a run's copy | never; the user types `git {{package}}-renew` |
| `wave` | `gh pr create` or `gh pr merge` without a green review wave; a green record of a feature that names no security or too few business readers ([`review-rounds.md`](../../05-stages/review-rounds.md)) | the wave is recorded green, or the user's word |
| `unread` | after a compaction: sending an agent, committing or writing outside the run files (`{{folder}}/work/`, `private/`). At any time: sending an agent, a pull request or closing a milestone before the file on the `NOW:` line was read | the named files are read |
| `close` | ticking a batch check, QA walk, scale pass or review gate without its record; closing a milestone while a page it touched has no look; closing a finding with no `lesson:` line | the record is written |
| `lesson` | a command or a write that a project's hook lesson names | the user's word |
| `study` | a second scoring of a study's sealed set, a run past its budget, naming the sealed path, `met` before the judge reported, closing or a pull request without a result that counts ([`study.md`](../../05-stages/study.md)) | the study is settled, or the user's word |
| `helper-git` | an agent changing this repository (commit, stash, switch, reset, push and the like) | never; you do it |
| `script-edit` | an inline script, `sed -i` or a redirect that rewrites fewer than ten existing files of the repository, by you or an agent | never; read, then edit or write |
| `brief` | a builder that carries no brief, names no decision and mends nothing; a brief without example or `BECAUSE` | the prompt says which |

## What the review gate reads

**The rule: nothing reaches the base or a release branch unreviewed.** The hook reads only `gh pr create` and
`gh pr merge` (name the branch: a number or address is refused), typed plainly, in a run only. **The review gate
does not check git merges or pushes:** there the rule is yours to hold (a push to a release branch still waits
for the user's word, as above). Nor does it see `gh pr merge` when the remote head is ahead of the local
branch, a command inside a script or another shell, or a merge on the website.

## After a refusal

A refusal names what was refused and the file that covers it; what to do stands there, not in the hook.

- `release`, `wave`, `lesson`, or a `close` you hold is wrong: ask the user, record their words with
  `orch allow <kind> "<what they said>"`, repeat the call.
- `close`: write the owed record first (milestone file, Board, `pages.md`), then tick. A feature the user
  drops gets `dropped: <their words, date>` in the head of `feature.md`, in the edit that closes it. A
  record of a feature that owes work is changed with Edit or Write, never a shell command.
- `script-edit`: read, then edit or write. A script is for one same change across ten files or more.
- `helper-git`: the agent leaves the files as they are and reports what is to be committed or undone.
- `own-files`: leave the file as it is. The checks end when the user asks to leave the run or it is closed.
- A call that could not be checked: run it again. Refused again, ask the user to run it in their own
  terminal. A check that did not finish: look at what the step did, and run `orch state`.

## Said once, never refused

| Remark | When |
|---|---|
| a report is not in the plan | a builder or reader handed in and nothing was written to the run files before the next dispatch |
| the brief lacks a block | `MODE`, the tree or the return format is missing; for a reader, `MODE`, the tree or `AREA` |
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
- An exception is the user's word: `orch allow <kind> "<what the user said>"` lets one call of that kind
  through and stands in `gates.log`. It counts only when those are their own words in this session, typed or
  answered; in an emergency too, ask. It stays open 10 minutes, a new one of the same kind replaces it, after a
  refused release or merge it frees only that step's repository and branch, and it is dropped when that step is
  refused for another reason or a step passes unchecked. A step refused as unchecked keeps it.
- `orch state` shows the run in ten lines, and any open exception. `gates.log` in the coordination folder keeps refusals, remarks
  and exceptions; after a week, a rule that fires for nothing is removed.
- A paused, parked or queued feature (its row on the Board says so) and a run whose `NOW:` begins with
  `HOLD` or `PAUSED` are not unfinished work.
- A call that could not be checked, the check being too slow or broken, goes through and says so; one that would
  publish, deploy, release, push to a release branch, merge a pull request or renew a run's copy is refused
  instead: run it again.
- A release refused while a review is not finished names the feature: say it when you ask for the word.

## Where the tool cannot refuse

A tool may enforce only part of this, and with no hooks nothing is refused. Every rule still binds: the step
is done and recorded, you say that nothing but yourself holds it there, and you check `orch rounds show` and
`orch state` by hand.

## → NEXT

Back to your step.

**Back to:** [`process-and-phases.md`](process-and-phases.md).
