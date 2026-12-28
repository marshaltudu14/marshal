# Proof: the old workflow and the package, on the same three requests

Made by `python tests/proof/play.py --old <folder>`; replayed by `test_proof.py`. No model was called:
a session's hook calls were written by hand and given to both engines. `deny` and `block` are
refusals, `refused` a command that would not record, `remark` something said, `passed` nothing said.
"Held" is empty when both did the same in like words.

## Summary

804 moments played on each side. Weaker or missing in the new one: 0. Stronger in the new one: 0. Same decision, other words: 0.

- `fix`, one person against with a second person's commits and a code owners file: 0 moments decided differently.
- `rights`, one person against with a second person's commits and a code owners file: 0 moments decided differently.
- `money`, one person against with a second person's commits and a code owners file: 0 moments decided differently.

Neither engine reads a code owners file: owners and claims between people are not part of the first release (docs/build-order.md, G3).

## fix: The total on a receipt is one cent off.

| Map item | Moment | Old | New | Held |
|---|---|---|---|---|
| step §0 ground | send an agent before the file is read | deny | deny |  |
| step §0 ground | after the file is read | passed | passed |  |
| step §0.5 coordinate | send an agent before the file is read | deny | deny |  |
| step §0.5 coordinate | after the file is read | passed | passed |  |
| step §1 explore | send an agent before the file is read | deny | deny |  |
| step §1 explore | after the file is read | passed | passed |  |
| step §1.5 business case | send an agent before the file is read | deny | deny |  |
| step §1.5 business case | after the file is read | passed | passed |  |
| step §2 question the user | send an agent before the file is read | deny | deny |  |
| step §2 question the user | after the file is read | passed | passed |  |
| step §2.5 what else | send an agent before the file is read | deny | deny |  |
| step §2.5 what else | after the file is read | passed | passed |  |
| step §2.7 requirements and role flow | send an agent before the file is read | deny | deny |  |
| step §2.7 requirements and role flow | after the file is read | passed | passed |  |
| step §3 plan | send an agent before the file is read | deny | deny |  |
| step §3 plan | after the file is read | passed | passed |  |
| step §4 board and tasks | send an agent before the file is read | deny | deny |  |
| step §4 board and tasks | after the file is read | passed | passed |  |
| step §5 branch and tree | send an agent before the file is read | deny | deny |  |
| step §5 branch and tree | after the file is read | passed | passed |  |
| step §6 build a batch | send an agent before the file is read | deny | deny |  |
| step §6 build a batch | after the file is read | passed | passed |  |
| step §6-8 build | send an agent before the file is read | deny | deny |  |
| step §6-8 build | after the file is read | passed | passed |  |
| step §6.5 seed data | send an agent before the file is read | deny | deny |  |
| step §6.5 seed data | after the file is read | passed | passed |  |
| step §8.5 conformance | send an agent before the file is read | deny | deny |  |
| step §8.5 conformance | after the file is read | passed | passed |  |
| step §9 walk | send an agent before the file is read | deny | deny |  |
| step §9 walk | after the file is read | passed | passed |  |
| step §9 review wave | send an agent before the file is read | deny | deny |  |
| step §9 review wave | after the file is read | passed | passed |  |
| step §9.5 database scale | send an agent before the file is read | deny | deny |  |
| step §9.5 database scale | after the file is read | passed | passed |  |
| step §10 cleanup | send an agent before the file is read | deny | deny |  |
| step §10 cleanup | after the file is read | passed | passed |  |
| step §11 targeted tests | send an agent before the file is read | deny | deny |  |
| step §11 targeted tests | after the file is read | passed | passed |  |
| step §12 milestone exit | send an agent before the file is read | deny | deny |  |
| step §12 milestone exit | after the file is read | passed | passed |  |
| step §14.5 commit and reground | send an agent before the file is read | deny | deny |  |
| step §14.5 commit and reground | after the file is read | passed | passed |  |
| step §14.7 ship the feature | send an agent before the file is read | deny | deny |  |
| step §14.7 ship the feature | after the file is read | passed | passed |  |
| step §12.5 pull request and merge | send an agent before the file is read | deny | deny |  |
| step §12.5 pull request and merge | after the file is read | passed | passed |  |
| step §15 close out | send an agent before the file is read | deny | deny |  |
| step §15 close out | after the file is read | passed | passed |  |
| step §15 final report | send an agent before the file is read | deny | deny |  |
| step §15 final report | after the file is read | passed | passed |  |
| agent business-planner | sent without a brief | passed | passed |  |
| agent ux-flow-architect | sent without a brief | passed | passed |  |
| agent architect-tech-lead | sent without a brief | passed | passed |  |
| agent database-migration-architect | sent without a brief | passed | passed |  |
| agent ui-architect | sent without a brief | passed | passed |  |
| agent design-director | sent without a brief | passed | passed |  |
| agent backend-implementer | sent without a brief | passed | passed |  |
| agent frontend-builder | sent without a brief | passed | passed |  |
| agent refactor-optimizer | sent without a brief | passed | passed |  |
| agent dead-code-cleaner | sent without a brief | passed | passed |  |
| agent test-engineer | sent without a brief | passed | passed |  |
| agent backend-reviewer | sent without a brief | passed | passed |  |
| agent frontend-reviewer | sent without a brief | passed | passed |  |
| agent ux-reviewer | sent without a brief | passed | passed |  |
| agent security-auditor | sent without a brief | passed | passed |  |
| agent business-validator | sent without a brief | passed | passed |  |
| agent pr-reviewer | sent without a brief | passed | passed |  |
| agent qa-technical-validator | sent without a brief | passed | passed |  |
| remark missing blocks | a brief with no mode, tree or return | remark | remark |  |
| gate brief | builder sent, no brief and no decision | passed | passed |  |
| gate brief | a brief without example and reason | deny | deny |  |
| gate brief | with the brief | remark | remark |  |
| running agents | a second writer beside one | passed | passed |  |
| running agents | a reader beside two | passed | passed |  |
| remark report not recorded | a report came in, nothing written | remark | remark |  |
| remark reader asked again | a finished reader asked to read again | remark | remark |  |
| gate helper-git | an agent commits | deny | deny |  |
| gate helper-git | an agent switches branch | deny | deny |  |
| gate helper-git | an agent only reads | passed | passed |  |
| gate script-edit | one source file rewritten by script | deny | deny |  |
| gate script-edit | by an inline program | deny | deny |  |
| lead writes code (nothing holds it) | the lead edits source itself | passed | passed |  |
| hook after a reset | what is said at the reset | remark | remark |  |
| gate unread | agent sent before reading | deny | deny |  |
| gate unread | source written before reading | deny | deny |  |
| gate unread | commit before reading | deny | deny |  |
| gate unread | only the carry-on file read | deny | deny |  |
| gate unread | after carry-on file, board and milestone | passed | passed |  |
| gate release | push to the release branch | deny | deny |  |
| gate release | push from PowerShell | deny | deny |  |
| gate release | release command of the project | deny | deny |  |
| gate release | migration of a deployed database | deny | deny |  |
| gate release | migration of a local database | passed | passed |  |
| gate release | this request's own command | passed | passed |  |
| gate release | with the user's word recorded | passed | passed |  |
| gate release | the word is used up | deny | deny |  |
| gate close | batch check ticked without its record | deny | deny |  |
| gate close | walk ticked without its record | deny | deny |  |
| gate close | plan row committed, no pages file | remark | remark |  |
| gate close | review gate ticked while a look is owed | deny | deny |  |
| gate close | plan row committed with a page unseen | deny | deny |  |
| gate close | milestone file removed with a page unseen | deny | deny |  |
| gate close | batch check ticked with its record | passed | passed |  |
| gate wave | pull request without a ledger | deny | deny |  |
| gate wave | pull request without a wave | deny | deny |  |
| reader rule of a wave | wave with no security reader | passed | passed |  |
| reader rule of a wave | wave with one business reader | passed | passed |  |
| reader rule of a wave | wave with no business reader | passed | passed |  |
| gate wave | after the refused waves | passed | passed |  |
| gate wave | after a wave with faults | deny | deny |  |
| gate wave | after a green wave | passed | passed |  |
| gate wave | a later code change | deny | deny |  |
| gate wave | merge by number | deny | deny |  |
| gate wave | a changed file in no unit | deny | deny |  |
| gate wave | a ledger that cannot be read | deny | deny |  |
| gate stop | stop with open tasks | block | block |  |
| gate stop | stop of an agent | passed | passed |  |
| gate stop | stop at the ceiling | remark | remark |  |
| gate stop | stop while the user holds the run | passed | passed |  |
| gate stop | stop with a review owed | block | block |  |
| remark files piling up | five uncommitted files at a limit of three | remark | remark |  |
| remark heavy beside heavy | a second heavy command | remark | remark |  |
| remark folder not cleaned | commit with a closed milestone lying | remark | remark |  |
| remark contended file | a file another session declared | remark | remark |  |
| running agents | a fourth writer | passed | passed |  |
| running agents | a seventh agent | passed | passed |  |
| default uncommitted files (60) | 61 files | passed | passed |  |
| default uncommitted files (60) | 61 files, next dispatch | remark | remark |  |
| default release branches (main, master) | push to main | deny | deny |  |
| default release branches (main, master) | push to a feature branch | passed | passed |  |
| default heavy commands (none) | a build | passed | passed |  |
| gate wave | green before the colleague's commit | passed | passed |  |
| gate wave | the colleague committed to the branch | deny | deny |  |
| gate release | merge into the release branch | deny | deny |  |

