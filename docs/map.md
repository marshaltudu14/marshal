# Map: nothing is left out

Every step, gate, reader, wave, hook and refusal of today's workflow is in the first release with the same
strictness. A text is moved, or joined with another while this map shows where the rules of both stand.
Leaving anything out needs the user's word.

## The rules that must hold, for one person and for forty

"Carried by" is a path under `src/core/`. "Refused by the hook" names today's refusals; "Nothing" means the
rule is written but no program holds it. A tool with partial enforcement holds fewer (see its `tool.json`).
Every refusal holds only inside a run (`00-core/rules/enforcement.md`): the package is optional, and outside a
run nothing is refused. An exception counts only in the user's own words.

| # | Rule | Carried by | Refused by the hook |
|---|---|---|---|
| 1 | The business use case comes first; a brief before anything is built | `00-core/rules/business-authority.md`, `01-protocol/sop-10-business-brief.md` | `brief`: a builder sent with no brief or decision |
| 2 | The lead leads and does not build in place of the team | `router.md`, `00-core/rules/delegation-and-verification.md` | Nothing stops the lead writing code. `helper-git`: agents do not change the repository |
| 3 | The right specialist, a complete brief, a fresh agent | `06-team/roster.md`, `src/agents/shared/building.md`, `01-protocol/sop-4-delegation-template.md` | `brief`, `agents`; a reused reader is only remarked |
| 4 | Small things decided and told; business questions asked; disagreement said | `05-stages/step-2-clarify.md`, `00-core/rules/business-authority.md`, `00-core/rules/autonomy-and-stopping.md` | Nothing |
| 5 | Tests with the code; the result looked at in use, by every role | `05-stages/batch-build-and-check.md`, `05-stages/step-9-validate.md`, `05-stages/step-11-targeted-tests.md` | `close`: a walk ticked without its record. Tests themselves: nothing |
| 6 | Builders do not judge; separate readers in waves; security where it matters | `05-stages/review-rounds.md`, `05-stages/artifacts/reviews-ledger.md` | `wave`: no `gh pr create` or `gh pr merge` without a green wave, which names security and two business readers; git merges and pushes are not checked |
| 7 | Honest reports: done, not done, not checked | `src/agents/`, `01-protocol/sop-6-gate-record.md`, `07-ship/final-report.md` | Nothing |
| 8 | Everything in files | `05-stages/board/board.md`, `05-stages/artifacts/00-overview.md`, `RESUME.md` | `unread`: after a reset, nothing goes on until the files are read |
| 9 | Enforced where the tool allows | `00-core/rules/enforcement.md`, `src/engine/` | All refusals of this table |
| 10 | No release without the owner's word | `00-core/rules/git-and-release.md` | `release`, also for a merge no person approved |
| 11 | Replaced code is deleted; nothing half finished | `00-core/rules/craft-and-code.md`, `05-stages/step-10-cleanup.md` | Nothing |
| 12 | A fault that can happen again gets a lesson, held by a check where one can be made; know-how that recurs becomes a project skill, which wins over a shipped one and no update touches | `01-protocol/sop-11-lessons.md`, `01-protocol/sop-12-skills.md` | `close`: a finding without `lesson:`. `lesson`: what a hook lesson names. Skills: nothing |

