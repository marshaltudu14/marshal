---
id: 05-stages/step-0-ground
title: "§0 Ground"
read-when: "The first action of every session, before anything else."
part-of: {{command}}
---

# `§0` Ground

> **Read when:** first in every session.

**Need:** a request, or a user back.

## Do

1. Read [`../01-protocol/sop-1-vocabulary.md`](../01-protocol/sop-1-vocabulary.md).
2. **Read `{{folder}}/project.md`** (the project facts): what is true only in this repository (commands,
   limits, documents to keep current). If it does not exist, fill it as [`../INSTALL.md`](../INSTALL.md) says.
3. **Open the run files** in the home checkout ([`board/board.md`](board/board.md)). **Stop:** an earlier session
   left some: read [`../RESUME.md`](../RESUME.md) first; there may be live trees, a held lease and unfinished
   work. Clear a dead session's folder as board.md says.
4. **Read the product document whole**, then the documents under `docs/` that bear on the request. Answer
   before asking anything: what the product is, who uses it, how it earns, what exists, what rules govern it.
   Note the paths; agents get the relevant ones. With no product document, offer [setup](../setup/step.md)
   once; declined, the run goes on. The document records the product, it does not bind it.
5. **Read the engineering conventions** (the project's instruction file or equivalent): stack, layering,
   migrations, test commands, whether there is CI and what it does.
6. **Frame the request**: persona, surface, the feature it extends, the business outcome. Say what you would
   add, change or remove; never widen scope silently.
7. **Design**: when the project facts name a design skill, run its setup now; with none, the project's design
   rules and shipped screens are the standard.
8. **Kinds of project.** `kinds:` in the project facts, confirmed by the user once, is not detected again. With
   no `kinds:` line, find them from the `signs` of each `kinds/*/kind.json`, confirm them in one line and write
   them there; when none fits, write `kinds: []`, say so, ask what "checked" means here and write it in the
   project facts. Read `kinds/<id>/kind.json` of the package for each one:
   - `checked` is what "checked" means here, `proofs` what must be shown, `readers` who reads besides the usual
     ones, `standards` what holds. Several kinds add up.
   - A look is owed on every surface of every kind, and falls away only when no kind has that surface;
     `fallsAway` says why.
   - A kind adds. It never removes the core: brief, decisions, delegation, reading the change, proof, review
     wave, security where data, money or rights are touched, the user's word before a release.
   - No screen (a tool typed at a command line, code other programs call, a game no kind covers): the surface is
     `use`. The product is run and looked at as its user does, and no web or phone look is owed.
   - **Stop:** a kind named in the facts but missing from the package: the run does not start; say why.
9. **An older copy of this workflow.** A project that holds its own copy (command, steps, agents, hooks, project
   file) is switched only between runs: offer to convert the project file and remove the rest, and do nothing
   without the user's word. A run started on the old copy finishes on it. While both exist the old copy's hooks
   hold; say so.

A judgement the files give no rule for: [`../00-core/guiding-mandates.md`](../00-core/guiding-mandates.md).

## Done when

You can say the five answers of point 4 with their paths.

## → NEXT

**A repair or emergency on the router's short route:**
[`step-5-execution-surface.md`](step-5-execution-surface.md). Otherwise
[`step-0.5-coordinate.md`](step-0.5-coordinate.md), before any branch is cut.
