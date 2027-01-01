# Contract: a domain

A domain is one folder, `src/domains/<id>/`, self-contained. Adding it changes no other file.

| File | Holds |
|---|---|
| `domain.json` | [schema](../../schema/domain.schema.json): `applies` (one sentence: when a task needs it), `team` (role, `step`, `when`), `readers`, `wave`, `checked`, `proofs`, `surfaces`, `standards`, `questions`, `fallsAway`, `signs`, `skills`, `includes`, `holds` (only names the engine knows) |
| `roles/<name>.md` | one role: head (`name`, `role` of `builder`, `reader` or `other`, `tier`, `title`, `stage`, `brief: required` for a role that makes something for a person, `description` naming when to send it and a neighbour) and its whole instructions |
| `shared/` | text its roles bring in with an include line |

A role is never registered, so it costs a session nothing. Only three agents are: `builder`, `reader` and
`planner`, one per value of `role`. The lead reads `orch roster <id>` and sends a runner whose brief starts
`ROLE: <id>/<name>`; the runner reads its role with `orch role <id>/<name>`. The gates know it by the role's name,
so a role's name is unique over all domains. A domain ships no code: a new kind of hold is an engine change.
