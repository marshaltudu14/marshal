# MARSHAL: Full Dev Team

**MARSHAL** gives your coding agent a whole development team: from idea to a reviewed result, released only
on your word. It orchestrates the work in seven steps.

- **Map**: reads your project and finds what is already there.
- **Ask**: puts to you the business questions it cannot settle itself.
- **Require**: writes a brief and numbered requirements before anything is built.
- **Split**: cuts the work into milestones and tasks and hands them to specialist agents.
- **Hold**: inside a run, hooks refuse steps not yet due and hold releases until you say so.
- **Audit**: agents that did not build it review it until they find nothing.
- **Learn**: a fault that can happen again becomes a check or a short lesson.

**Not published yet:** install it from a copy of this folder.

## Install, then type what you want

In a terminal, once, with the path of your copy. It stays installed for every project:

```
claude plugin marketplace add <path to this folder>
claude plugin install marshal@marshal
```

Start a new session, then:

```
/marshal add online booking
```

Nothing to fill in. It reads your project and asks only what it cannot find. In Codex:
`$marshal:marshal add online booking`. With no words it says where the work stands.

## The lead and the team

You are the founder or client: money, release and direction are yours. One agent is **the lead**. It looks
into what you have, plans, decides or asks you, hands work to the team, reads what comes back and answers for
the result.

The lead is in the middle, the team is around it, and everything leads back to one brief.

<!-- team table: generated from src/agents, do not edit -->
| Step | The team | What happens |
|---|---|---|
| **Require** | business planner, journey designer | A rough request becomes a business case, numbered requirements, user journeys and milestones |
| **Split** | architect, database architect, screen architect, design director, server developer, screen developer, refactoring developer, cleanup developer | Contracts, stored data, screens and look, then the work itself, in parallel where it is safe |
| **Audit** | test engineer, server reviewer, screen reviewer, experience reviewer, security reviewer, business reviewer, pull request reviewer, quality tester | Readers who did not build it, until nothing is found |
<!-- end of team table -->

## Alone or with forty people

The same team, steps and reviews. No size to choose. A plan can stay private or be shared through git, for
work that takes an evening or months.

## What it keeps

A brief before anything is built. Separate people to build and to judge. Honest reports. Everything in files.
No release without your word. Nothing here switches a review or a gate off inside a run.
[All eleven rules, and what enforces each](docs/map.md).

## Optional

It works only when you call it. Outside a run no hook refuses or says anything, also in a repository where
others use it. Inside a run it holds the usual publishing, deploying and merging commands until you say so;
it cannot hold what is done outside that session. To stop, say you leave the run.

## Support

| Project kind | State |
|---|---|
| Web app, mobile app | first release |
| Library or command line, website, API, desktop, machine learning, data pipeline, infrastructure, game | planned |

| Coding tool | State |
|---|---|
| Claude Code | first release |
| Codex | before publishing; some rules are done and recorded but not enforced |
| Copilot CLI, OpenCode, Cursor, Antigravity | planned |

## Layout

| Path | Holds |
|---|---|
| `name.json` | every name |
| `src/core/` | the steps, naming no tool or kind; reading limits |
| `src/agents/` | the agents, written once |
| `src/engine/` | the helper program and hooks |
| `src/kinds/<id>/` | [one folder per project kind](docs/contracts/kind.md) |
| `src/tools/<id>/` | [one folder per coding tool](docs/contracts/tool.md) |
| `src/build/` | makes each tool's files |
| `dist/` | generated; never edited |
| `installer/` | what a tool's package cannot carry |
| `schema/`, `tests/` | manifest shapes and checks |

Also: [setup and settings](docs/contracts/setup.md), [shared and long work](docs/contracts/shared.md),
[runs, versions, limits and tests](docs/contracts/engine.md).

A new kind or tool is one new folder. If it needs a change elsewhere, that is a bug.

## Still to do before publishing

License, a trademark and domain check of the name, and a logo.

Topics: Claude Code plugin, agent team, multi-agent orchestration, agentic engineering, coding agents,
requirements, code review.
