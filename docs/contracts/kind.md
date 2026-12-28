# Contract: a project kind

A kind is one folder, `src/kinds/<id>/`, holding `kind.json`
([schema](../../schema/kind.schema.json)) and, only if it needs its own, `agents/`. Adding it changes
nothing else: everything finds kinds by listing the folder.

| Field | Meaning |
|---|---|
| `id`, `title`, `summary` | `id` is the folder name. `summary` is what a person reads when asked. |
| `signs` | File patterns, optionally with a text inside. Any one proposes the kind. |
| `checked` | What "checked" means, as sentences a person can verify. |
| `readers` | Extra readers: agent, angle, when. |
| `proofs` | What must be shown, and when. |
| `fallsAway` | `browser` and/or `phone`: the look and walk this kind does not need. |
| `questions` | Asked in setup only while fewer than five questions were needed. |
| `standards` | Lines added to the standards draft. |

- The user confirms the kind; it is written as `kinds:` in the project facts and not detected again.
- Several kinds add up. A part falls away only when **every** kind of the project lists it.
- A kind adds; it never removes the core (brief, decisions, delegation, reading the change, proof, review
  wave, security where data, money or rights are touched, the user's word before a release).
- No matching kind: say so, ask what "checked" means here, write it in the project facts.
- A kind named in the facts but missing from the package: the run does not start and says why.
- Planned kinds are listed only in the [README](../../README.md). They are never offered.
- The check fails when the core or an agent uses a kind's `id` or `title`.

Examples: [web app](../../src/kinds/web-app/kind.json), [mobile app](../../src/kinds/mobile-app/kind.json).
