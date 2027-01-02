# Documents

For people changing the package.

| Document | Holds |
|---|---|
| [The workflow](workflow.md) | the whole run drawn, start to finish |
| [The map](map.md) | every rule and what enforces it |
| [Setup examples](examples.md) | setup played through on two made-up products |
| [Setup and settings](contracts/setup.md) | project facts and the first questions |
| [Shared and long work](contracts/shared.md) | the files of a run, private or shared |
| [Engine](contracts/engine.md) | runs, versions, limits and tests |
| [Domain](contracts/domain.md) | one folder per domain of work, with its roles |
| [Tool](contracts/tool.md) | one folder per coding tool |
| [Skill](contracts/skill.md) | the shipped skills and their licenses |

## Layout

| Path | Holds |
|---|---|
| `name.json` | every name |
| `src/core/` | the steps, naming no tool or kind; reading limits |
| `src/agents/` | the parts added to agents |
| `src/domains/<id>/` | the domains and their roles, each an agent |
| `src/engine/` | the helper program and hooks |
| `src/tools/<id>/` | the coding tools |
| `src/library/` | the shipped skills |
| `src/build/` | makes each tool's files |
| `dist/` | generated; never edited |
| `schema/`, `tests/` | manifest shapes and checks |

A new kind or tool is one new folder. If it needs a change elsewhere, that is a bug.
