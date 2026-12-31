---
id: 05-stages/artifacts/reviews-ledger
title: "reviews/: the review ledger of one feature"
sections: ["4", "9", "14.7"]
read-when: "Creating a feature's folder, recording a wave, writing a finding, or reading why a pull request is refused."
part-of: orchestrate
---

# `<feature>/reviews/`

> **Read when:** a feature gets its folder, a wave ends, or the guard refuses. Rules:
> [`../review-rounds.md`](../review-rounds.md).

One per feature (and per single repair): `{{folder}}/work/<slug>-F<NN>/reviews/`. Create it with
`orch rounds init <slug>-F<NN> --branch <branch>`, which writes `ledger.md`. A script reads these files, so
keep the lines and their names.

```markdown
# REVIEWS <feature>
Branch: <branch>
Kind: feature
Waiver: none
```

- **Kind:** `feature`, or `repair - <reason>`.
- **Waiver:** `none`, or the user's own words that lift the review, with the date. Never yours.
- **Waves:** one file each, written only by `orch rounds record <feature> --clean | --faults <n>
  --readers "…" --not-read none`. `--clean` means green, and nothing of the unit left unread by any
  reader. A green record of a feature names security (a reader of its own or
  an angle of the code reader) and two business readers with their organizations (`P1-shop P2-school`).
  Angles that were not read again are named with `--carried "security P2"`; a fresh business reader is still
  required, and nothing is carried into the first wave. `--milestone M<NN>` records an earlier wave; it does
  not count. A fault found outside a wave: `orch rounds reset <feature> "what"`. Whether it is green is
  worked out from the files; nobody types it. In a run, `--clean` takes only readers sent for this unit
  (`AREA: <feature>/<unit>` in their brief) that no earlier wave used ([`../review-rounds.md`](../review-rounds.md)).
- **Units** (a large feature): in `ledger.md` one line each, `Unit: <name> = <path patterns>`, shared code in
  every unit that uses it. A changed file in no unit is refused. Record with `--unit <name>`; the crossing
  (two business readers and a code reader for the seams) with `--unit crossing`; a fault found across pages with
  `--unit crossing,<unit>,…`.
- **Findings:** one file each, `<date>-<name>.md`, `state: done` when mended:
  `state: open` · `kind: finding` · `scope:` · `severity:` · then `# <one line>` and what was seen. Before it is
  closed its head says `lesson: <file>` or `lesson: none, <why>`
  ([`../../01-protocol/sop-11-lessons.md`](../../01-protocol/sop-11-lessons.md)).
- **Not faults:** one file each: `kind: not-a-fault` · then `# <what, and why not>`.
- **A security finding** goes to `{{folder}}/private/findings/<feature>/` in the same shape until mended.

`orch rounds show <feature>` prints what is green and what is open; the open ones are listed in
`private/index/<feature>-reviews.md`. A feature closed with `state: done` answers no pull request.

## → NEXT

[`../review-rounds.md`](../review-rounds.md).