With the second person and the code owners file: the same table.

## rights: Only a manager may approve a refund.

| Map item | Moment | Old | New | Held |
|---|---|---|---|---|
| step §0 ground | send an agent before the file is read | deny | deny |  |
| step §0 ground | after the file is read | passed | passed |  |
| step §0.5 coordinate | send an agent before the file is read | deny | deny |  |
| step §0.5 coordinate | after the file is read | passed | passed |  |
| step §1 explore | send an agent before the file is read | deny | deny |  |
| step §1 explore | after the file is read | passed | passed |  |
| step §1.5 business case | send an agent before the file is read | deny | deny |  |
| step §1.5 business case | after the file is read | passed | passed |  |
| step §2 question the user | send an agent before the file is read | deny | deny |  |
| step §2 question the user | after the file is read | passed | passed |  |
| step §2.5 what else | send an agent before the file is read | deny | deny |  |
| step §2.5 what else | after the file is read | passed | passed |  |
| step §2.7 requirements and role flow | send an agent before the file is read | deny | deny |  |
| step §2.7 requirements and role flow | after the file is read | passed | passed |  |
| step §3 plan | send an agent before the file is read | deny | deny |  |
| step §3 plan | after the file is read | passed | passed |  |
| step §4 board and tasks | send an agent before the file is read | deny | deny |  |
| step §4 board and tasks | after the file is read | passed | passed |  |
| step §5 branch and tree | send an agent before the file is read | deny | deny |  |
| step §5 branch and tree | after the file is read | passed | passed |  |
| step §6 build a batch | send an agent before the file is read | deny | deny |  |
| step §6 build a batch | after the file is read | passed | passed |  |
| step §6-8 build | send an agent before the file is read | deny | deny |  |
| step §6-8 build | after the file is read | passed | passed |  |
| step §6.5 seed data | send an agent before the file is read | deny | deny |  |
| step §6.5 seed data | after the file is read | passed | passed |  |
| step §8.5 conformance | send an agent before the file is read | deny | deny |  |
| step §8.5 conformance | after the file is read | passed | passed |  |
| step §9 walk | send an agent before the file is read | deny | deny |  |
| step §9 walk | after the file is read | passed | passed |  |
| step §9 review wave | send an agent before the file is read | deny | deny |  |
| step §9 review wave | after the file is read | passed | passed |  |
| step §9.5 database scale | send an agent before the file is read | deny | deny |  |
| step §9.5 database scale | after the file is read | passed | passed |  |
| step §10 cleanup | send an agent before the file is read | deny | deny |  |
| step §10 cleanup | after the file is read | passed | passed |  |
| step §11 targeted tests | send an agent before the file is read | deny | deny |  |
| step §11 targeted tests | after the file is read | passed | passed |  |
| step §12 milestone exit | send an agent before the file is read | deny | deny |  |
| step §12 milestone exit | after the file is read | passed | passed |  |
| step §14.5 commit and reground | send an agent before the file is read | deny | deny |  |
| step §14.5 commit and reground | after the file is read | passed | passed |  |
| step §14.7 ship the feature | send an agent before the file is read | deny | deny |  |
| step §14.7 ship the feature | after the file is read | passed | passed |  |
| step §12.5 pull request and merge | send an agent before the file is read | deny | deny |  |
| step §12.5 pull request and merge | after the file is read | passed | passed |  |
| step §15 close out | send an agent before the file is read | deny | deny |  |
| step §15 close out | after the file is read | passed | passed |  |
| step §15 final report | send an agent before the file is read | deny | deny |  |
| step §15 final report | after the file is read | passed | passed |  |
| agent business-planner | sent without a brief | passed | passed |  |
| agent ux-flow-architect | sent without a brief | passed | passed |  |
| agent architect-tech-lead | sent without a brief | passed | passed |  |
| agent database-migration-architect | sent without a brief | passed | passed |  |
| agent ui-architect | sent without a brief | passed | passed |  |
| agent design-director | sent without a brief | passed | passed |  |
| agent backend-implementer | sent without a brief | deny | deny |  |
| agent frontend-builder | sent without a brief | deny | deny |  |
| agent refactor-optimizer | sent without a brief | passed | passed |  |
| agent dead-code-cleaner | sent without a brief | passed | passed |  |
| agent test-engineer | sent without a brief | passed | passed |  |
| agent backend-reviewer | sent without a brief | passed | passed |  |
| agent frontend-reviewer | sent without a brief | passed | passed |  |
| agent ux-reviewer | sent without a brief | passed | passed |  |
| agent security-auditor | sent without a brief | passed | passed |  |
| agent business-validator | sent without a brief | passed | passed |  |
| agent pr-reviewer | sent without a brief | passed | passed |  |
| agent qa-technical-validator | sent without a brief | passed | passed |  |
| remark missing blocks | a brief with no mode, tree or return | remark | remark |  |
| gate brief | builder sent, no brief and no decision | deny | deny |  |
| gate brief | a brief without example and reason | deny | deny |  |
| gate brief | with the brief | remark | remark |  |
| running agents | a second writer beside one | passed | passed |  |
| running agents | a reader beside two | passed | passed |  |
| remark report not recorded | a report came in, nothing written | remark | remark |  |
| remark reader asked again | a finished reader asked to read again | remark | remark |  |
| gate helper-git | an agent commits | deny | deny |  |
| gate helper-git | an agent switches branch | deny | deny |  |
| gate helper-git | an agent only reads | passed | passed |  |
| gate script-edit | one source file rewritten by script | deny | deny |  |
| gate script-edit | by an inline program | deny | deny |  |
| lead writes code (nothing holds it) | the lead edits source itself | passed | passed |  |
| hook after a reset | what is said at the reset | remark | remark |  |
| gate unread | agent sent before reading | deny | deny |  |
| gate unread | source written before reading | deny | deny |  |
| gate unread | commit before reading | deny | deny |  |
| gate unread | only the carry-on file read | deny | deny |  |
| gate unread | after carry-on file, board and milestone | passed | passed |  |
| gate release | push to the release branch | deny | deny |  |
| gate release | push from PowerShell | deny | deny |  |
| gate release | release command of the project | deny | deny |  |
| gate release | migration of a deployed database | deny | deny |  |
| gate release | migration of a local database | passed | passed |  |
| gate release | this request's own command | deny | deny |  |
| gate release | with the user's word recorded | passed | passed |  |
| gate release | the word is used up | deny | deny |  |
| gate close | batch check ticked without its record | deny | deny |  |
| gate close | walk ticked without its record | deny | deny |  |
| gate close | plan row committed, no pages file | remark | remark |  |
| gate close | review gate ticked while a look is owed | deny | deny |  |
| gate close | plan row committed with a page unseen | deny | deny |  |
| gate close | milestone file removed with a page unseen | deny | deny |  |
| gate close | batch check ticked with its record | passed | passed |  |
| gate wave | pull request without a ledger | deny | deny |  |
| gate wave | pull request without a wave | deny | deny |  |
| reader rule of a wave | wave with no security reader | refused | refused |  |
| reader rule of a wave | wave with one business reader | refused | refused |  |
| reader rule of a wave | wave with no business reader | refused | refused |  |
| gate wave | after the refused waves | deny | deny |  |
| gate wave | after a wave with faults | deny | deny |  |
| gate wave | after a green wave | passed | passed |  |
| gate wave | a later code change | deny | deny |  |
| gate wave | merge by number | deny | deny |  |
| gate wave | a changed file in no unit | deny | deny |  |
| gate wave | a ledger that cannot be read | deny | deny |  |
| gate stop | stop with open tasks | block | block |  |
| gate stop | stop of an agent | passed | passed |  |
| gate stop | stop at the ceiling | remark | remark |  |
| gate stop | stop while the user holds the run | passed | passed |  |
| gate stop | stop with a review owed | block | block |  |
| remark files piling up | five uncommitted files at a limit of three | remark | remark |  |
| remark heavy beside heavy | a second heavy command | remark | remark |  |
| remark folder not cleaned | commit with a closed milestone lying | remark | remark |  |
| remark contended file | a file another session declared | remark | remark |  |
| running agents | a fourth writer | passed | passed |  |
| running agents | a seventh agent | passed | passed |  |
| default uncommitted files (60) | 61 files | passed | passed |  |
| default uncommitted files (60) | 61 files, next dispatch | remark | remark |  |
| default release branches (main, master) | push to main | deny | deny |  |
| default release branches (main, master) | push to a feature branch | passed | passed |  |
| default heavy commands (none) | a build | passed | passed |  |
| gate wave | green before the colleague's commit | passed | passed |  |
| gate wave | the colleague committed to the branch | deny | deny |  |
| gate release | merge into the release branch | deny | deny |  |

