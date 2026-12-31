---
id: 05-stages/board/board
title: "The board and the run's files: what they hold and how they are written"
sections: ["4"]
read-when: "Before every write to the board or any plan, milestone, brief, decision or review file."
part-of: orchestrate
---

# The board and the run's files

> **Read when:** before every write to a file under `{{folder}}/work/` or `{{folder}}/private/`.

## A run's files hold only what is particular to the run

What is built, in which order, whose it is, how far it is, what is owed, and the user's decisions. **They
never repeat a rule of the workflow, not even in short form:** the workflow file is read at that step, and a
copy grows old. At most a link.

## How they are written

- **State, never a journal.** A write updates a cell or a line, adds one row to an existing table or one file
  for a new thing, or deletes what no longer describes the present. No dated entries, no reports, no proofs,
  no rejected options, no struck-through history. What happened stays in the transcript and the pull request.
- **With the file tools**, to create and to change, never a shell command or a script: an edit fails when the
  file moved under you, and a shell rewrite destroys a plan on one quoting mistake.
- Test before writing a line: if it were deleted tomorrow, would a resumed session get the plan wrong? If
  not, it does not belong.
- **Ceilings:** board about 1,500 words (its first lines say so) and 8 KB, `feature.md` 10 KB,
  `requirements.md` about 120 lines and `business.md` none (both kept in full; a length that troubles you
  says the feature was cut too large), plan 60 lines and 6 KB, a milestone file 120 lines and 7 KB, a brief 4 KB, a
  finding 3 KB. Over a ceiling, delete what is stale; if nothing is stale, the feature or milestone was cut
  too large. Never add a summary or a second file; `feature.md` is the one entrance.
- All of them live in the home checkout, never in a worktree.

## Clean as work goes on

At every milestone's end and after every context reset, one minute, not a project of its own. A thing with a
file of its own in `work/` is **closed** (`state: done`), which takes it out of every list and reading;
everything in the run folder is **deleted**.

| What | Kept until | Then, at |
|---|---|---|
| Agent briefs and reports | the work they led to is read, checked and committed; what is owed moves to the milestone, plan or board first | deleted at the commit |
| Pictures, logs, test output | they live in the session's scratch folder; in the run folder only while a finding needs them | deleted: unit reviewed green; outside a review, fault mended |
| A committed milestone file | its range is committed and the rest of the plan is cut anew; one plan row keeps the range | closed at reground |
| Business briefs | one file per decision, replaced in place; what holds for good moves to the product document or a ruling | closed at the feature's merge |
| Notes for the user | what is still to be told or still valid | deleted when told and built |
| Board, plan, open work, ledger | replaced in place, never appended to | |
| A feature | open work handed on | closed at the feature's merge |
| The whole run folder | open work handed to its next owner | deleted at session close |

A run folder of a session that is no longer alive is looked at by the next one: what is open is taken over or
put to the user, the rest goes. **Before deleting, search for what points to it, and read anything you did not
make.**

## `pages.md`

One per feature, one row per page: [`../batch-build-and-check.md`](../batch-build-and-check.md), "One look per page".

## `board.md`: seven parts, no others

`{{folder}}/private/runs/<run-id>/board.md`. Phases, milestones and tasks are not on it; they are in the plan
and milestone files. Only this run reads it.

**1. Header**, rewritten in place:

```
LIMIT:     about 1,500 words; replace, never append
ORCH:      <run-id>    HEARTBEAT: <live|stopped>
MODE:      <DETAILED|QUICK> · RUN: <Autonomous | Checkpoint, asked for by the user>
NOW:       §<n> <step> → <path of that step's file>
FEATURE:   <folder of the feature being worked on>
MAIL:      <unread, awaiting an answer, or nothing>
BASE:      origin/<base>@<sha7>
OTHERS:    <other sessions, branch, tree, declared files, or none observed>
MIGLOCK:   <holder and window, queue, or free>
TREES:     <path (slug), …>
PROGRESS:  milestones <committed>/<total> · features <merged>/<total> · PRs open <n>
COVERAGE:  <slug> <owned>/<total> · UNOWNED: <ids or none>
```

`NOW` names the step you are in and the one file that owns it. Change it when the step changes, and read
that file again when you begin the step, also after reading it earlier (held by the hook). `NOW: HOLD, …`
or `NOW: PAUSED, …` says the user holds the run; a portfolio status that begins with `paused`, `parked` or
`queued` says it of one feature.

**2. Portfolio**, one row per feature, the first cell its folder name; the gates hold the run to these:

| Feature | Branch | Surface (home or tree path) | Tree ready | Registered | Base sync | Status | Milestones | Overlaps or blocked by | Next action | PR |
|---|---|---|---|---|---|---|---|---|---|---|

An empty overlap cell is a claim, not a default: other sessions' files count.

**3. BRD pointers:** `<slug>-F<NN>/feature.md`, its requirement count. **4. Decisions in force:** one
present-tense line each, deleted once the plan, code or product document carries it. **5. Proposals:** one row
each (what, domain, effort, accepted / deferred / rejected, the user's reason). **6. Overrides:** one row each
when the user repeats a wish a specialist objected to (directive, who objected, what, the decision, the
consequence). A line of 4 to 6 that outlasts the run is also a file in `work/decisions/`
([`../artifacts/standing-rulings.md`](../artifacts/standing-rulings.md)). **7. Blocked or awaiting the user.**

## → NEXT

Back to the step that made you write.

**Back to:** [`../step-4-board-and-tasks.md`](../step-4-board-and-tasks.md).
