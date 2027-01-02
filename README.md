# MARSHAL: Map, Ask, Require, Split, Hold, Audit, Learn

**M**ap the project · **A**sk what only you can settle · **R**equire it in writing · **S**plit it among
specialists · **H**old what is not due · **A**udit until nothing is found · **L**earn from every fault.

**MARSHAL** is a Claude Code plugin that gives your coding agent a development team of specialist
subagents: multi-agent orchestration from an idea to a reviewed result, released only on your word.

**It is early.** It has been tried on one large project and one empty folder. Expect rough edges.

## The team at work

```mermaid
flowchart LR
    lead(["The lead"]) --> plan

    subgraph plan["Plan"]
        direction LR
        planner["business-planner"]
        flows["ux-flow-architect"]
        contracts["architect-tech-lead"]
        schema["database-migration-architect"]
        screens["ui-architect"]
        style1["design-director"]
    end

    subgraph build["Build"]
        direction LR
        server["backend-implementer"]
        client["frontend-builder"]
        tests["test-engineer"]
    end

    subgraph check["Check"]
        direction LR
        qa["qa-technical-validator"]
        dead["dead-code-cleaner"]
        refactor["refactor-optimizer"]
    end

    subgraph review["Review"]
        direction LR
        breview["backend-reviewer"]
        freview["frontend-reviewer"]
        secure["security-auditor"]
        bv["business-validator x2"]
        ux["ux-reviewer"]
    end

    subgraph ship["Ship"]
        direction LR
        prr["pr-reviewer"]
    end

    plan --> build --> check --> review --> ship
    review -->|"fault"| build

    classDef agent fill:#b9d7ff,stroke:#1f4e8c,color:#000
    class planner,flows,contracts,schema,screens,style1,server,client,tests,qa,dead,refactor,breview,freview,secure,bv,ux,prr agent
```

The lead sends every agent and checks every report. Agents stacked in one stage can work side by side.

Each specialist is an agent of its own, such as `marshal:backend-implementer`, with its own instructions, model
and limits; a reviewer is sent without the Edit and NotebookEdit tools, and can still write its report with Write
or a shell. One plugin holds them all, grouped by domain in the source, and every session lists all of them, so any project can use any domain. Their one-line descriptions
take a little of each session's context: about 2,500 tokens for the 48 there are now.

## The whole run

```mermaid
flowchart TD
    begin(["/marshal + your request"]) --> ask["Map the project, ask you"]
    ask --> req["Require and split"]
    req --> build["Build a milestone, check, walk"]
    build -->|"fault: mend, or next milestone"| build
    build --> review["Review by fresh readers"]
    review -->|"fault: mend, read again"| review
    review -->|"green"| ship["Pull request, merge on your word"]
```

[The full maps, step by step](docs/workflow.md).

## Needs

- Claude Code.
- Python 3.9 or newer. No run starts without it.
- On Windows, Git Bash: the hooks run in it.

## Get started

In a terminal, once. It stays installed for every project:

```
claude plugin marketplace add marshaltudu14/marshal
claude plugin install marshal@marshal
```

Start a new session, then:

```
/marshal add online booking
```

Nothing to fill in. It reads your project and asks only what it cannot find.

## Examples

| You have | You type | What happens |
|---|---|---|
| An empty folder | `/marshal build a booking app for a small salon` | It offers setup, asks what it cannot settle, writes the brief and numbered requirements, then builds and reviews in milestones. |
| An app, and a feature to add | `/marshal add online booking` | It reads the project first, plans around what is there and builds on a branch of its own. |
| A bug | `/marshal customers can book the same slot twice` | It takes the report through the same steps, scoped to the fault, and has the fix reviewed. |
| Work under way, and you were away | `/marshal` | It says where the work stands and offers to carry on. |

## Updating

In a terminal, then restart your session:

```
claude plugin marketplace update marshal
claude plugin update marshal@marshal
```

From 0.3, the agents `builder`, `reader` and `planner` are gone and each role is an agent of its own. An open run
keeps its checks, and they know the new agents; its steps still name the old three until you renew it.

An open run keeps the checks it started with until you renew it (below). If the lead says its run lost its checks (a run an earlier version closed while still in use), tell it:
"start this run again", and it restores them.

## Renewing a run's checks

