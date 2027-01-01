# Contract: a project kind

A kind is one folder, `src/kinds/<id>/`, holding `kind.json`
([schema](../../schema/kind.schema.json)) and nothing else; people a field needs are roles of a [domain](domain.md). Adding it changes
nothing else: everything finds kinds by listing the folder.

| Field | Meaning |
|---|---|
| `id`, `title`, `summary` | `id` is the folder name. `summary` is what a person reads when asked. |
| `signs` | File patterns, optionally with a text inside. Any one proposes the kind. |
| `checked` | What "checked" means, as sentences a person can verify. |
| `readers` | Extra readers: agent, angle, when. |
| `proofs` | What must be shown, and when. |
| `surfaces` | The screens of this kind, possibly none: `id` (its page-list column and its line in the QA record), `label` (what a person reads), `walk` (how it is walked and proven). Kinds that name one `id` share it. |
| `fallsAway` | What this kind does not need: `what`, and `why` as a sentence a person reads. |
| `questions` | Asked in setup only while fewer than five questions were needed. |
| `standards` | Lines added to the standards draft. |

- The user confirms the kind; it is written as `kinds:` in the project facts and not detected again.
- Several kinds add up. A look is owed on every surface of every kind of the project, and falls away only
  when **no** kind of the project has that surface. `fallsAway` explains it; it removes nothing by itself.
- With no `kinds:` line, the surfaces are `web` and `phone`, and a page that has no such surface says `n/a`.
- With `kinds: []`, or kinds that have no screen, the one surface is `use`: the product is run as its user does.
- A kind adds; it never removes the core (brief, decisions, delegation, reading the change, proof, review
  wave, security where data, money or rights are touched, the user's word before a release).
- No matching kind: say so, ask what "checked" means here, write it in the project facts.
- A kind named in the facts but missing from the package: the run does not start and says why.
- Planned kinds are listed only in the [README](../../README.md). They are never offered.
- The check fails when the core or an agent uses a kind's `id` or `title`.

Examples: [web app](../../src/kinds/web-app/kind.json), [mobile app](../../src/kinds/mobile-app/kind.json).
