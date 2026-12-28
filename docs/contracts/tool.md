# Contract: a coding tool

A tool is one folder, `src/tools/<id>/`, holding `tool.json` ([schema](../../schema/tool.schema.json)) and
`generate.py`. Adding it changes nothing else: the build lists the folder and calls
`generate(src, names, tool, out_root)`, which writes only the tool's `outputs`.

## One command

There is **one** command, `marshal`, and it is also a skill. Both come from one source (the core
router), as one `SKILL.md` per tool.

| The user | It does |
|---|---|
| types it with no words | says where the work stands and offers to carry on; with no work, asks what is wanted |
| types it with words | does the work |
| asks for work that fits, without typing it | the agent may load it; it says so in one line and asks before starting a run |
| comes back after a break or a context reset | it carries on by itself |
| has no project facts | it works: it finds them itself, as today. With no product document it offers setup once |
| says "setup" after the command | runs setup again |

| Tool | Typed | Source, read 2026-12-28 |
|---|---|---|
| Claude Code | `/marshal` (documented: the short name works unless another command has it); full form `/marshal:marshal`. A skill is both typed and loaded by the agent. | [skills](https://code.claude.com/docs/en/skills) |
| Codex | `$marshal:marshal` or `/skills`: its source code names a packaged skill `plugin:skill`. Whether `$marshal` also works is not verified. Loading by itself is on by default. | [build skills](https://learn.chatgpt.com/docs/build-skills.md), [naming code](https://github.com/openai/codex/blob/main/codex-rs/ext/skills/src/loader/namespace.rs) |

No built-in command of either tool is called `marshal`; a neighbor feature such as agent teams does not take the name
([Claude Code](https://code.claude.com/docs/en/commands),
[Codex](https://learn.chatgpt.com/docs/developer-commands?surface=cli)). Check again if the name changes. A
project on the old copy keeps its old command until that is removed; there is no second name for the new one.

## Capabilities

Core and agents use these words only.

| Capability | If a tool lacks it |
|---|---|
| read, edit, run | not supported |
| send an agent | not supported |
| message an agent | send a new agent with the report |
| ask the user | ask in chat and end the turn |
| refuse a step | the step is still done and recorded; the lead says that nothing but itself holds it there; the README says so |
| survive a context reset | the user types the command |

`tool.json` says for each: `full`, `partial` or `none`, how, and what happens otherwise. Each build carries a
short "On this tool" note made from it. What is unproven is in `notVerified`; try it before promising it.

## Names and generated files

- [`name.json`](../../name.json) is the only place with a name. Sources write `{{command}}`, `{{package}}`,
  `{{folder}}` (`.` plus the package name); a leftover `{{` fails the build. The package name is frozen at
  the first release, because users' folders carry it.
- `src/` is the only source. `dist/<tool>/` and the marketplace lists are generated and committed, because
  tools install from the repository. A `dist/<tool>/` is complete on its own.
- A tool that cannot carry agents gets them from `installer/`: it shows what it writes, never overwrites a
  changed file, and can remove what it wrote.
- The check fails when the core or an agent uses a word of any tool's `forbiddenInCore`.
