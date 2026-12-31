---
id: README
title: "{{command}}: the workflow tree"
read-when: "You need the map of the tree, or the user asks to change it."
part-of: {{command}}
---

# Core

> **Read when:** you look for a file the router does not name.

The steps. [The router](router.md) says where you are and which file to open; each file holds one concern and
is read at the moment it is needed. Paths are relative; nothing names a repository.

| Folder | Holds |
|---|---|
| `00-core/` | rules that always bind: business use case, delegation, craft, process, git and release, autonomy |
| `01-protocol/` | vocabulary, status block, brief template, gate record, audit, compaction, lessons, skills |
| `02-coordination/` | other sessions in the same repository |
| `03-surfaces/` | the shared local stack and the running product |
| `04-modes/` | quick, detailed, auto |
| `05-stages/` | one file per step, the run files and the planning files; `review/` holds what reviewers and senders read |
| `06-team/` | which agent, how to brief and wave them |
| `07-ship/` | gate, pull request, closeout, report |
| `setup/` | the optional first questions ([`setup/step.md`](setup/step.md)) |

Installing by hand: [`INSTALL.md`](INSTALL.md). After a compaction: [`RESUME.md`](RESUME.md).

## Changing it

- The tree is read during a run, never edited. A missing file stops the run. Changing it is the user's
  decision, outside a run.
- One concern per file and one home per rule. Every step file reads top to bottom: `Read when`, `Need` (what must
  be true to start), `Do` (numbered, each stop on the line where it happens), `Done when`, and `→ NEXT` with one
  file. Others end with `Back to`. Keep a file under about 1,500 words; a step also gets its row in the router.
- What an agent needs every time stands in its definition or in `agents/shared/`, never in a prompt the lead
  pastes. `<!-- include path -->` puts a core file into a definition at build.
- The checks test links, reach and sizes. `limits.json` holds every size limit.
- Use the capability words of the tool contract, never a tool's or a kind's name. Write `{{command}}`,
  `{{package}}` and `{{folder}}` instead of names.

## → NEXT

The router's table. Starting out: [`05-stages/step-0-ground.md`](05-stages/step-0-ground.md).