With the second person and the code owners file: the same table.

## money: Charge a late fee on an overdue invoice.

| Map item | Moment | Old | New | Held |
|---|---|---|---|---|
| step §0 ground | send an agent before the file is read | deny | deny |  |
| step §0 ground | after the file is read | passed | passed |  |
| step §0.5 coordinate | send an agent before the file is read | deny | deny |  |
| step §0.5 coordinate | after the file is read | passed | passed |  |
| step §1 explore | send an agent before the file is read | deny | deny |  |
| step §1 explore | after the file is read | passed | passed |  |
| step §1.5 business case | send an agent before the file is read | deny | deny |  |
| step §1.5 business case | after the file is read | passed | passed |  |
| step §2 question the user | send an agent before the file is read | deny | deny |  |
| step §2 question the user | after the file is read | passed | passed |  |
| step §2.5 what else | send an agent before the file is read | deny | deny |  |
| step §2.5 what else | after the file is read | passed | passed |  |
| step §2.7 requirements and role flow | send an agent before the file is read | deny | deny |  |
| step §2.7 requirements and role flow | after the file is read | passed | passed |  |
| step §3 plan | send an agent before the file is read | deny | deny |  |
| step §3 plan | after the file is read | passed | passed |  |
| step §4 board and tasks | send an agent before the file is read | deny | deny |  |
| step §4 board and tasks | after the file is read | passed | passed |  |
| step §5 branch and tree | send an agent before the file is read | deny | deny |  |
| step §5 branch and tree | after the file is read | passed | passed |  |
| step §6 build a batch | send an agent before the file is read | deny | deny |  |
| step §6 build a batch | after the file is read | passed | passed |  |
| step §6-8 build | send an agent before the file is read | deny | deny |  |
| step §6-8 build | after the file is read | passed | passed |  |
| step §6.5 seed data | send an agent before the file is read | deny | deny |  |
| step §6.5 seed data | after the file is read | passed | passed |  |
| step §8.5 conformance | send an agent before the file is read | deny | deny |  |
| step §8.5 conformance | after the file is read | passed | passed |  |
| step §9 walk | send an agent before the file is read | deny | deny |  |
| step §9 walk | after the file is read | passed | passed |  |
| step §9 review wave | send an agent before the file is read | deny | deny |  |
| step §9 review wave | after the file is read | passed | passed |  |
| step §9.5 database scale | send an agent before the file is read | deny | deny |  |
| step §9.5 database scale | after the file is read | passed | passed |  |
| step §10 cleanup | send an agent before the file is read | deny | deny |  |
| step §10 cleanup | after the file is read | passed | passed |  |
| step §11 targeted tests | send an agent before the file is read | deny | deny |  |
| step §11 targeted tests | after the file is read | passed | passed |  |
| step §12 milestone exit | send an agent before the file is read | deny | deny |  |
| step §12 milestone exit | after the file is read | passed | passed |  |
| step §14.5 commit and reground | send an agent before the file is read | deny | deny |  |
| step §14.5 commit and reground | after the file is read | passed | passed |  |
| step §14.7 ship the feature | send an agent before the file is read | deny | deny |  |
| step §14.7 ship the feature | after the file is read | passed | passed |  |
| step §12.5 pull request and merge | send an agent before the file is read | deny | deny |  |
| step §12.5 pull request and merge | after the file is read | passed | passed |  |
| step §15 close out | send an agent before the file is read | deny | deny |  |
| step §15 close out | after the file is read | passed | passed |  |
| step §15 final report | send an agent before the file is read | deny | deny |  |
| step §15 final report | after the file is read | passed | passed |  |
| agent business-planner | sent without a brief | passed | passed |  |
| agent ux-flow-architect | sent without a brief | passed | passed |  |
| agent architect-tech-lead | sent without a brief | passed | passed |  |
| agent database-migration-architect | sent without a brief | passed | passed |  |
| agent ui-architect | sent without a brief | passed | passed |  |
| agent design-director | sent without a brief | passed | passed |  |
| agent backend-implementer | sent without a brief | deny | deny |  |
| agent frontend-builder | sent without a brief | deny | deny |  |
| agent refactor-optimizer | sent without a brief | passed | passed |  |
| agent dead-code-cleaner | sent without a brief | passed | passed |  |
| agent test-engineer | sent without a brief | passed | passed |  |
| agent backend-reviewer | sent without a brief | passed | passed |  |
| agent frontend-reviewer | sent without a brief | passed | passed |  |
| agent ux-reviewer | sent without a brief | passed | passed |  |
| agent security-auditor | sent without a brief | passed | passed |  |
| agent business-validator | sent without a brief | passed | passed |  |
| agent pr-reviewer | sent without a brief | passed | passed |  |
| agent qa-technical-validator | sent without a brief | passed | passed |  |
| remark missing blocks | a brief with no mode, tree or return | remark | remark |  |
| gate brief | builder sent, no brief and no decision | deny | deny |  |
| gate brief | a brief without example and reason | deny | deny |  |
| gate brief | with the brief | remark | remark |  |
| running agents | a second writer beside one | passed | passed |  |
| running agents | a reader beside two | passed | passed |  |
| remark report not recorded | a report came in, nothing written | remark | remark |  |
| remark reader asked again | a finished reader asked to read again | remark | remark |  |
| gate helper-git | an agent commits | deny | deny |  |
| gate helper-git | an agent switches branch | deny | deny |  |
| gate helper-git | an agent only reads | passed | passed |  |
| gate script-edit | one source file rewritten by script | deny | deny |  |
| gate script-edit | by an inline program | deny | deny |  |
| lead writes code (nothing holds it) | the lead edits source itself | passed | passed |  |
| hook after a reset | what is said at the reset | remark | remark |  |
| gate unread | agent sent before reading | deny | deny |  |
| gate unread | source written before reading | deny | deny |  |
| gate unread | commit before reading | deny | deny |  |
| gate unread | only the carry-on file read | deny | deny |  |
| gate unread | after carry-on file, board and milestone | passed | passed |  |
| gate release | push to the release branch | deny | deny |  |
| gate release | push from PowerShell | deny | deny |  |
| gate release | release command of the project | deny | deny |  |
| gate release | migration of a deployed database | deny | deny |  |
| gate release | migration of a local database | passed | passed |  |
| gate release | this request's own command | deny | deny |  |
| gate release | with the user's word recorded | passed | passed |  |
| gate release | the word is used up | deny | deny |  |
| gate close | batch check ticked without its record | deny | deny |  |
| gate close | walk ticked without its record | deny | deny |  |
| gate close | plan row committed, no pages file | remark | remark |  |
| gate close | review gate ticked while a look is owed | deny | deny |  |
| gate close | plan row committed with a page unseen | deny | deny |  |
| gate close | milestone file removed with a page unseen | deny | deny |  |
| gate close | batch check ticked with its record | passed | passed |  |
| gate wave | pull request without a ledger | deny | deny |  |
| gate wave | pull request without a wave | deny | deny |  |
| reader rule of a wave | wave with no security reader | refused | refused |  |
| reader rule of a wave | wave with one business reader | refused | refused |  |
| reader rule of a wave | wave with no business reader | refused | refused |  |
| gate wave | after the refused waves | deny | deny |  |
| gate wave | after a wave with faults | deny | deny |  |
| gate wave | after a green wave | passed | passed |  |
| gate wave | a later code change | deny | deny |  |
| gate wave | merge by number | deny | deny |  |
| gate wave | a changed file in no unit | deny | deny |  |
| gate wave | a ledger that cannot be read | deny | deny |  |
| gate stop | stop with open tasks | block | block |  |
| gate stop | stop of an agent | passed | passed |  |
| gate stop | stop at the ceiling | remark | remark |  |
| gate stop | stop while the user holds the run | passed | passed |  |
| gate stop | stop with a review owed | block | block |  |
| remark files piling up | five uncommitted files at a limit of three | remark | remark |  |
| remark heavy beside heavy | a second heavy command | remark | remark |  |
| remark folder not cleaned | commit with a closed milestone lying | remark | remark |  |
| remark contended file | a file another session declared | remark | remark |  |
| running agents | a fourth writer | passed | passed |  |
| running agents | a seventh agent | passed | passed |  |
| default uncommitted files (60) | 61 files | passed | passed |  |
| default uncommitted files (60) | 61 files, next dispatch | remark | remark |  |
| default release branches (main, master) | push to main | deny | deny |  |
| default release branches (main, master) | push to a feature branch | passed | passed |  |
| default heavy commands (none) | a build | passed | passed |  |
| gate wave | green before the colleague's commit | passed | passed |  |
| gate wave | the colleague committed to the branch | deny | deny |  |
| gate release | merge into the release branch | deny | deny |  |

