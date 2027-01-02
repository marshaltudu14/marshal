# Contract: a domain

A domain is one folder, `src/domains/<id>/`, self-contained. Adding it changes no other file.

| File | Holds |
|---|---|
| `domain.json` | [schema](../../schema/domain.schema.json): `applies` (one sentence: when a task needs it), `team` (role, `step`, `when`), `readers`, `wave`, `checked`, `proofs`, `surfaces`, `standards`, `questions`, `fallsAway`, `signs`, `skills`, `includes`, `holds` (only names the engine knows) |
| `roles/<name>.md` | one role: head (`name`, `role` of `builder`, `reader` or `other`, `tier`, `title`, `stage`, `brief: required` for a role that makes something for a person, `description` naming when to send it and a neighbour) and its whole instructions |
| `roster.md` | which role holds each duty the steps name, and who answers the domain's questions |
| `review/`, `steps/` | pages the domain adds to a review wave or a step; `orch roster` lists them |
| `shared/` | text its roles bring in with an include line |

Every role is an agent of its own, registered under the role's name, so a role's name is unique over all domains.
A tool's build puts them where that tool looks for agents; `role: reader` takes the editing tools away. Every
session lists every agent, and each description takes context in it: the check caps all of them together. The lead
reads `orch roster <id>` and sends the agent it names. The core and the engine name no domain and no role. `default: true` takes a domain
on every feature, and its `wave` names the readers every green wave names. A role with `reread: yes` may read the
same change again. A domain ships no code: a new kind of hold is an engine change.

## A kind of project

A domain with `signs` is also a kind of project: setup finds it by those files, and the `kinds:` line of the project
facts takes it for every feature. A feature adds others with `domains:` in its head.

- The user confirms the kind; it is written as `kinds:` in the project facts and not detected again.
- Several add up. A look is owed on every surface of every domain taken, and falls away only when none has it.
  `fallsAway` explains it; it removes nothing by itself. Domains that name one surface `id` share it.
- A surface is `id` (its page-list column and its line in the QA record), `label` (what a person reads) and `walk`
  (how it is walked and proven).
- With no `kinds:` line, the surfaces are `web` and `phone`, and a page that has no such surface says `n/a`.
- With `kinds: []`, or domains that have no screen, the one surface is `use`: the product is run as its user does.
- A domain adds; it never removes the core (brief, decisions, delegation, reading the change, proof, review wave,
  security where data, money or rights are touched, the user's word before a release).
- No matching kind: say so, ask what "checked" means here, write it in the project facts.
- A domain named in the facts but missing from the package: the run does not start and says why.
- The check fails when the core or a software role uses the `id` or `title` of a domain with `signs`.

Examples: [web app](../../src/domains/web-app/domain.json), [mobile app](../../src/domains/mobile-app/domain.json).
