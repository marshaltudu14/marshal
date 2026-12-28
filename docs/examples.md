# Setup: two worked examples

Invented products, people and numbers.

# 1. A dance school's booking website, from an empty folder

> `/marshal I want a booking website for our dance school`
>
> There is nothing here yet and no project facts. A short setup first gives the work a strong base: a few
> questions, then drafts you confirm. Shall we?
> **Yes.**

**1.** What is this for? *Suggested: parents book a class without phoning.*
> Yes, and stop double booking.

**2.** Who uses it, and what do they do on an ordinary day? *Suggested: parents book on their phones; the desk
checks who is coming.*
> Parents book. The teacher looks at the list on her phone before class. I set up the term.

**3.** What must it never do? *Suggested: book more children than a class holds.*
> That. And never show one family another family's children.

**4.** What do you sell? *Suggested: term fees, paid at the desk for now.*
> Term fees and trial classes. Online payment later, maybe.

**5.** What has to work first? *Suggested: a parent sees the week and books a free place.*
> Yes.

**6.** Which kind of project: a web app or a mobile app? *Suggested: web app, mostly used on phones.*
> Web.

**7.** Do parents need an account? *Suggested: yes, so they can cancel.*
> I don't know yet.

### project.md

```markdown
---
kinds: [web-app]
---
# Project facts
## Documents
- Product document: docs/product.md [told]
## Branches and release
Base branch: main [assumed]
Release branches: main [assumed]
Release commands: [unknown]
## Commands
- Changed tests: set with the first code [unknown]
## Roles and sign-in for checking
- Parent, teacher, owner, a visitor who is not signed in [assumed]
## Data
- Children's names: show only to their family and staff [assumed]
## What setup read
- Read: nothing, the folder was empty [fact: folder]
```

### product.md

```markdown
# Product
## What it is for
- Parents book dance classes without phoning; no class is double booked. [told]
## Who it is for
- Parents of pupils, the teacher, the owner. [told]
## What they do on a working day
- A parent looks at the week on a phone and books a place for a child. [told]
- The teacher opens today's list on a phone. [told]
- The owner sets up the term's classes and how many fit. [told]
## What it must not do
- Never book more children than a class holds, even when two parents press at once. [told]
- Never show one family another family's children. [told]
## What is sold
- Term fees and trial classes. Online payment may come later. [told]
## Still unknown
- Whether parents need an account. [unknown]
- What happens when a class is full. [unknown]
- How late a parent may cancel. [unknown]
```

### features.md

```markdown
# Features, in order
| # | Feature | Who gains what | State |
|---|---|---|---|
| 1 | Owner adds classes with time and places | The week is right in one spot [assumed] | not started |
| 2 | Parent sees the week and books | No phone call, no double booking [told] | not started |
| 3 | Teacher sees today's list | Knows who is coming [told] | not started |
| 4 | Parent cancels | The place is free again [assumed] | not started |
## Not now
- Online payment. [told]
```

### standards.md

```markdown
# Standards
## Stack
- Not chosen; proposed at the first run with its reason and monthly cost. [unknown]
## Look and words
- Made for a phone first; words a parent understands. [assumed]
- Every page is designed for a wide screen and for a small screen. [assumed]
- Every list and form has an empty, loading, error and no-permission state. [assumed]
- Every control works with a keyboard, and text has enough contrast. [assumed]
## Tests
- A change in behavior comes with a test. [assumed]
- The last place cannot be booked twice. [assumed]
## Never
- Trust the screen alone: the server checks who may do what. [assumed]
```

### glossary.md

```markdown
# Glossary
| Word the users use | Meaning | Do not call it |
|---|---|---|
| Class | A lesson at a set time each week [assumed] | session, event |
| Place | Room for one child in a class [told] | slot, seat |
| Term | The weeks a fee covers [assumed] | semester |
| Trial class | One class before joining [told] | demo |
```

> It is for parents to book classes; a class never goes over its number; families never see each other. First
> you add classes, then booking. I assumed classes repeat weekly and children's names are restricted. Unknown:
> accounts, full classes, how late to cancel. Confirm, change, or stop?
> **Weekly, yes. They can cancel up to the day before.**

Those lines become `[told]`; only they are shown again. After "confirm" the files move into place, the folder
gets a git repository if you agree, and work starts on the first request.

