---
id: 01-protocol/sop-10-business-brief
title: "SOP-10 — The business brief: no decision, plan, brief or build without one"
sections: ["1.5", "2", "2.5", "2.7", "3", "4", "6-8", "9", "12", "14.5"]
read-when: "Before ANY decision that changes what somebody sees, does, waits for, pays or is allowed to do; before every delegation prompt; before telling the user what you decided."
next: "sop-4-delegation-template.md"
part-of: orchestrate
---

# SOP-10 — The business brief

> **Read when:** you are about to decide, plan, delegate, build, change, keep or remove anything a person
> will notice. **Every time. In both modes. There is no `N/A` for a product decision.**

## The failure this prevents

A page is rebuilt because it exists. A field stays because the column is there. A notice goes to the most
senior person because that was the easiest query. Each is well built, tested and wrong, because nobody asked
who needs it. **The code tells you what a change costs. It never tells you what is right.**

## The template: copy it, fill every line

```
<brief>
BUSINESS BRIEF <BB-nn> — <the decision in one plain sentence>
WHO & WHEN  : <the real people by role> — <what they are doing at that moment> — <how often>
TODAY       : <how they manage now, and what it costs them: time, money, mistakes, trust>
EXAMPLE 1   : <a named kind of organization, a person, a working day, start to finish>
EXAMPLE 2   : <a very different organization: other size, trade or country>
GOES WRONG  : <a mistake, a change of mind, somebody absent, or misuse> → <what happens, how it is undone>
NEEDED?     : <what is lost if we leave it out> → keep | simplify | merge | remove | add | later
EVIDENCE    : <what shows this is so: seen in the running product, how established systems do it, a law, what the user told as a fact>
OPTIONS     : A <…> — good for <whom>, costs <whom what> · B <…> — <same>   (doing nothing is an option)
DECISION    : <the choice> — BECAUSE <the reason in terms of the people and the work above>
RUNS LIKE   : <who starts it, who continues, who is told, who is NOT disturbed, what if nobody acts>
CODE SAYS   : <what exists today and what the change costs — information only, never the reason>
PROOF       : <the person and the task that will show in the running product that it works>
DECIDED BY  : user | lead, shown to the user | OPEN — asked
</brief>
```

The `<brief>` tags stand around it in every prompt and message: the script reads what is between them and nothing else.
In a brief file they are left out.

**Short form**, for a small decision inside an area whose full brief exists (a label, an order, where a button
sits). Four lines, never fewer:

```
<brief>
BUSINESS BRIEF <BB-nn>/<n> (small, under <BB-nn>) — <the decision>
EXAMPLE  : <who, doing what, on a real day>
BECAUSE  : <why this serves them better than the alternative, which is named>
CODE SAYS: <cost only, or nothing exists>
</brief>
```

The short form is **not** allowed for: a new or removed page, step, field or setting; who may see or do
something; who is told; money; anything that cannot be undone. Those take the full form.

## A filled example

```
BUSINESS BRIEF BB-07 — Whoever sent an invoice may record that it was paid
WHO & WHEN  : the salesperson who sent it — the customer pays in cash at the counter — several times a day
TODAY       : they write a note and ask the accountant; until then the customer still gets reminders
EXAMPLE 1   : a repair shop, one owner, two mechanics: the mechanic takes 80 in cash and records it at once
EXAMPLE 2   : a wholesaler with 40 salespeople: each records their own, the accountant checks against the bank
GOES WRONG  : wrong amount typed → the accountant removes the payment; who recorded and removed it stays visible
NEEDED?     : without it, paid customers are chased and the accountant is a bottleneck → keep
EVIDENCE    : reminders went to 3 customers who had paid; two established systems let the sender record
OPTIONS     : A everybody records on any invoice — fast, mistakes on other people's work · B accountant only —
              safe, but daily work waits · C own invoices, removal by the accountant only
DECISION    : C — BECAUSE the person who took the money knows, and undoing money needs a second person
RUNS LIKE   : the salesperson records; nobody is notified; the accountant sees it in the daily list
CODE SAYS   : recording is accountant-only today; one permission and two buttons change
PROOF       : a salesperson records a payment on their own invoice, and sees no button on a colleague's
DECIDED BY  : lead, shown to the user
```

## Seven rules

1. **No brief, no decision.** Whatever a person will notice is decided with a brief, before it is dispatched,
   planned or built. **Fixing, checking, reviewing and testing what is already decided needs none**: do not write
   one for form's sake. The moment a fix turns out to change what somebody sees, does or pays, it is a decision.
2. **The examples come first.** Write them before the options. If you cannot describe a real person who
   needs it, the answer to `NEEDED?` is `remove`.
3. **Not reasons:** "it already exists", "the table has it", "the other page does it", "it is less work",
   "the framework does it so", "a competitor has it", "the user asked for it" (say what they are trying to
   get done). A `BECAUSE` that names only code is a `FAIL`.
4. **Two unlike organizations, one bad day.** A brief that fits only one trade, size or country is unfinished.
5. **It is SHOWN to the user BEFORE the act.** What you write between two tool calls may reach the user
   only as a summary, so do not rely on it: **a script shows a card of the brief** (`orch guard`, before each tool call),
   from the prompt you give an agent, from your answer to an agent, or from a brief file. The card is the title,
   `WHO & WHEN`, `EXAMPLE 1`, the `BECAUSE` and `GOES WRONG`; the other lines are the working paper. Write those
   five for that reader: plain words, one short sentence each, no file names. A brief without an example or a `BECAUSE`
   is sent back. A decision that passes none of these places (you change something yourself) goes into
   a brief file first, with the edit tool, so that it is shown too. **The reply that ends your turn** names every
   decision made in it: what, for whom, one example, because.
   **It stops nothing.** It is there to be read, not approved: no question, no pause. Only a decision the
   procedure already reserves for the user is asked.
6. **It is KEPT.** Each full brief is a file, `{{folder}}/work/briefs/<date>-<name>.md`, replaced in place when
   the decision changes ([`../05-stages/artifacts/00-overview.md`](../05-stages/artifacts/00-overview.md)). A
   rule that holds on several screens also gets its ruling in `work/decisions/`, naming the brief.
7. **It TRAVELS.** Every delegation prompt that builds or changes something carries the brief (block 3; a
   builder with none is refused by the hook, what a brief says only you hold). An agent that meets a product choice
   the brief does not settle **stops and asks**; it never settles it from the code.

**Who decides** is in [`../00-core/rules/business-authority.md`](../00-core/rules/business-authority.md): the
working day wins, and the brief is where it is proven. A decision that needs the user's word has
`DECIDED BY: OPEN`, and the brief is what you put in front of them.

**Work that decides nothing** (a fix back to what was decided, a check, a review, a test, a refactor nobody can
notice) needs no brief. An agent doing it is told in one line which decision it serves, or that nobody outside
the team can notice. If somebody could wait longer, see something else or lose something, that line is false.

## How to check a brief in ten seconds

- Cover `CODE SAYS`. Does the decision still stand? If not, the code made it.
- Read `EXAMPLE 1` to somebody in that trade. Would they say "yes, that is my day"?
- Is there a person who is *not* disturbed, and a way back from a mistake?

## → NEXT

Delegating: [`sop-4-delegation-template.md`](sop-4-delegation-template.md), block 3. Judging a return:
[`sop-6-gate-record.md`](sop-6-gate-record.md). `DECIDED BY: OPEN`: ask the user
([`../06-team/roster.md`](../06-team/roster.md), who answers what).
