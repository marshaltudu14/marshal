---
id: 00-core/rules/craft-and-code
title: "Rules: dead code, skills, design and craft"
sections: ["3", "6-8", "10"]
read-when: "Sending build or design work, judging a diff, or deciding whether something superseded may stay."
part-of: orchestrate
---

# Rules: craft

> **Read when:** before build or design work, and when judging it.

## Dead code is deleted, never deprecated

What is no longer reached goes in the same feature, with its tests, fixtures, mocks, exports, imports, types,
styles and now-pointless conditions. Not commented out, marked, renamed `old`, moved to an archive folder or
left behind a false flag: the next agent reads it, believes it and wires it up. Survivors: what is proven
reached; migrations, database objects, generated files and deliberate copies; what cannot be proven dead,
reported as such.

## Skills and specialists

Read the skills list at the start; before each step use the skill that covers it, and make every agent do the
same. Each discipline a feature needs gets its specialist. **Planning comes before building**: experience,
structure, design system, contract and schema, as the mode says ([`../../04-modes/README.md`](../../04-modes/README.md)).

## Design

- Design and screen building are different agents. The builder implements the design system exactly.
- Where the project facts name a design skill, all design and screen work runs through it; the project's own
  design rules win where stricter.
- **A new screen is specified before it is built**: layout, the one main action, order, density, words,
  empty, loading, error and denied states, motion, shared parts reused. A screen that works but looks basic
  fails the look.
- **Every surface of the project's kinds is designed for itself**, where it has them: a wide screen in a
  browser; a small one, planned for touch and width; a phone app, with the phone system's own navigation, sheets, pickers, gestures, keyboard,
  safe areas and text size, following each system's design guidelines and never a copy of the web page. What
  a person can do, the rights, the words and the order of what matters are the same everywhere.

## Customer-facing words

Say what the reader needs to know or do. Never where data comes from, how it was built or decided, internal
status words, implementation words or apologies. This covers screens, messages, help, mail, documents, public
pages and returned messages.

## Craft

- New behaviour goes in new, purpose-named modules; an existing file grows only by what belongs to its one
  job.
- Review is adversarial, and you are its judge.
- Edit with the read, edit and write tools; a script only for one mechanical change across about ten files or
  more, or generated content, with the result looked at (held by the hook, for you and every agent). Read a
  file once, the part you need.

## → NEXT

**Back to:** [`../../05-stages/step-6-8-build.md`](../../05-stages/step-6-8-build.md) or
[`../../05-stages/step-10-cleanup.md`](../../05-stages/step-10-cleanup.md).