# 2. An existing mobile app with a poor readme

A plant nursery's app for its delivery drivers. The readme says "Driver app" and "npm start". There is a
`package.json` with `react-native`, `android/`, `ios/`, 310 source files, an `.env`, `docs/api-notes.md`, and
two years of changes.

> `/marshal drivers lose delivery marks when there is no signal`
>
> There are no project facts yet. Setup takes a few minutes and then I work on this. Shall we?
> **Go on.**
>
> This is a mobile app for delivery drivers. I read 31 files (210 KB): readme, manifests, the screen list, the
> API notes, samples of the busiest folders. I did not read most screens or tests, and did not open `.env`.
> The readme says `npm start`; the project also has `start:staging`.

Kind and phones are in the files, so they are not asked.

**1.** What is this for? *Suggested: drivers see today's deliveries and mark each done with a photo.*
> Yes. The route is planned elsewhere.

**2.** What does a driver do on an ordinary day? *Suggested: opens the list, drives, takes a photo at each door.*
> Yes, often with no signal.

**3.** What must it never do? *Suggested: lose a delivery marked done.*
> Exactly. That happened once.

**4.** What do you sell? *Suggested: nothing; it is for your own drivers.*
> Right.

**5.** What has to work first? *Suggested: marks made with no signal are sent later, and the driver sees what waits.*
> Yes. Then "nobody home".

### project.md

```markdown
---
kinds: [mobile-app]
---
# Project facts
## Documents
- Product document: docs/product.md [assumed]
- Also read: docs/api-notes.md [fact: docs/api-notes.md]
## Branches and release
Base branch: main [fact: history]
Release branches: main [assumed]
Release commands: [unknown]
## Commands
- Changed tests: npm test -- <file> [fact: package.json]
- Type check, lint: npm run typecheck, npm run lint [fact: package.json]
## Running it
- npm run start:staging [fact: package.json]; the readme says npm start [unknown]
## Roles and sign-in for checking
- A driver, and a driver of another route [assumed]
## Data
- The server is outside this project [assumed]
## What setup read
- Read: 31 files as listed above
- Not read: most screens and tests, secret files
```

### product.md

```markdown
# Product
## What it is for
- Drivers see today's deliveries and mark each done with a photo. [told]
## Who it is for
- The nursery's delivery drivers. [told]
## What they do on a working day
- Open the list, drive, photograph each delivery, often with no signal. [told]
## What it must not do
- Never lose a delivery marked done. [told]
- Never show a driver another route's customers. [assumed]
## What is sold
- Nothing; internal tool. [told]
## Still unknown
- What happens when nobody is home. [unknown]
- How long photos are kept. [unknown]
```

### features.md

```markdown
# Features, in order
| # | Feature | Who gains what | State |
|---|---|---|---|
| 1 | Marks made with no signal are sent later and shown as waiting | Drivers trust the app [told] | not started |
| 2 | "Nobody home" with a reason | The office rebooks the same day [assumed] | not started |
## Not now
- Route planning. [told]
```

### standards.md

```markdown
# Standards
## Stack
- React Native with TypeScript. [fact: package.json]
## Look and words
- Keep the look of the screens that exist. [assumed]
- Screens follow the phone's own habits. [assumed]
- Every screen has an empty, loading, error, no-connection and no-permission state. [assumed]
- A permission is asked only when needed. [assumed]
## Tests
- A change in behavior comes with a test. [assumed]
## Never
- Lose what a person typed or marked when the connection drops. [told]
- Break drivers who have an older app version. [assumed]
```

### glossary.md

```markdown
# Glossary
| Word the users use | Meaning | Do not call it |
|---|---|---|
| Delivery | One address on today's list [fact: screens] | order, job, stop |
| Done | Handed over, with a photo [told] | completed |
| Waiting to send | Done, not yet at the office [assumed] | pending sync |
```

> For drivers, internal. I assumed drivers must not see other routes and older app versions keep working.
> Unknown: "nobody home", how long photos stay. Your readme is unchanged; `.marshal/proposals/README.md`
> suggests one with the right start command. Confirm, change, or stop?
> **Confirm.**
>
> Now your request: drivers lose delivery marks when there is no signal.
