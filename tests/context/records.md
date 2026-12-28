# Where each record a program reads now lives

For the engine. Paths are under `<home checkout>/{{folder}}/`, never a worktree's copy. `<run-id>` is the
message-bus id (`ORCH-<slug>-<HHMM>`). `<feature>` is the feature's folder name (`<slug>-F<NN>`). What is
not named here (locks, sessions, messages, `decisions.json` of `orch decide`, allow list, gate log) stays in
`<git common dir>/orchestration/` unchanged.

## Layout

```
project.md
work/<feature>/feature.md  plan.md  role-flow.md  pages.md
work/<feature>/business.md  requirements.md
work/<feature>/milestones/<slug>-M<NN>.md
work/<feature>/reviews/ledger.md
work/<feature>/reviews/<YYYY-MM-DD>-wave-<NNN>-<scope>.md
work/<feature>/reviews/<YYYY-MM-DD>-<name>.md        one finding or not-a-fault
work/briefs/<YYYY-MM-DD>-<name>.md
work/decisions/<YYYY-MM-DD>-<name>.md
private/runs/<run-id>/board.md  run.json  pinned/  agents/
private/index/briefs.md  decisions.md  milestones.md  <feature>-reviews.md     generated, never edited
private/findings/<feature>/<YYYY-MM-DD>-<name>.md    security finding until mended
private/scratch/
```

## Three rules for every reader

1. **Closed** = a line `state: done` in the file's head (the lines before the first blank line or heading,
   with or without `---`). No such line = open. A closed milestone, finding, brief or decision leaves the
   indexes and every count of open work. A feature whose `feature.md` is `state: done` is held by no gate,
   and its ledger answers no pull request check (today its folder is deleted). **No closing line lifts a
   gate by itself**: the engine holds it as the table "What one line releases" says.
2. **A run's features** (today: the folders inside the run folder) are the union of: folders named in the
   board's Portfolio first column, and folders whose `feature.md` has `run: <run-id>`. Gates that today walk
   the run folder walk these, never all of `work/`.
3. **A run exists** (today: `.claude/orch/<ORCH-ID>/` is a folder) when `private/runs/<run-id>/` does.

## What one line releases

**A feature owes** an open milestone; in a closed one a box not ticked or a gate without its record; a
review wave (a scope of its ledger that is not green, a ledger that cannot be read, or committed work with no
ledger; a `Waiver:` settles it); a page without its look; an open finding, security findings included. While
it owes any of these the engine refuses, naming what is owed, an Edit or Write that adds `state: done` to its
`feature.md`, or changes or removes its `run:` line to anything but this run's id, and a shell command or
inline program that writes, moves or removes its folder (or one above it), `feature.md`, `pages.md`, the
ledger, a wave file or an open finding.

| `state: done` in | Releases | Set by | Otherwise |
|---|---|---|---|
| `feature.md` | every gate of the feature | nothing owed | refused; with `dropped: <the user's words, YYYY-MM-DD>` in the head it passes and is remarked with what is left undone |
| a milestone | its open work at a stop, its gates | every box ticked or `N/A`, every gate with its record, every page looked at; never by a shell command while the feature owes | refused; `orch allow close "<the user's words>"` lets one through, and is logged |
| a finding | its hold on closing the feature | its head says `lesson: <file under lessons/>` or `lesson: none, <why>`, and the last wave of its scope, recorded after it, is green | refused without the lesson line (`orch allow close "<the user's words>"` lets one through); remarked without the wave |
| a brief or decision | no gate; it leaves the lists | the lead | remarked |

## Record by record