`script-edit`, the eighth kind of refusal, holds the craft rule "read, then edit"
(`00-core/rules/enforcement.md`). Small work goes the way it goes today: `05-stages/review-rounds.md` ("a
single repair or a production emergency: one wave with the angles it touches, business and security
included") and `05-stages/batch-build-and-check.md`. No shorter way is added.
| 13 | A number someone acts on passes only on a test set that chose nothing, looked at once (a domain that holds a study) | `05-stages/study.md`, `src/engine/study_rule.py` | `study`: a second scoring, a run past budget, naming the sealed path, closing or a pull request without a result |

## Every file of today

The path under `workflows/orchestrate/` is kept under `src/core/`. Tool words become capability words and
names become tokens in all of them.

| Today | Beside moving |
|---|---|
| `00-core/guiding-mandates.md` | |
| `00-core/rules/autonomy-and-stopping.md` | |
| `00-core/rules/business-authority.md` | |
| `00-core/rules/craft-and-code.md` | |
| `00-core/rules/delegation-and-verification.md` | |
| `00-core/rules/enforcement.md` | |
| `00-core/rules/git-and-release.md` | |
| `00-core/rules/process-and-phases.md` | |
| `01-protocol/returns/business-planner.md` | joined into `src/domains/software/roles/business-planner.md` |
| `01-protocol/returns/implementation.md` | joined into `src/agents/` (each builder's return) and `01-protocol/sop-6-gate-record.md` |
| `01-protocol/returns/opportunity-planner.md` | joined into `src/domains/software/roles/business-planner.md` and `05-stages/step-2.5-opportunity.md` |
| `01-protocol/returns/planning-design.md` | joined into `src/agents/` (each planner's return) and `01-protocol/sop-6-gate-record.md` |
| `01-protocol/returns/review-audit.md` | joined into `src/agents/` (each reader's return) and `01-protocol/sop-6-gate-record.md` |
| `01-protocol/sop-1-vocabulary.md` | |
| `01-protocol/sop-3-status-block.md` | |
| `01-protocol/sop-4-delegation-template.md` | |
| `01-protocol/sop-5-return-formats.md` | joined into `01-protocol/sop-4-delegation-template.md` |
| `01-protocol/sop-6-gate-record.md` | |
| `01-protocol/sop-7-context-compaction.md` | |
| `01-protocol/sop-8-standing-audit.md` | |
| `01-protocol/sop-10-business-brief.md` | |
| `02-coordination/00-overview.md` | |
| `02-coordination/channel.md` | |
| `02-coordination/cleanup-and-reaping.md` | |
| `02-coordination/decisions-and-contracts.md` | |
| `02-coordination/non-negotiables.md` | |
| `02-coordination/orch-cli.md` | |
| `02-coordination/phases/a-e-start.md` | |
| `02-coordination/phases/f-h-sync.md` | |
| `02-coordination/phases/i-l-merge.md` | |
| `03-surfaces/live-app-and-browser.md` | browser and phone parts apply by the project's kinds |
| `03-surfaces/miglock-shared-stack.md` | applies when the project has a database |
| `04-modes/README.md` | |
| `05-stages/artifacts/00-overview.md` | new folders and one file per entry |
| `05-stages/artifacts/brd.md` | |
| `05-stages/artifacts/concurrent-milestones.md` | |
| `05-stages/artifacts/milestone-file.md` | |
| `05-stages/artifacts/plan-file.md` | |
| `05-stages/artifacts/prd.md` | |
| `05-stages/artifacts/reviews-ledger.md` | one file per finding; wave lines kept for the engine |
| `05-stages/artifacts/role-flow-matrix.md` | |
| `05-stages/artifacts/standing-rulings.md` | one file per ruling |
| `05-stages/artifacts/templates/BRD.template.md` | |
| `05-stages/artifacts/templates/MILESTONE.template.md` | |
| `05-stages/artifacts/templates/PLAN.template.md` | |
| `05-stages/artifacts/templates/PRD.template.md` | |
| `05-stages/artifacts/templates/WORLD.template.py` | |
| `05-stages/board/board.md` | briefs become one file each |
| `05-stages/board/task-list.md` | |
| `05-stages/batch-build-and-check.md` | |
| `05-stages/review-rounds.md` | |
| `05-stages/simulate.md` | |
| `05-stages/step-0-ground.md` | also offers setup where there is no product document |
| `05-stages/step-0.5-coordinate.md` | |
| `05-stages/step-1-explore.md` | |
| `05-stages/step-1.5-business-case.md` | |
| `05-stages/step-2-clarify.md` | |
| `05-stages/step-2.5-opportunity.md` | |
| `05-stages/step-2.7-prd.md` | |
| `05-stages/step-3-plan-and-delegation-map.md` | |
| `05-stages/step-4-board-and-tasks.md` | |
| `05-stages/step-5-execution-surface.md` | |
| `05-stages/step-6.5-seed.md` | |
| `05-stages/step-6-8-build.md` | |
| `05-stages/step-8.5-conformance.md` | |
| `05-stages/step-9-validate.md` | walks apply by the project's kinds |
| `05-stages/step-9.5-db-scale.md` | |
| `05-stages/step-10-cleanup.md` | |
| `05-stages/step-11-targeted-tests.md` | |
| `05-stages/step-14.5-reground.md` | |
| `05-stages/step-14.7-feature-ship.md` | |
| `06-team/agent-channel.md` | |
| `06-team/delegation-craft.md` | joined into `src/agents/shared/building.md`, `06-team/wave-dispatch.md` and `01-protocol/sop-6-gate-record.md` |
| `06-team/roster.md` | |
| `06-team/wave-dispatch.md` | |
| `07-ship/closeout.md` | |
| `07-ship/final-acceptance-gate.md` | |
| `07-ship/final-report.md` | |
| `07-ship/ship-via-pr.md` | |
| `INSTALL.md` | "What works without what" and the first-run project file stay as written; see below |
| `project-template.md` | setup writes the project facts from it, every heading |
| `README.md` | joined with `src/core/README.md`, which holds its map and its rules for changing the tree |
| `RESUME.md` | |

The router, `commands/orchestrate.md`, becomes `router.md`.

The code angle pages of a review wave and the database scale ladder are in `src/domains/software/` (`review/`,
`steps/`); which role holds each duty the steps name is in its `roster.md`.

## Looks obsolete: kept until the user decides

| What | Why it may go | Until then |
|---|---|---|
| `INSTALL.md`, "Copy" and "Hooks" | the tool installs the package and its hooks | kept in the file, marked for hand installation |
| `orch install`, the copy in the git folder | the launcher and the pinned run do this | the command stays |
| hand copies for other tools in our projects | builds are generated; one of them serves a tool not yet supported | not touched without the user's word |

## Every agent of today

All 18 move to `src/agents/` under the same name, with `role` and one paragraph on skills and lessons. What
several share stands once, in `src/agents/shared/` or `05-stages/review/`, and the build puts it in.

| Agent | Stage |
|---|---|
| `business-planner` | strategy |
| `ux-flow-architect` | plan |
| `architect-tech-lead` | architect |
| `database-migration-architect` | architect |
| `ui-architect` | architect |
| `design-director` | architect |
| `backend-implementer` | develop |
| `frontend-builder` | develop |
| `refactor-optimizer` | develop |
| `dead-code-cleaner` | develop |
| `test-engineer` | review |
| `backend-reviewer` | review |
| `frontend-reviewer` | review |
| `ux-reviewer` | review |
| `security-auditor` | review |
| `business-validator` | review |
| `pr-reviewer` | review |
| `qa-technical-validator` | review |
