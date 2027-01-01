# Contract: runs, versions, reading limits and tests

The engine is `src/engine/`: Python 3.9+, standard library only, no network of its own (git fetch and push
only). Where files live: [shared and long work](shared.md). `<git common dir>/orchestration/` holds the
messages, locks and sessions of one computer. Every refusal, remark and default of today's hook stays, inside
a run.

## Only inside a run

A hook acts only for a session bound to an open run. Otherwise it exits at once and says nothing; with no
session file under `orchestration/sessions/` the launcher leaves before starting Python. The one exception: a
tool call that renews a run's copy (below) is refused in any session the hook reaches. A run ends for a
session when it is closed, or on the user's words (`orch allow leave`). An exception counts only when its
words are the user's own in the session's record.

## A run keeps its version

- At the start the engine copies `core/`, `domains/`, `library/` and `engine/` into `.marshal/private/runs/<run-id>/pinned/`,
  beside `run.json` (`{"version": "...", "tool": "..."}`). Steps are read and checks run from there. Closing
  the run removes it.
- Hooks call the installed **launcher** (`launch <engine command>`, the tool's JSON on standard input). It
  runs the pinned engine of the session's run, or the installed one. That way of calling it does not change
  within a major version.
- Agent definitions follow the installed version after a restart. The command says when they differ.
- Versions: **major** means the user must do something, a hook refuses what it allowed, or files change
  shape; **minor** new steps, kinds or tools; **patch** fixes. A new major never arrives by itself. The first
  run on a new version says what changed and whether anything that runs on the computer changed.
- Going back: hold an earlier tag. A run in progress keeps its copy.
- **Renewing** gives every open run of the project the installed version's copy. Only a person does it, by
  typing `git <package>-renew` (for this package `git marshal-renew`) in their own terminal, in the project
  folder. It is a git alias of this repository, written with the launcher when a run starts, so it is the same
  in PowerShell, cmd, Git Bash and sh. It names each run and the version it had. It refuses when standard input
  and output are not a terminal, and the hook refuses an agent's call that runs it or opens a terminal for it,
  with no `orch allow` for it. A session start points an existing launcher at the installed package again.

## Project files between versions

Release one has one file shape, so there is no converter. The first change of shape adds `format:` to the
file and a converter that runs **only at the start of a run**, after a copy of the old file. A file newer
than the package: stop and say "update the package". People sharing a plan must be on the same major version.

## Three faults to repair while moving

1. **Agent names.** A packaged agent arrives as `marshal:<agent>` or `marshal-<agent>`. Remove only our prefix
   wherever a name is compared. Another package's agent of the same name is not ours.
2. **Steps are no longer inside the project.** The engine finds them through the run's `pinned/`, or the
   installed package when there is no run. No path assumes the project holds them.
3. **Python.** The launcher is a POSIX shell script that tries `python3`, `python`, `py -3` and accepts one
   only if it runs and is 3.9 or newer. With none it says when a session with a run open starts: "Python 3.9 or newer was not
   found, so no step is being enforced. Install Python and start a new session." **A run does not start until
   that is fixed**, on every tool. On Windows the hooks need Git Bash, and the same check says so.
   The command asks `launch python-check` first of all. Without Python it says so, shows this system's install
   command, installs only on the user's yes and never with elevated rights of its own, then checks again
   ([the step](../../src/core/setup/python.md)).

## Where a tool cannot enforce a gate

The step is still done and recorded, and the lead says that nothing but itself holds it there.

## Messages between versions

Location, lock names and line format stay as today (`id, epoch, iso, type, frm, to, re, body`). Within a
major version fields are only added; a reader ignores what it does not know and never rewrites it. So a
session on the old copy and one on the package see each other.

## Switching a project from the old copy

Only between runs; a run started on the old copy finishes on it, and old run folders are not converted. The
command finds the old command, steps, agents, hooks and project file, offers to convert the last and remove
the rest, and does nothing without the user's word. While both exist, the old copy's hooks hold and, inside a
run of the package, it says so.

## No line releases a gate by itself

Closing is one line in a file, so the engine judges that line: a feature, a milestone, its `run:` line and
its records are held while something is owed. What is owed, what earns each `state: done` and the user's way
out are in [the records table](../../tests/context/records.md). The refusal kinds are today's, `close` among
them for this rule, and one more, `size`: a write over one and a half times a file's limit.

## How much the lead reads

Numbers: [`src/core/limits.json`](../../src/core/limits.json). The project's own instruction files, which
the tool loads by itself, are not counted. The limits shape the files; they never remove a step or a reader.

| Moment | Limit |
|---|---|
| Start of a run | 35 KB |
| After a context reset | 80 KB |
| Rules read per agent report | 5 KB (the report at most 8 KB) |

- Files that only grow are never read whole. One file per thing; the engine generates an index of the
  **open** ones only. An entry is read only when the work needs it.
- After a reset the engine lists exactly what to read: router, carry-on step, current step, project facts,
  board, briefs index, the names of every feature's open milestones, the current feature's requirement, plan
  and reviews index, at most two open milestones. The largest allowed files add up to 80 KB.
- A write over a limit is said at once; over one and a half times it is refused where the tool can refuse.
- `engine context <run-id>` prints each file, its size and the total, and fails over a limit.

## Tests

`python tests/check.py`, on Windows, macOS and Linux, for every change. No secret, model or network.

| Check | Fails when |
|---|---|
| Refusals | recorded sessions, replayed against the old and the new hook (old folder paths rewritten), give a refusal or remark from the old one that the new one does not give |
| Nothing lost | a file of today has no row in [the map](../map.md), or a rule's carrier is missing |
| Manifests | a `domain.json` or `tool.json` does not match its schema, an id is not its folder, `name.json` lacks a name |
| Neutral core | the core or an agent names a tool or a kind |
| Team table | the README table differs from the agents' `title` and `stage` |
| Generated | a rebuild changes a file, or `{{` remains, or a name is typed by hand in `src/` |
| New folder | a made-up kind and tool, added in a temporary copy, do not build with no other change |
| Text | a link is broken, a step cannot be reached, a file is over its limit |
| Context | a made-up large run (200 briefs, 100 review waves) exceeds 80 KB after a reset |
| Engine | bare, prefixed and foreign agent names; Python under each name and missing; a run surviving an update; old message lines |
| Private content | an email address, user-folder path or key pattern is in the tree |

The recorded sessions are made up or cleaned of anything private. Line endings are LF.

**By hand before a release** (costs money; set a ceiling; note tool, version, result, cost):

- one request in an empty folder and one in an existing app, with nothing filled in;
- one feature in a small web app and one in a small mobile app, on each tool of the release;
- install, update during a run, go back, offline, Python missing, old copy present;
- then one real milestone in each of the maintainers' products.

Setup and shared work add their own plays when they ship.
