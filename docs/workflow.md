# The workflow, drawn

The team and seven maps of one run. The steps themselves are in [`src/core`](../src/core/router.md).

| Mark | Means |
|---|---|
| Blue | an agent does it; the node carries its name |
| Unmarked step | the lead does it |
| Yellow, `ASK` | you are asked, or your word is needed |
| Red, `HOOK` | a hook refuses the step inside a run |
| Arrow going back | a loop |
| Dashed arrow | only in some cases |
| Nodes side by side | can work at the same time |
| `§` | the step's number in the run |

[Team](#the-team) · [Whole run](#1-whole-run) · [Plan](#2-understanding-and-planning) ·
[Build](#3-build-and-batch-check) · [Review](#4-review-waves) · [Ship](#5-ship-and-close) ·
[After a reset](#6-after-a-context-reset) · [Asks and stops](#7-where-you-are-asked-and-where-a-step-is-stopped)

## The team

The lead sends every agent and checks every report: an arrow between agents is work passed on through the lead.

```mermaid
flowchart TD
    you(["You"]) <--> lead["The lead<br/>decides, delegates, checks, gates"]
    lead -->|"a brief to each,<br/>a report back"| planner

    subgraph s1["Plan"]
        planner["business-planner"]
        flows["ux-flow-architect"]
    end

    subgraph s2["Architect and design"]
        contracts["architect-tech-lead"]
        schema["database-migration-architect"]
        screens["ui-architect"]
        style1["design-director"]
    end

    subgraph s3["Build, side by side"]
        server["backend-implementer"]
        client["frontend-builder"]
        tests["test-engineer"]
    end

    subgraph s4["Walk and clean up"]
        qa["qa-technical-validator"]
        dead["dead-code-cleaner"]
        refactor["refactor-optimizer"]
    end

    subgraph s5["Review wave, side by side"]
        breview["backend-reviewer"]
        freview["frontend-reviewer"]
        secure["security-auditor"]
        bv1["business-validator 1"]
        bv2["business-validator 2"]
    end

    ux["ux-reviewer"]
    prr["pr-reviewer"]

    planner --> flows
    planner --> contracts
    contracts --> schema
    flows --> screens
    screens --> style1
    schema --> server
    contracts --> server
    contracts --> client
    style1 --> client
    tests -.->|"failing tests first"| server
    tests -.-> client
    server --> qa
    client --> qa
    qa --> dead
    qa --> refactor
    dead --> breview
    dead --> freview
    refactor --> secure
    refactor --> bv1
    refactor --> bv2
    breview -->|"fault: back to the builders"| server
    freview -->|"fault"| client
    bv1 --> ux
    bv2 --> ux
    ux --> prr

    classDef agent fill:#b9d7ff,stroke:#1f4e8c,color:#000
    class planner,flows,contracts,schema,screens,style1,server,client,tests,qa,dead,refactor,breview,freview,secure,bv1,bv2,ux,prr agent
```

## 1. Whole run

```mermaid
flowchart TD
    begin(["/marshal + your request"]) --> py["Python check"]
    py --> plan["Understand and plan, map 2<br/>business-planner, architects, designers"]
    plan --> branch["§5 Tree and branch"]
    branch --> build["Build one milestone, map 3<br/>builders, tester, cleanup"]
    build -->|"milestones remain"| build
    build -->|"last one committed"| review["Review until green, map 4<br/>fresh readers"]
    review --> ship["Pull request, merge, close, map 5<br/>pr-reviewer"]
    ship -->|"more features"| branch
    ship -->|"board clear"| report(["§15 Final report"])
    later["New or changed request, any time"] -.->|"back to §1.5"| plan

    classDef agent fill:#b9d7ff,stroke:#1f4e8c,color:#000
    class plan,build,review,ship agent
```

## 2. Understanding and planning

```mermaid
flowchart TD
    ground["§0 Ground: project facts,<br/>product document"] --> coord["§0.5 Other sessions"]
    coord --> explore["§1 Explore code and data"]
    explore --> bcase["§1.5 Business case<br/>business-planner"]
    bcase --> gate1{"Report holds up?"}
    gate1 -->|"no: send again"| bcase
    gate1 -->|"yes"| interview["ASK §2: open decisions, run mode"]
    interview -->|"requirement changed"| bcase
    interview --> extra["§2.5 What else should exist<br/>business-planner, one per area"]
    extra -.->|"money, limits, rights over time"| sim["Simulate the plan<br/>two business-validator"]
    sim -.->|"holes mended"| joined

    extra --> req1["§2.7 Requirements<br/>business-planner"]
    extra --> req2["§2.7 Flows and states<br/>ux-flow-architect"]
    extra --> req3["§2.7 What shapes a contract<br/>architect-tech-lead"]
    req1 --> joined["Lead reconciles: numbered<br/>requirements, role flow"]
    req2 --> joined
    req3 --> joined
    joined -->|"gap"| joined

    joined --> cut["§3 Phases, milestones, slices"]
    cut -->|"a requirement unowned"| cut
    cut -.->|"existing flows touched:<br/>audit first"| audit["qa-technical-validator<br/>security-auditor"]
    cut --> p1["architect-tech-lead<br/>contracts, modules"]
    cut --> p2["database-migration-architect<br/>schema"]
    cut --> p3["ux-flow-architect<br/>journeys"]
    p3 --> p4["ui-architect<br/>screens"]
    p4 --> p5["design-director<br/>look"]
    p1 --> board["§4 Run files, task list"]
    p2 --> board
    p5 --> board
    board --> branch["§5 Tree and branch"]
    ground -.->|"no product document"| setup["ASK: run setup? once"]
    extra -.->|"change of business direction"| turn["ASK: direction"]

    classDef ask fill:#ffe08a,stroke:#8a6d00,color:#000
    classDef agent fill:#b9d7ff,stroke:#1f4e8c,color:#000
    class interview,setup,turn ask
    class bcase,extra,sim,req1,req2,req3,audit,p1,p2,p3,p4,p5 agent
```

## 3. Build and batch check

One batch is one milestone, or the two that are open.

```mermaid
flowchart TD
    design["§6 Schema design<br/>database-migration-architect"] --> base["Foundation first: migration, contract<br/>backend-implementer"]
    base --> apply["Lead applies and tests it"]
    apply --> server["§6.5-7 Seed and server<br/>backend-implementer"]
    apply --> client["§8 Screens<br/>frontend-builder"]
    apply -.-> tester["Tests across layers<br/>test-engineer"]
    server --> handin["§8.5 Lead reads each hand-in"]
    client --> handin
    tester --> handin
    handin -->|"gap: send back,<br/>or next builder"| server
    handin -->|"gap or next"| client
    handin -->|"all slices in"| check["Build, types, lint,<br/>tests: once"]
    check -->|"red"| mendc["Mend by cause: lead,<br/>or the slice's author"]
    mendc -->|"rerun only the red"| check
    check -->|"green"| walk["§9 Walk every surface, role, state<br/>qa-technical-validator, or the lead"]
    walk -->|"findings"| mendw["Mend, add regression test<br/>builder or test-engineer"]
    mendw -->|"look again where<br/>code cannot prove"| walk
    walk -->|"pass"| closeb{{"HOOK: no tick<br/>without its record"}}
    closeb --> access{"Data access changed?"}
    access -->|"yes"| scale["§9.5 Scale ladder"]
    scale -->|"not flat yet: next size"| scale
    scale -->|"fails: new slice"| design
    scale --> dead["§10 Delete what nothing reaches<br/>dead-code-cleaner"]
    scale --> refactor["§10 When due: improve live code<br/>refactor-optimizer"]
    access -->|"no"| dead
    access -->|"no"| refactor
    dead --> targeted["§11 Targeted tests"]
    refactor --> targeted
    targeted -->|"red: mend, rerun"| targeted
    targeted --> accept["§12 Acceptance gate"]
    accept -->|"anything red"| server
    accept --> commit["§14 Commit the milestone"]
    commit --> reground["§14.5 Reground: read the code,<br/>cut the rest of the plan anew"]
    reground -->|"next milestone"| design
    reground -->|"last one"| ship(["§14.7 Ship: maps 4 and 5"])
    reground -.->|"requirement moved"| bcase(["§1.5 Business case"])

    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    classDef agent fill:#b9d7ff,stroke:#1f4e8c,color:#000
    class closeb hook
    class design,base,server,client,tester,walk,mendw,dead,refactor agent
```

## 4. Review waves

```mermaid
flowchart TD
    units["Cut the feature into units,<br/>mend shared code first"] --> code["One code reader<br/>backend-reviewer, or frontend-reviewer<br/>for mostly screens"]
    units --> bv1["business-validator 1"]
    units --> bv2["business-validator 2"]
    units -.->|"sensitive unit"| secure["security-auditor"]
    code --> verify["Lead checks each finding,<br/>records the wave"]
    bv1 --> verify
    bv2 --> verify
    secure --> verify
    verify --> faults{"Faults?"}
    faults -->|"yes"| third{"Same part,<br/>third wave?"}
    third -->|"no"| mend["Mend all together<br/>backend-implementer, frontend-builder"]
    third -->|"yes"| rethink["Think it anew: brief, plan,<br/>rebuild, tell you"]
    mend -->|"new readers, not told<br/>what was found"| units
    rethink --> units
    faults -->|"no"| green["Units green"]
    green --> many{"More than one unit?"}
    many -->|"yes"| days["Crossing: whole days<br/>two business-validator"]
    many -->|"yes"| oneui["Crossing: one look and language<br/>ux-reviewer"]
    days -->|"fault: reopen<br/>only those units"| units
    oneui -->|"fault"| units
    days -->|"clean"| done["Feature green"]
    oneui -->|"clean"| done
    many -->|"no"| done
    done -.->|"later code change"| units
    done --> pr{{"HOOK: no pull request or merge<br/>without a green wave"}}
    units -.->|"only in your words"| waive["ASK: waive the review"]

    classDef ask fill:#ffe08a,stroke:#8a6d00,color:#000
    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    classDef agent fill:#b9d7ff,stroke:#1f4e8c,color:#000
    class waive ask
    class pr hook
    class code,bv1,bv2,secure,mend,days,oneui agent
```

## 5. Ship and close

```mermaid
flowchart TD
    all["§14.7 All milestones committed,<br/>each walked"] --> whole["Integrated walk, end to end<br/>qa-technical-validator, or the lead"]
    whole -->|"fault: build it (map 3)"| all
    whole --> wave["Review wave green (map 4)<br/>fresh readers"]
    wave --> audit["Standing audit, documents"]
    audit --> sync["§12.5 Sync with base, check again"]
    sync --> push["§13 Push, open pull request"]
    push --> ci{"Pipeline checks?"}
    ci -->|"red: mend, push"| push
    ci -->|"green"| prr["Read the whole change<br/>pr-reviewer"]
    prr --> decide{"§14 Lead decides"}
    decide -->|"red or doubt"| fix["Mend in small slices, push<br/>builders"]
    fix -->|"review again"| prr
    decide -->|"green"| fresh["Freshness and merge order"]
    fresh --> word{{"HOOK + ASK: merge needs a<br/>person's approval or your word"}}
    word --> merge["Merge; release as the<br/>repository does"]
    merge --> close["Close out: tree, branches, lock,<br/>skills, lessons"]
    close --> more{"What is left?"}
    more -->|"more features"| branch(["§5 Tree and branch"])
    more -->|"nothing"| sweep["Session sweep"]
    sweep --> report(["§15 Final report"])

    classDef hook fill:#ffb4b4,stroke:#9b1c1c,color:#000
    classDef agent fill:#b9d7ff,stroke:#1f4e8c,color:#000
    class word hook
    class whole,wave,prr,fix agent
```

## 6. After a context reset

Compaction, restart, handoff or a break. The lead does all of it.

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
