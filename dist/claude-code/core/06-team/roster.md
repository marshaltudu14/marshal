---
id: 06-team/roster
title: "The team: which agent does what, and who answers which question"
sections: ["3"]
read-when: "Choosing an agent for a slice, or the instant a question arises that you are tempted to answer yourself."
part-of: orchestrate
---

# The team

> **Read when:** you need an agent, or a question or directive landed.

The steps name **duties**. Which **role** holds each is in the roster of the domain: `orch domains` lists the
domains, `orch roster <domain>` prints each role, its runner, tier and step, the duties it holds and the pages
the domain adds to a step. Take every domain the requirement or the project calls for.

A role is not an agent. Send it with its runner, `builder`, `reader` or `planner` (the package's name may stand
in front), the brief's first line `ROLE: <domain>/<name>`. A role marked strong goes with the tool's stronger
model where it lets you. The hook refuses a runner without a known role, or a role on the wrong runner. A brief
names the skills the role is to read (`orch skills --agent <name>`). At each step send what the rosters list for
it, those whose condition holds, in order.

An agent is a person; a skill is know-how that person picks up, named in its brief
([`../01-protocol/sop-12-skills.md`](../01-protocol/sop-12-skills.md)).

## Readers of a review wave

Their brief: [`../05-stages/review-rounds.md`](../05-stages/review-rounds.md).

Per unit one code reader (the screen code reader for a unit that is mostly screens) and two business readers; the
security reader apart on a sensitive unit; one page-set reader per area in the crossing. The data and contract
architects read only when a brief says so. The pull request reader reads what no unit reader could see: the seams
between units, the order of migrations, the checks and the description.

## Who answers a question

You answer none from your own taste, and a directive is routed like a question.

| About | To |
|---|---|
| What should happen, who may, which number, whether to build it | the business planner |
| Sign-in, rights, money, personal data, secrets, public surfaces | the security reader |
| Whether the built thing serves its purpose | a business reader |
| Anything a domain owns | the role its roster names |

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