| Record a gate or command reads | Today | Now: file | Heading or line, exactly |
|---|---|---|---|
| The step the run is in | `BOARD.md` | `board.md` | `NOW: §<n> <step> → <path under core/>`, such as `05-stages/step-9-validate.md`. The file is looked for in the run's `pinned/core/` |
| The user holds the run | `BOARD.md` | `board.md` | `NOW: HOLD…` or `NOW: PAUSED…` |
| A feature is idle | Board table row | `board.md`, `## Portfolio` | a `\|` row naming the folder, with a cell that begins `paused`, `parked`, `queued`, `on hold` or `held` |
| Current feature (for the reading list) | none | `board.md` | `FEATURE: <feature>`; if absent, the first Portfolio row that is not idle |
| Board size remark | 1,500 words | `board.md` | 1,500 words, and `files.board` bytes of `limits.json` |
| Writing the board binds the session | path `/.claude/orch/ORCH-*/BOARD.md` | `board.md` | path `/{{folder}}/private/runs/(ORCH-[\w.-]+)/board.md`, by Edit or Write, not by an agent |
| Read after a reset | RESUME, Board, newest open milestone | `core/RESUME.md`, `board.md`, newest open milestone of the run's features that are not idle | same three, same refusal |
| Run files may be written before reading | `/.claude/orch/` | `{{folder}}/work/`, `{{folder}}/private/` | not `private/runs/*/pinned/`, not `project.md` |
| "A report came in and nothing was written" | edit under `/.claude/orch/` | edit under the two folders above | same |
| Unticked and ticked boxes (stop) | `*/milestones/*.md` | open milestone files of the run's features that are not idle | lines `- [ ]` (not `- [ ] <`), `- [x]` |
| A gate is ticked | milestone file | milestone file | `- [x] M<NN>-CHECK…` or `- [x] M<NN>-G<nn>…`; which gate by words: `batch check`, `QA walk`, `scale pass`, `green review` or `review wave`; `N/A` on the line passes |
| Batch record | milestone file or Board | the same two | `BATCH <n>: PASS` |
| Walk record | the same | the same | `QA M<NN>: PASS` or `QA M<NN>: N/A` |
| Scale record | the same | the same | `SCALE M<NN>:` |
| A milestone closes: plan row | `PLAN.md` | `work/<feature>/plan.md` | a row `\| M<NN> \| … \| committed …` |
| A milestone closes: file removed | `rm`, `mv` | the same | a command removing or moving `milestones/*-M<NN>.md` |
| A milestone closes: marked | none (new way of closing, so it must be held) | milestone file | an Edit or Write that adds `state: done`; same page check as the two rows above, and every box earned (below) |
| Built feature owes a review (stop) | no milestone file, and a commit row or a wave | no open milestone file, and | `plan.md` line holding `committed` and a 7 to 40 digit hex id, or any wave file |
| Feature is planned (ten-line state) | `PLAN.md` exists | `plan.md` exists | |
| Page looks | `<feature>/PAGES.md` | `work/<feature>/pages.md` | columns `\| page \|`, one per surface `id` of the project's kinds (no kind named: `web`, `phone`), `\| touched by \| waits for \|`; an empty cell of any surface = owed, and so is a declared surface with no column |
| Ledger of a feature | `<feature>/REVIEWS.md` header | `reviews/ledger.md` | `Branch:`, `Kind: feature` or `repair - <reason>`, `Waiver:`, one `Unit: <name> = <patterns>` per unit. Newest changed ledger wins for a branch |
| `orch rounds init` template | ```` ```markdown ```` block in `reviews-ledger.md` | the first such block of `core/05-stages/artifacts/reviews-ledger.md` | writes `ledger.md` |
| One recorded wave, milestone wave, reset | a table row | one wave file | `kind: wave`, `n:`, `scope:`, `code:`, `readers:`, `faults:`, `at:`, `result: CLEAN\|FAULTS\|RESET`. `n` is `-` for a milestone wave and a reset |
| Order of waves (the last one decides) | table order | wave files | by `at:`, then file name. `NNN` = highest in the folder plus one |
| Ledger cannot be read | a row that is not 7 cells | `reviews/` | refuse when: `ledger.md` lacks `Branch` or a known `Kind`; a file has no `kind:` of `wave`, `finding`, `not-a-fault`; a wave lacks a key or has another `result` |
| Ledger is absent | no `REVIEWS.md` | no `ledger.md` | same refusal |
| Open findings | `## Open findings` lines | finding files | `kind: finding`, `scope:`, `severity:`, `# <one line>`; open until `state: done` |
| Not faults | `## Not faults` lines | files | `kind: not-a-fault`, `# <what, and why not>` |
| What a finding taught | none | `work/lessons/<fault>.md`, `private/lessons/<fault>.md` until mended | `# <what goes wrong>`, `held: guard <path>\|hook\|text`, `applies:`, `from:`, `until:`, the rule; a hook lesson adds `refuse-command: <text>` or `refuse-write: <path pattern> :: <text>` with `refused:` and `passes:` examples, a text lesson `no-check: <why>`. Hook lessons are refused in a run (`orch allow lesson "<the user's words>"` lets one call pass); one that fails its examples or cannot be read is not applied, and that is said. `orch lesson check` holds the limits |
| Business brief in a file | `BRIEFS.md` | `work/briefs/*.md` | Edit or Write of such a file: a new `BUSINESS BRIEF BB-<nn>` title is checked and its card shown; the brief runs to the first blank line; `example` and `because` required |
| A builder's prompt names a decision | `BUSINESS BRIEF`, `BB-<nn>`, `SERVES:`, `NO DECISION:`, `BRIEFS.md`, a brief file path | the same | `briefs/<date>-<name>.md` already matches; keep `BRIEFS.md` too |
| Coverage | `COVERAGE:` lines | `requirements.md`, `plan.md`, `board.md` | **no program reads it**, today or now |
| Business requirements, in full | `BRD.md` | `work/<feature>/business.md` | `BRD-<n>` rows; no size limit; no program reads it |
| Product requirements, in full | `PRD.md` | `work/<feature>/requirements.md` | `PRD-<brd>.<n>` rows; about 120 lines is a remark at most, never a refusal; no program reads it |
| Requirement ids compared | none | `feature.md` against the two above | the lead's coverage check: the same `BRD-` and `PRD-` ids in first table cells; the full file holds |
| Rulings | `RULINGS.md` | `work/decisions/*.md` | no program reads it; `decisions.md` index lists open ones |
| Clean-the-folder remark | size of `.claude/orch`; Board words; `*/milestones/committed/*.md` | size of `work/` and `private/` without `pinned/` over 20 MB; board; `work/*/milestones/committed/*.md` | |
| Project keys | `.claude/orchestrate.project.md` | `project.md` | `Base branch`, `Release branches`, `Document paths`, `Release commands`, `Deployed database commands`, `Heavy commands`, `Uncommitted files` |

