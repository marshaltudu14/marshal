# Agents

One Markdown file per agent, then the instructions in capability words only. Each tool folder turns them into
that tool's format. Front matter:

| Field | Meaning |
|---|---|
| `name`, `description` | id, and when to send this agent |
| `tier` | `default` or `strong` |
| `role` | `builder`, `reader` or `other`; the engine counts hand-ins and readers by it |
| `title` | the plain job, as a person would say it: "security reviewer" |
| `stage` | `strategy`, `plan`, `architect`, `develop` or `review` |

The README's team table is made from `title` and `stage`.