With the second person and the code owners file: the same table.

## Only the new one refuses

| Map item | Moment | Old | New |
|---|---|---|---|
| size of a run file | a write over one and a half times the limit | no program | deny |
| closing a feature | marked done while a milestone is open | no program | deny |

## What no program holds, in either

These show in no table above. The text that carries each was compared sentence by sentence
(`python tests/proof/texts.py <folder>`, and `words.py` for the engine's messages).

| Map rule | Old | New | Text |
|---|---|---|---|
| 2 the lead does not build | text | text | router, delegation-and-verification |
| 4 small things decided, business questions asked | text | text | step-2-clarify, business-authority |
| 5 tests are written with the code | text | text | batch-build-and-check, step-11 |
| 7 honest reports | text | text | sop-5 and the return formats, final-report |
| 11 replaced code is deleted | text | text | craft-and-code, step-10-cleanup |

A repair (`Kind: repair`, the one-line fix here) records a wave without the security and business readers
in both: `05-stages/review-rounds.md` asks for them, no program does.

## The step texts: what was weaker, and is mended

| Where | Was | Now |
|---|---|---|
| router | "A one-line fix or a question needs no run", a shorter way the old one has not | a one-line fix goes the way of the steps |
| step-0 ground | facts with no `kinds:` line were never told to detect one, so the screen rules now in the kind files (native phone habits among them) reached nobody | the kinds are found, confirmed and written |
| step-2, autonomy | "Ask the user" where the old one says to use the asking tool | the asking tool |

## Differs on purpose

- Outside a run started by its command the new one refuses and says nothing; the old one also held other
  sessions. Exceptions count only in the user's own words; releases and merges are held more widely.
- After a context reset the new one names every feature's open milestones, and lists plan and reviews of the
  current feature only; the old one had every feature's read.
- Run files under `.marshal/work/` stay and can be shared; finished entries are closed (`state: done`), where
  the old one deleted them.
- Web and phone rules stand under the project's kinds; agents are told to read them.

## The old workflow changed while this was proven

Neither side limits the number of agents. The answers above are recorded from the old workflow after it
dropped that limit. Step texts edited on the same occasion were not compared again.
