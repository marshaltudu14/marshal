# Build order

Each slice owns its paths. "From" is a path under `.claude/` in the repository where the workflow lives
today. Nothing is moved with its history. Read every moved file in full for private names. Every slice follows
[the map](map.md): nothing is left out, weakened or left for later.

# First release: the whole present workflow, as a package

Claude Code, web and mobile app. A to E can run side by side: separate paths, joined by the contracts. Then P,
then F.

## A. Engine: `src/engine/`, `tests/engine/`, `tests/refusals/`

From `orchestration/{orch.py, gates.py, test-orch.sh}`.
Change: one module per job (messages and locks, runs and pinning, hook rules, review records, context);
launcher; session-start and after-reset; the three repairs; names from `name.json`; incident comments
removed; shell test ported to Python, no case dropped; recorded sessions for every refusal and remark.
Accept: every old command and hook rule exists; old and new give the same refusals on the recordings; steps
are found with no copy in the project; Python missing is said; a run survives an update.

## B. Core steps: `src/core/` except the paths of C and `setup/`

From `commands/orchestrate.md` (becomes `router.md`) and `workflows/orchestrate/`, same paths.
Change: capability words; "the project's instruction file"; name tokens; the lead is called "the lead";
database, browser and phone habits depend on the project facts; the router handles no words, words and
self-loading.
Accept: neutral and reachable; router within 9.5 KB; every rule of every old file found in the new one, listed
pair by pair.

## C. Run files: `src/core/{05-stages/artifacts,05-stages/board,RESUME.md,01-protocol/sop-7-context-compaction.md}`, `tests/context/`

Change: the folders of [shared and long work](contracts/shared.md) from the start (`work/`, `private/`, one
file per thing, generated indexes), so that sharing later needs no conversion; the reset list.
Accept: the large made-up run stays under 80 KB; no record the gates read is lost.

## D. Agents and kinds: `src/agents/`, `src/kinds/`

From `agents/*.md`.
Change: `model` becomes `tier`; add `title` and `stage`; capability words.
Accept: 18 agents; neutral; no duty removed from any; a one-kind project is never told to do the other kind's
walk.

## E. Build and Claude Code: `src/build/`, `src/tools/claude-code/`, `tests/check.py`, `dist/claude-code/`

From the hooks block in `settings.json` and the hooks table in `INSTALL.md`.
Change: generator, `generate.py`, the README team table, the check runner (other slices add their files under
`tests/`).
Accept: `claude plugin validate` passes; a second build changes nothing; changing `name.json` renames every
output; on a clean machine `/marshal <request>` works and the agent can load it by itself.

## P. Proof that nothing was lost: `tests/proof/`

Needs A to E. Old and new get the same three requests (a one-line fix; a feature with rights; a feature with
money). For each step, gate and rule of the map, write where it showed, or that it did not. The new one is
played once as one person and once with a second person's commits and a code owners file. It costs model use:
set a ceiling and note the cost.
Accept: the new one does everything the old one did; a weaker line is mended and that case played again.

## F. Switch our two products (each in its own repository)

`orchestrate.project.md` becomes `.marshal/project.md`, unchanged in content; then the old Claude Code copy and its
hooks are removed, with the user's word. A copy for another tool stays until the package carries that tool (G2).
Accept: each product runs one milestone; no old hook fires; no earlier run is disturbed.

# Only new things follow, before publishing (parallel)

- G1 Setup: `src/engine/` file counting and kind signs, `tests/setup/`; the step and templates exist. Accept:
  both examples played; at most five questions; nothing overwritten.
- G2 Codex: `src/tools/codex/`, `installer/`, `dist/codex/`. The old `.codex/` copy is not a source. Accept:
  each promised capability tried; where a gate cannot be enforced the step is still done, recorded and said.
- G3 Shared work between people: `src/engine/` sharing module, `tests/shared/`: the switch, the secret check,
  claims, "since you were last here", the old-plan check. Today's work between sessions on one computer is in
  the first release. Accept: the three plays of [shared and long work](contracts/shared.md).
- G4 Release files: README for users, license, contributing, security, changelog, checks on three systems.
  Accept: a stranger installs and types a request in five minutes.

The public release holds G1 to G4.