A run keeps the version it started with. To give the open runs of a project the installed version, type this
yourself, in your own terminal, in the project folder:

```
git marshal-renew
```

It is the same in PowerShell, cmd, Git Bash and sh, and it names each run it renewed. After updating the
plugin, start a session first. The command is there once a run has been started, or resumed, with a version
that has it. Only you can run it: an agent of a run is refused, and so is anything that is not a terminal.

## How it works

You are the founder or client: money, release and direction are yours. One agent is **the lead**. It plans,
decides or asks you, hands work to the team, reads what comes back and answers for the result. The work goes
in seven steps:

- **Map**: reads your project and finds what is already there.
- **Ask**: puts to you the business questions it cannot settle itself.
- **Require**: writes a brief and numbered requirements before anything is built.
- **Split**: cuts the work into milestones and tasks and hands them to specialist agents.
- **Hold**: inside a run, hooks refuse steps not yet due.
- **Audit**: agents that did not build it review it until they find nothing.
- **Learn**: a fault that can happen again becomes a check or a short lesson.

## The team

<!-- team table: generated from src/agents, do not edit -->
| Step | The team | What happens |
|---|---|---|
| **Require** | business planner, journey designer | A rough request becomes a business case, numbered requirements, user journeys and milestones |
| **Split** | architect, database architect, screen architect, design director, server developer, screen developer, refactoring developer, cleanup developer | Contracts, stored data, screens and look, then the work itself, in parallel where it is safe |
| **Audit** | test engineer, server reviewer, screen reviewer, experience reviewer, security reviewer, business reviewer, pull request reviewer, quality tester | Readers who did not build it, until nothing is found |

The domain "Machine learning and AI" has these roles:

| Step | Roles |
|---|---|
| Require | data explorer, labeling lead, problem framer, research scout |
| Split | agent and retrieval specialist, data collector, data engineer, evaluation engineer, experiment designer, experiment runner, feature engineer, generative media specialist, inference optimizer, language model specialist, deployment engineer, model architect, monitoring engineer, recommendation specialist, reinforcement learning specialist, research writer, speech and audio specialist, tabular specialist, time series specialist, training engineer, vision specialist |
| Audit | data auditor, methods reviewer, ML code reviewer, reproduction checker, safety reviewer |
<!-- end of team table -->

## What it keeps

- Honest reports: done, not done, not checked.
- Everything in files, so the work survives a long or interrupted session.
- Inside a run, only your own words lift a refusal: of publishing, deploying and releasing, and of
  `gh pr create` or `gh pr merge` while a review is owed. New work waits until the feature in hand is reviewed
  until nothing is found, unless you say to start it now; you may also waive a review.
- It works only when you call it. Outside a run no hook says anything or refuses, also in a repository where
  others use it. To stop, say you leave the run.

[All the rules, and what enforces each](docs/map.md).

## Limits

- Inside a run it holds the usual publishing, deploying and merging commands. It cannot hold what is done
  outside that session.
- The rule is that nothing reaches the base unreviewed. The review gate catches obvious slips only: it reads
  `gh pr create` and `gh pr merge` (GitHub's `gh` only), typed plainly. The review gate does not check git merges or pushes; a push to
  `main` still waits for your word.
- A run sends many agents, so it uses far more of your model allowance than a single chat.
- A plan can be committed to git for others to read. Claims between people on different computers are not
  there yet.

## Support

| Project kind | State |
|---|---|
| Web app, mobile app | first release |
| Library or command line, website, API, desktop, machine learning, data pipeline, infrastructure, game | planned |

| Coding tool | State |
|---|---|
| Claude Code | first release |
| Codex, Copilot CLI, OpenCode, Cursor, Antigravity | planned |

## Branches and contributing

| Branch | Holds |
|---|---|
| `main` | the working version; the install above takes it |
| `dev` | work in progress; it may be broken |

To try `dev`, add `marshaltudu14/marshal#dev` as the marketplace instead. Send pull requests to `dev`, after
`python src/build/build.py` and `python tests/check.py`. How the source is laid out:
[docs](docs/README.md).

## License

[Apache-2.0](LICENSE). See [NOTICE](NOTICE).

Topics: Claude Code plugin, agent team, multi-agent orchestration, agentic engineering, coding agents,
requirements, code review.