## Generated indexes

Written by the engine after `orch rounds`, at session start, after a reset and by `engine context`. One line
per open thing, never more than the limit. What does not fit is counted in a last line
`+<n> more open in <folder>`, never dropped in silence.

| File | Limit key | Lines, in this order |
|---|---|---|
| `private/index/briefs.md` | `briefsIndex` | open briefs, current feature first, then newest first: `BB-<nn> <title, at most 80 characters> \| <file name>` |
| `private/index/<feature>-reviews.md` | `reviewsIndex` | one line per scope `<scope>: green\|open`; then `Waiver:` if any; open findings `<severity> <scope> <line> \| <file name>` (security ones from `private/findings/`); then `not a fault: <line>` |
| `private/index/milestones.md` | `milestonesIndex` | every open milestone of the run's features, idle ones too: `work/<feature>/milestones/<file>` |
| `private/index/decisions.md` | `briefsIndex` | open decisions, newest first: `<id> <kind> <line> \| <file name>` |

## The reading list after a reset

`engine context <run-id>` prints these, each with its bytes and the total, and fails over
`totals.afterReset` or a file's own limit:

`core/router.md` · `core/RESUME.md` · the step file on `NOW:` · `project.md` · `board.md` ·
`private/index/briefs.md` · `private/index/milestones.md` · the current feature's `feature.md` (limit `requirement`; never `business.md` or `requirements.md`), `plan.md` and reviews index · the newest open
milestone files, at most `openMilestones`.
