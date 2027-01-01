---
id: 05-stages/study
title: "Study: a number someone will act on"
read-when: "A feature takes a domain that holds a study, before its first result; when a study command is refused."
part-of: orchestrate
---

# Study

> **Read when:** as above.

**Need:** the requirement. A study is written **before** the first result, in `<feature>/studies/<id>.md`:

```
milestone : M01
planner   : <the role that drafted this; it never passes it>
question  : <the decision it feeds>
measure   : <one primary measure>, higher | lower
bar       : value <number>  |  gain <number over the baseline>
baseline  : <a simple one, and what is used today>
seeds     : <n>
train_ids : <file, one item id per line>  | none
val_ids   : <file>  | none
test_ids  : <file>
sealed    : <path of the test data>
train     : <how an experiment run's command begins>
score     : <the one command that scores the sealed set>
budget    : <n> runs; <hours> h; <money>
stop      : <when to give up>
replaces  : <a study this one stands in for, if any>
```

Ids come from the entity or the content, never a row number.

## Do

1. `orch study register <feature> <id>`: the split may not overlap or reuse a scored test set.
2. Experiments run with the `train` command and read no sealed data. Each run counts.
3. The `score` command runs once.
4. The domain's judge reads the study and the evidence, then:
   `orch study result <feature> <id> met --value <n> --baseline-value <n> --seeds <n> --judge <role>`, or
   `not-met`, or `inconclusive`. All three are delivered answers.
5. A scoring that crashed with no number: ask the user, record `orch allow study "<their words>"`, then
   `orch study reopen <feature> <id>`, and score again.

A milestone of such a feature that needs no study says `STUDY M<NN>: N/A, <reason>` in its file.

## What holds it

The hook refuses a second scoring, a run past the budget, a command that names the sealed path, a hand edit of the
records and `met` before the judge reported; milestones and pull requests wait for a result that counts. It reads
typed commands only: a script that opens the sealed files itself is not seen. Where that matters, the user keeps
the sealed set outside the tree and scores it. Fit on training data only, fair baselines, money and stopping are
held by the judge and by you.

## → NEXT

Back to your step.
