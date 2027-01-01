---
id: INSTALL
title: "Install by hand, and the first run without project facts"
sections: []
read-when: "Putting the workflow into a repository by hand, or the first run in one without its project facts."
next: "README.md"
part-of: {{command}}
---

# Install

> **Read when:** putting this workflow into a repository by hand, or finding no `{{folder}}/project.md`.

A coding tool that installs the package also installs its hooks: then **Copy** and **Hooks** are not needed.

It works only when you call it. Installed, its hooks do nothing until a session runs a run: nothing is
refused or said, whether or not `{{folder}}/` is committed and whoever else has a run open. Say you leave the
run, or close it, and the checks end.

## Copy (by hand installation only)

The package's `core/`, `domains/`, `library/` and `engine/` folders, the router as the tool's command, and the agents into
the tool's agent folder. Nothing else. They hold nothing of one repository.

## Hooks (by hand installation only)

Add to the tool's settings (keep what is there) the hooks listed under `enforcement.hooks` in the tool's
`tool.json`, each starting the launcher `engine/launch <engine>` with the tool's JSON on standard input:

| Moment | Engine command |
|---|---|
| before a tool acts (edit, write, send an agent, message an agent, run) | `guard` |
| when a turn ends | `stopcheck` |
| when a session starts or resumes | `session-start` |
| after a compaction | `after-reset`, which points to [`RESUME.md`](RESUME.md) |

After any change to the engine's files: `orch install` (it copies them).
What they hold: [`00-core/rules/enforcement.md`](00-core/rules/enforcement.md).

## The project facts

Copy [`project-template.md`](project-template.md) to `{{folder}}/project.md` and fill it. On a first run
without the file, the lead fills it: it reads the repository (the project's instruction file, manifests,
branches, documents) and asks only what cannot be found out.

## Check

The engine's tests pass.

## What works without what

- **No project file:** the guard finds the base branch itself and counts common document files as documents.
- **No hooks:** every rule still binds, but nothing is refused; check `orch rounds show` and `orch state` by hand.
- **No pull-request host:** merge only with the review wave green.
- **No app, phone app or database:** that reader writes "N/A, because ...". Business and security never do.

## → NEXT

[`README.md`](README.md).
