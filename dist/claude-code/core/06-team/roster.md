---
id: 06-team/roster
title: "The team: which agent does what, and who answers which question"
sections: ["3"]
read-when: "Choosing an agent for a slice, or the instant a question arises that you are tempted to answer yourself."
part-of: orchestrate
---

# The team

> **Read when:** you need an agent, or a question or directive landed.

Every name below is a **role** of a domain, not an agent. Send it with its runner, `builder`, `reader` or
`planner` (the package's name may stand in front), the brief's first line `ROLE: <domain>/<name>`; below, the
domain is `software`. `orch roster <domain>` lists each role's runner, tier and step. A role marked strong goes
with the tool's stronger model where it lets you. The hook refuses a runner without a known role, or a role on the
wrong runner. A brief names the skills the role is to read (`orch skills --agent <name>`). Where the requirement or the project calls for a further domain, send also what its roster lists for
each step, those whose condition holds, in order.

| Work | Agent |
|---|---|
| Business case, any business question, what else should exist (one per domain) | `business-planner` |
| Flows and every state | `ux-flow-architect` |
| Sections, components, their states | `ui-architect` |
| Art direction and design system (never the builder) | `design-director` |
| Contracts, data models, modules | `architect-tech-lead` |
| Schema, rights, indexes, migration and rollout (design and review) | `database-migration-architect` |
| Server build, migration files, seed data, scale fixes | `backend-implementer` |
| Screen build, exactly to the design system, on real contracts | `frontend-builder` |
| Unit and integration tests, failing test first | `test-engineer` |
| Review | `backend-reviewer`, `frontend-reviewer`, `ux-reviewer`, `security-auditor`, `business-validator` |
| Live walk, when you do not look yourself | `qa-technical-validator` (finds and reports only) |
| Cleanup | `dead-code-cleaner` (deletes), `refactor-optimizer` (quality, live code only) |
| Whole pull request | `pr-reviewer` |

An agent is a person; a skill is know-how that person picks up, named in its brief
([`../01-protocol/sop-12-skills.md`](../01-protocol/sop-12-skills.md)).

## Roles a kind brings

Where the folder of a kind of the project (`kinds/<id>/`) has a `roster.md`, read it: it names that domain's
roles, and at which step to send each. Send a role with the runner the roster gives, `domain-writer` or
`domain-reader`, the brief's first line `ROLE: <kind>/<role>`. At each step it lists, send those whose condition
holds, in the listed order. The hook refuses a runner without a role, or a role on the wrong runner.

## Readers of a review wave

Their brief: [`../05-stages/review-rounds.md`](../05-stages/review-rounds.md).

Per unit one code reader (`backend-reviewer`, or `frontend-reviewer` for a unit that is mostly screens) and
two `business-validator`s; `security-auditor` apart on a sensitive unit; one `ux-reviewer` per area in the
crossing. `database-migration-architect` and `architect-tech-lead` read only when a brief says so.
`pr-reviewer` reads what no unit reader could see: the seams between units, the order of migrations, the
checks and the description.

## Who answers a question

You answer none from your own taste, and a directive is routed like a question.

| About | To |
|---|---|
| What should happen, who may, which number, whether to build it | `business-planner` |
| Module boundaries, contracts, where behaviour belongs | `architect-tech-lead` |
| Tables, constraints, policies, indexes, existing rows | `database-migration-architect` |
| Look, hierarchy, the design system | `design-director` |
| Journeys and states | `ux-flow-architect` |
| Sign-in, rights, money, personal data, secrets, public surfaces | `security-auditor` |
| Whether the built thing serves its purpose | `business-validator` |

The answer to anything a person would notice is a business brief. It reaches the user only after the
specialist answered, as an informed choice with a recommendation. If the user holds to a wish over a
concern, build what the use case supports and add an override row to the Board.

## One job, one agent; one owner per shared thing

A new task is a new agent. Builders do not review their own work or walk the app; QA does not mend; only you
commit, apply migrations locally, restart servers and tick.

| Shared thing | Owner |
|---|---|
| Migration folder and local database | one task at a time (the migration queue in the plan) |
| Test server and test slots | the milestone the open set names; you start and stop it |
| Browser profile and phone | the milestone being walked |
| Development servers | you |

A hand-off says: from, to, what changed, what to do, what not to touch, and a check that proves it done.

## → NEXT

The prompt: [`../01-protocol/sop-4-delegation-template.md`](../01-protocol/sop-4-delegation-template.md).
An answer came back: [`../01-protocol/sop-6-gate-record.md`](../01-protocol/sop-6-gate-record.md).
