# Contract: skills

A skill is a folder in the [Agent Skills](https://agentskills.io/specification) format: `<id>/SKILL.md`, with
detail in `references/`.

| Field | Rule |
|---|---|
| `name` | the folder's name, lower case and hyphens |
| `description` | what and when, at most 200 characters |
| `metadata.agents` | the agents it is for; `lead` for the lead |
| `metadata.kinds` | `"*"`, or left out when kinds name it |
| `license` | required |

- `SKILL.md` is at most 8 KB. Shipped skills carry text only, no program.
- Shipped skills live in `src/library/`, are built to `dist/<tool>/library/` and are pinned with a run. They
  are not registered as the tool's own skills. A domain names them in `domain.json`: `"skills": ["id"]`.
- Another's work only under Apache-2.0, MIT or BSD, with `LICENSE.txt` and `metadata.source`, `commit` and
  `changed`.
- `orch skills --agent X` prints id, description and path for the project's kinds.
- The project wins: the project facts' line `skill <id>: <path> | none`, then `.marshal/skills/`, then the
  project's own `.claude/skills/` and `.agents/skills/`, then the shipped ones.
- An update of the package never writes into a project's skills or lessons.

When the lead writes or deletes a project skill: `src/core/01-protocol/sop-12-skills.md`.
