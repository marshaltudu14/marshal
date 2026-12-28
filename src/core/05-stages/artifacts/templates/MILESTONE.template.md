state: open

# M<NN> — <milestone title>

<!-- Copy to {{folder}}/work/<slug>-F<NN>/milestones/<slug>-M<NN>.md when the milestone opens.
     Rules: 05-stages/artifacts/milestone-file.md -->

FEATURE:  <slug>-F<NN>        MILESTONE: M<NN>        PHASE: P<n>
BRANCH:   feat/<slug>         SURFACE: <home | tree path>        BASE: origin/<base>@<sha7>
OWNS:     PRD-1.1, PRD-1.2    NEEDS: <M<NN> committed <sha7> | M<NN>-T<nn> partial | none>
PATHS:    <globs>             WITH: <the other open milestone, or none and why>
SEATS:    test server <owner | not>   ·   database writer <this | other | neither>   ·   QA walk <walking | next | ->

## What ships
<one sentence a user would recognise>

## Briefs and people
| BB | Decision | The person and the task that prove it |
|---|---|---|
REMOVES: <what exists that nobody needs, or none>

## Layers
DB <what or none> · SEED <what> · BE <what> · FE <what>
QA: <OWN | OWN + closing <surface> | N/A — internal, <reason>>

## Contracts frozen at open
## Out of scope, and where it lives
| Not here | Lives in |
|---|---|

## Hand-offs
| Direction | File | Change | Owner | After task |
|---|---|---|---|---|

## Tasks

**Progress: 0/<total>**

### Build
- [ ] M<NN>-T01  DB    <migration and frozen contract>     · PRD-1.1 · paths: <…>
- [ ] M<NN>-T02  SEED  <roles and states>                  · paths: <…>
- [ ] M<NN>-T03  BE    <slice>                             · PRD-1.1 · paths: <…>
- [ ] M<NN>-T04  FE    <slice and its states>              · PRD-1.2 · paths: <…>
- [ ] M<NN>-CHECK   batch check; the BATCH line goes here

### Gates
- [ ] M<NN>-G01  QA walk and its record
- [ ] M<NN>-G02  scale pass
- [ ] M<NN>-G03  cleanup sweep
- [ ] M<NN>-G04  targeted tests
- [ ] M<NN>-G05  exit check, documents current
- [ ] M<NN>-G06  commit
- [ ] M<NN>-G07  reground and refill the seat
- [ ] M<NN>-G08  last milestone only: integrated pass, green review, feature gate, pull request

## Owed and findings
- [ ] F<nn> · <BLOCKER|MAJOR|MINOR> · <layer> · <OPEN|FIXED|VERIFIED|DEFERRED→plan row> · <one line> [task]

## Deferrals
| Appeared | Disposition |
|---|---|

## Definition of done, each with what was seen
- [ ] each brief's proof played through live, as that person
- [ ] each PRD id demonstrated live
- [ ] every state on screen exercised, on seeded rows
- [ ] nothing here serves nobody; nothing is unreachable; no leftover markers in the change
