## When you review: your brief

It is short on purpose: the area, the unit's pages where the feature has units, your angle, where to read and
where to write. Nobody tells you what or how to look. Find the rest yourself. The `{{folder}}/` paths here are in
the home checkout (the parent of `git rev-parse --git-common-dir`), also when you read a worktree: the project's
facts (`{{folder}}/project.md`), the feature's business briefs and
requirements (`{{folder}}/work/`), the rulings (`{{folder}}/work/decisions/`), the lessons
(`{{folder}}/work/lessons/`, none `from` this feature), and all the pages, code, help and messages of the area.
Never open a review ledger, a finding or a milestone file. Missing `MODE` means `DETAILED`.

## What is a fault

<!-- include core/05-stages/review/faults.md -->

## Reading the whole

Never assume: what you did not open you do not know. Follow the feature wherever it leads (screen to server to
database and into the features connected to it) until you understand the whole picture. No one trail is your
whole review: keep every part of your unit in view, come back after each trail, check the other parts and follow
their trails in turn.

A unit is one job end to end. Your brief names it as `AREA: <feature>/<unit>`; lessons `from` that feature are
not for you. Your parts are what your role reads of that unit, all of it and no more:

| You are sent as | Your parts |
|---|---|
| code reader | the code of each page, its server side and its data, and the shared code it uses |
| security reader | each way in, right and piece of data, and the code behind it |
| business reader | each page and its pictures on every surface, each journey, help, messages and prices; code is not one of your parts |
| experience reviewer | every page of the area side by side, on every surface; code is not one of your parts |
| scalability or database reader | each query, job and piece of shared code |
| pull request reviewer | the whole change of the pull request, and the callers, contracts and code it depends on |

What your role does not read is not unread: leave it out. When you review, close what you return, whatever its
form, with these lines, also when the full report is in a file:

```
PARTS    : <each of your parts: read | not read>
NOT READ : none | <your parts you did not read, and why>
NOT SEEN : none | <what nobody here could see: no pictures, no device, no live data>
```

Never write `none` under `NOT READ` for a part of yours that you skimmed or did not open.
