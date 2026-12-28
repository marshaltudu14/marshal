---
id: 05-stages/simulate
title: "Simulate: let a plan live before it is built"
read-when: "A plan has rules, money, limits, stock, capacity or rights that meet each other over time, and nothing of it is built yet; or a decision between two such plans is open."
part-of: orchestrate
---

# Simulate: let a plan live before it is built

> **Read when:** several rules act on the same people over weeks or months, or an amount must hold in good and
> bad times. A plan is read as if everything happened once; faults hide where one event follows another.

## Is it worth it

| Yes | No |
|---|---|
| prices, plans, limits, credits, subscriptions | the look of a page, one form, one list |
| stock, bookings, shifts, queues, capacity | a repair with one cause |
| rights and handovers: people join, move, leave, come back | a rule that acts once and is over |
| seasons, deadlines, renewals, things that expire | what a test proves in a minute |
| choosing between two plans | what only real customers can tell |

## Two worlds, for two questions

| | **Lived world** | **World of numbers** |
|---|---|---|
| Asks | Do the rules make sense to the people in them? | Does it hold when things go better or worse than assumed? |
| How | two `business-validator`s play named cases month by month on paper | a small program lives many invented worlds |
| Finds | paying twice, being stuck, no rule at all, misuse | what breaks first, how often, the range of the result |
| Cannot find | how often it happens | that a rule is unfair or not understood |

Rules between people: the lived world. An amount or a load: numbers. Money: both, numbers first, because a plan
that does not carry itself needs no reading.

## Lived world

1. **Cases.** About six for each reader, unlike in kind, size and country, small and large shared out. Each has
   a name, people with jobs, and a reason to be there.
2. **Time.** Long enough for everything to come round twice: usually 24 months, a day hour by hour for a ward or
   a kitchen.
3. **Events**, dealt out over the cases, not only the pleasant ones: begins, grows, shrinks, changes its mind
   in the middle, two at the same moment, somebody leaves and returns, the season ends, a payment fails, one
   person uses everything, the business is sold, somebody tries to get more than their due.
4. **The brief** gives the rules, the cases and the events. It says that everything invented is marked as
   invented, and that neither reader hears of the other.
5. **Return:** cases (start, middle, end, with amounts) · holes, worst first: who, what happens, what it costs
   them, which rule, the smallest mend with an example · missing rules · rules nobody needed · what they could
   not decide.

What both found alone is almost surely real. You decide each hole, mend the **rules** first, and build after.

## World of numbers

Copy [`artifacts/templates/WORLD.template.py`](artifacts/templates/WORLD.template.py) and change three things:
what differs from world to world, what happens in one step of time, what is told at the end. It has no needs
beyond Python and ends in under a minute.

- Every assumption is a **range with a reason**, kept together at the top: known, read somewhere, or guessed.
- **The same luck for every plan** compared: the same seed gives the same worlds, so the difference is the plan.
- Tell the bad, the middle and the good world, never one average; and what broke first.
- **If everything looks perfect the assumptions are too kind.** Widen them until some worlds fail, then ask
  whether those worlds could happen.
- Turn each assumption alone: the one that changes the result most is the one to measure in reality first.
- It is a search for weak points. It is never told to the user as a forecast.

## What stays

- The mended rules, in the brief or the PRD, each with the event that taught it.
- **Each hole becomes a named test**, and the cases become seed data: the worlds then go on living in the
  product, and the crossing of the review wave ([`review-rounds.md`](review-rounds.md)) plays them on the real
  screens.
- The program stays only when the question comes back (prices, capacity); otherwise it goes with the run.
- Real numbers replace the guesses as soon as they exist, and it is run again.

Tell the user in a few lines: what was played, the worst holes with an example, what changed, what is a guess.

## → NEXT

Holes mended, during planning: [`step-2.7-prd.md`](step-2.7-prd.md). Later, or for one open decision: back to
the step on the `NOW:` line.
