# The workflow, drawn

Seven maps of one run. The steps themselves are in [`src/core`](../src/core/router.md).

| Mark | Means |
|---|---|
| Yellow, `ASK` | you are asked, or your word is needed |
| Red, `HOOK` | a hook refuses the step inside a run |
| Arrow going back | a loop |
| Dashed arrow | only in some cases |
| `§` | the step's number in the run |

[Whole run](#1-whole-run) · [Plan](#2-understanding-and-planning) · [Build](#3-build-and-batch-check) ·
[Review](#4-review-waves) · [Ship](#5-ship-and-close) · [After a reset](#6-after-a-context-reset) ·
[Asks and stops](#7-where-you-are-asked-and-where-a-step-is-stopped)

## 1. Whole run

```mermaid
flowchart TD
    begin(["/marshal + your request"]) --> py["Python check"]
    py --> plan["Understand and plan<br/>map 2"]
    plan --> branch["§5 Tree and branch"]
    branch --> build["Build one milestone<br/>map 3"]
    build -->|"milestones remain"| build
    build -->|"last one committed"| review["Review until green<br/>map 4"]
    review --> ship["Pull request, merge, close<br/>map 5"]
    ship -->|"more features"| branch
    ship -->|"board clear"| report(["§15 Final report"])
    later["New or changed request, any time"] -.->|"back to §1.5"| plan
```

## 2. Understanding and planning

```mermaid
flowchart TD
    ground["§0 Ground: project facts,<br/>product document"] --> coord["§0.5 Other sessions"]
    coord --> explore["§1 Explore code and data"]
    explore --> bcase["§1.5 Business case"]
    bcase --> gate1{"Report holds up?"}
    gate1 -->|"no: send again"| bcase
    gate1 -->|"yes"| interview["ASK §2: open decisions, run mode"]
    interview -->|"requirement changed"| bcase
    interview --> extra["§2.5 What else should exist"]
    extra --> prd["§2.7 Numbered requirements,<br/>role flow"]
    extra -.->|"money, limits, rights over time"| sim["Simulate the plan"]
    sim -.->|"holes mended"| prd
    prd -->|"gap"| prd
    prd --> cut["§3 Phases, milestones, slices"]
    cut -->|"a requirement unowned"| cut
    cut --> board["§4 Run files, task list"]
    board --> branch["§5 Tree and branch"]
    ground -.->|"no product document"| setup["ASK: run setup? once"]
    extra -.->|"change of business direction"| turn["ASK: direction"]

    classDef ask fill:#ffe08a,stroke:#8a6d00,color:#000
    class interview,setup,turn ask
```

## 3. Build and batch check

One batch is one milestone, or the two that are open.

```mermaid
flowchart TD
    base["Foundation first: migration,<br/>contract, applied and tested"] --> write["§6-8 Builders: database, seed,<br/>server, screens. Tests first"]
    write --> handin["§8.5 Lead reads each hand-in"]
    handin -->|"gap: send back,<br/>or next builder"| write
    handin -->|"all slices in"| check["Build, types, lint,<br/>tests: once"]
    check -->|"red"| mendc["Mend by cause"]
    mendc -->|"rerun only the red"| check
    check -->|"green"| walk["§9 Walk the running app:<br/>every surface, role, state"]
    walk -->|"findings"| mendw["Mend, add regression test"]
    mendw -->|"look again where<br/>code cannot prove"| walk
    walk -->|"pass"| closeb{{"HOOK: no tick<br/>without its record"}}
    closeb --> data{"Data access changed?"}
    data -->|"yes"| scale["§9.5 Scale ladder"]
    scale -->|"not flat yet: next size"| scale
    scale -->|"fails: new slice"| write
    scale --> clean["§10 Cleanup, stale documents"]
    data -->|"no"| clean
    clean --> tests["§11 Targeted tests"]
    tests -->|"red: mend, rerun"| tests
    tests --> accept["§12 Acceptance gate"]
    accept -->|"anything red"| write
    accept --> commit["§14 Commit the milestone"]
    commit --> reground["§14.5 Reground: read the code,<br/>cut the rest of the plan anew"]
    reground -->|"next milestone"| base
    reground -->|"last one"| ship(["§14.7 Ship: maps 4 and 5"])
    reground -.->|"requirement moved"| bcase(["§1.5 Business case"])

    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    class closeb hook
```

## 4. Review waves

```mermaid
flowchart TD
    units["Cut the feature into units,<br/>mend shared code first"] --> wave["Fresh readers per unit: 1 code,<br/>2 business, security where sensitive"]
    wave --> verify["Lead checks each finding,<br/>records the wave"]
    verify --> faults{"Faults?"}
    faults -->|"yes"| third{"Same part,<br/>third wave?"}
    third -->|"no"| mend["Mend all together"]
    third -->|"yes"| rethink["Think it anew: brief, plan,<br/>rebuild, tell you"]
    mend -->|"new readers, not told<br/>what was found"| wave
    rethink --> wave
    faults -->|"no"| green["Units green"]
    green --> many{"More than one unit?"}
    many -->|"yes"| cross["Crossing: whole days across units,<br/>2 business + 1 experience reader"]
    cross -->|"fault: reopen<br/>only those units"| wave
    cross -->|"clean"| done["Feature green"]
    many -->|"no"| done
    done -.->|"later code change"| wave
    done --> pr{{"HOOK: no pull request or merge<br/>without a green wave"}}
    units -.->|"only in your words"| waive["ASK: waive the review"]

    classDef ask fill:#ffe08a,stroke:#8a6d00,color:#000
    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    class waive ask
    class pr hook
```

## 5. Ship and close

```mermaid
flowchart TD
    all["§14.7 All milestones committed,<br/>each walked"] --> whole["Integrated walk, end to end"]
    whole -->|"fault: build it (map 3)"| all
    whole --> wave["Review wave green (map 4)"]
    wave --> audit["Standing audit, documents"]
    audit --> sync["§12.5 Sync with base, check again"]
    sync --> push["§13 Push, open pull request"]
    push --> ci{"Pipeline checks?"}
    ci -->|"red: mend, push"| push
    ci -->|"green"| prr["Pull request reviewer"]
    prr --> decide{"§14 Lead decides"}
    decide -->|"red or doubt: mend, push,<br/>review again"| prr
    decide -->|"green"| fresh["Freshness and merge order"]
    fresh --> word{{"HOOK + ASK: merge needs a<br/>person's approval or your word"}}
    word --> merge["Merge; release as the<br/>repository does"]
    merge --> close["Close out: tree, branches, lock,<br/>skills, lessons"]
    close --> more{"What is left?"}
    more -->|"more features"| branch(["§5 Tree and branch"])
    more -->|"nothing"| sweep["Session sweep"]
    sweep --> report(["§15 Final report"])

    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    class word hook
```

## 6. After a context reset

Compaction, restart, handoff or a break.

```mermaid
flowchart TD
    reset(["Context lost"]) --> router["Read the router again"]
    reset -.->|"after a compaction"| held{{"HOOK: no agent, commit or write<br/>outside run files until re-read"}}
    router --> state["Read the run's files:<br/>board, plan, open milestones"]
    state --> fix["Reconcile half-done work"]
    fix --> tasks["Rebuild the task list"]
    tasks --> peers["Rejoin other sessions,<br/>fetch the base"]
    peers --> left["Find what was left behind:<br/>lock, servers, unchecked batch"]
    left --> say["Say where the work stands"]
    say --> where{"Where was it?"}
    where -->|"a step"| step(["Step on the NOW line"])
    where -->|"mid review"| review(["Review waves, map 4"])
    where -->|"nothing left"| done(["Close out"])

    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    class held hook
```

## 7. Where you are asked, and where a step is stopped

```mermaid
flowchart LR
    s1["Understand"] --> s2["Plan"] --> s3["Build"] --> s4["Check"] --> s5["Review"] --> s6["Ship"]
    s6 -->|"next feature"| s3

    s1 -.- a1["ASK: setup, project kind"]
    s1 -.- a2["ASK: open decisions, run mode"]
    s1 -.- a6["ASK: abandoned work of another session"]
    s3 -.- a3["ASK: a block only you can clear"]
    s5 -.- a4["ASK: waive a review"]
    s6 -.- a5["ASK: merge, release, deploy, spend,<br/>delete data, message outsiders"]

    s2 -.- h1{{"HOOK: step file not read"}}
    s3 -.- h2{{"HOOK: builder without a brief,<br/>too many agents"}}
    s3 -.- h3{{"HOOK: agent changes git,<br/>script rewrites files"}}
    s4 -.- h4{{"HOOK: tick without record,<br/>page not looked at"}}
    s4 -.- h7{{"HOOK: stopping with work open"}}
    s5 -.- h5{{"HOOK: no green review wave"}}
    s6 -.- h6{{"HOOK: push to main, publish, deploy,<br/>unapproved merge"}}

    classDef ask fill:#ffe08a,stroke:#8a6d00,color:#000
    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    class a1,a2,a3,a4,a5,a6 ask
    class h1,h2,h3,h4,h5,h6,h7 hook
```
