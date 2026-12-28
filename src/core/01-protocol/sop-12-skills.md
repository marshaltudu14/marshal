---
id: 01-protocol/sop-12-skills
title: "SOP-12: skills, the know-how agents pick up"
sections: []
read-when: "Before a brief, at each milestone close and closeout, and at the first run on a new version."
part-of: orchestrate
---

# SOP-12: skills

> **Read when:** filling block 2 of a brief, closing a milestone or a feature, or after an update.

An agent is a person; a skill is know-how that person picks up. A skill never repeats agent or step text and
never removes a step or a gate. A fault that must not return is a lesson
([`sop-11-lessons.md`](sop-11-lessons.md)).

## Using them

`orch skills --agent <name>` prints id, description and path of the skills that fit this project. Name at most
three in the brief; the agent reads only those. A skill of yours is for you: use `lead`.

**The project wins** over a shipped one, in this order: a line `skill <id>: <path> | none` in the project
facts; `{{folder}}/skills/`; the project's own skill folders; the shipped ones. The same id hides the shipped
one. The same topic under another name: the brief says the project's wins.

## Growing them

At each milestone close and at closeout, look for both:

- something cost time, will recur, and no skill, agent or project file says it;
- work was done the same way twice.

Then write `{{folder}}/skills/<id>/SKILL.md`, or replace the one that covers it, without asking, and tell the
user in one line what it holds and why. A rule that could be a check is a lesson instead.

The file: `name` = the folder's name; `description`, what and when, at most 200 characters; `metadata.agents`;
`license`. At most 8 KB, detail in `references/`; never appended past that. Text only, no dates, history,
secrets or personal data. Shared or private as the plan is. Delete a stale one; git keeps the old. No index is
committed.

## After an update

An update of {{package}} replaces only its own files: it never writes into the project's skills or lessons. At
the first run on a new version, run `orch skills` for the agents and, where a newly shipped skill covers what a
project skill already does, say so. The project's still wins; merging or deleting it is the user's choice.

## → NEXT

**Back to:** the step that sent you.
