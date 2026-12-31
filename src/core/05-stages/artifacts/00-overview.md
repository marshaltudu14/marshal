---
id: 05-stages/artifacts/00-overview
title: "The planning files: requirement to tasks"
read-when: "Before writing a planning file for the first time, and on any doubt where a fact belongs."
part-of: orchestrate
---

# The planning files

> **Read when:** before writing one, or when unsure where a fact belongs.

```
BRD (what the business needs, BRD-<n>)          §1.5, §2, §2.5
PRD (what the product does, PRD-<brd>.<n>)      §2.7
PHASE (grouping only) → MILESTONE (M<NN>, a commit range, with its tasks M<NN>-T<nn>)
```

```
{{folder}}/                       in the home checkout, never in a worktree
  project.md                      the project facts
  work/                           the plan: committed when shared, ignored when private
    <slug>-F<NN>/                 one folder per feature (and per single repair)
      feature.md                  the entrance: whom and why, every requirement id, links
      business.md                 BRD, in full
      requirements.md             PRD, in full
      role-flow.md  plan.md  pages.md
      milestones/<slug>-M<NN>.md  one per active milestone, none for a queued one
      reviews/                    ledger.md, then one file per wave, finding or not-a-fault
    briefs/<date>-<name>.md       one business decision each
    decisions/<date>-<name>.md    one ruling or decision each
  private/                        never committed
    runs/<run-id>/                board.md, agent briefs and reports
    index/                        lists of what is open, made by the engine
    findings/<feature>/           security findings until mended
    scratch/
```

| File | Written at | Rewritten |
|---|---|---|
| `board.md` | `§0.5` | on any state change |
| `business.md` | `§1.5`, `§2`, `§2.5` | when the business requirement changes ([`brd.md`](brd.md)) |
| `requirements.md`, `role-flow.md` | `§2.7` | when a requirement, role or journey changes ([`prd.md`](prd.md), [`role-flow-matrix.md`](role-flow-matrix.md)) |
| `feature.md` | `§1.5` | in the same action as any change of the two above, of a milestone's ownership or of a decision in force |
| `plan.md` | `§3` | whole, at each reground ([`plan-file.md`](plan-file.md)) |
| milestone file | when it opens | in place ([`milestone-file.md`](milestone-file.md)) |
| a brief | with the decision | in place |
| a ruling | when it is made | in place ([`standing-rulings.md`](standing-rulings.md)) |

## The entrance and the full documents

`business.md` and `requirements.md` hold the requirements in full. `feature.md`, at most 10 KB
([template](templates/FEATURE.template.md)), is what is read after a reset: whom it is for and why, every
requirement id with one line and its milestone, decisions in force, links.

- **Before you plan, brief, check or judge a requirement, read it in the full file.** The line in
  `feature.md` only finds it; a brief or a reader is given the full text.
- Where the two differ, the full file holds: mend `feature.md`. The coverage check compares their ids.

## The page list, `pages.md`

One row per page or screen a milestone touches: `| page |`, then one column for each surface `id` of the
project's kinds (`surfaces` in each `kind.json`; with no kind named: `web` and `phone`), then `touched by |
waits for |`. An empty cell of any surface is a look owed; `n/a` says the page has no such surface. A project
without a screen has the one column `use`, and a row is each thing its user does. When and how the cells are
filled: [`../batch-build-and-check.md`](../batch-build-and-check.md).

## One file per thing

- **Open until closed.** A brief, ruling, milestone, finding or feature is closed by the line `state: done`
  in its head, never earlier than the rules of that file allow. Closed ones are not listed and not read.
- **A new file** is named `<YYYY-MM-DD>-<short-name>.md`; a brief's head has `state:`, `feature:`, `id:`.
- **A feature's head** has `run: <run-id>`; whoever takes it over writes their own.
- **Read the index, then only the entry the work needs.** `private/index/briefs.md`, `decisions.md` and
  `<feature>-reviews.md` list the open ones. Never edit or commit an index; never read a whole folder.
- **A write over a file's size limit** is said at once: delete what is stale or split it (`limits.json`).
  A review report and a finding have no limit: each is written whole, in one file.

## Private or shared

`Plan shared: yes | no` in the project facts decides only whether `work/` is committed; nothing else differs,
and no answer means no. So everything a colleague needs is written in `work/`, never only on the board.

**Never committed:** passwords, keys, tokens, personal data, anything from `private/`. A security finding
stays in `private/findings/` until mended.

The files survive a context reset; a shared plan also survives the session and the computer. The lasting
record is the code, the pull request and the product document. Start from the templates
([feature](templates/FEATURE.template.md), [BRD](templates/BRD.template.md), [PRD](templates/PRD.template.md), [PLAN](templates/PLAN.template.md),
[MILESTONE](templates/MILESTONE.template.md)) and add no section. How they are written and cleaned:
[`../board/board.md`](../board/board.md).

## → NEXT

The file you need above, then back to your step:
[`../step-4-board-and-tasks.md`](../step-4-board-and-tasks.md).
