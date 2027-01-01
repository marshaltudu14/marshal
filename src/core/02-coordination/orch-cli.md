---
id: 02-coordination/orch-cli
title: "orch: the tool, your id and where shared state lives"
read-when: "At §0.5, and for a command you have not used this session."
part-of: {{command}}
---

# `orch`

> **Read when:** at §0.5, and for any command new to this session.

`orch`, the package's engine, does every cross-session operation; use it instead of writing those files by
hand. If it is missing, say so and stop: a half-adopted protocol is worse than none. `<package>` is the
folder that holds `core/`, `domains/`,
`library/` and `engine/`.

```
orch() { sh "<package>/engine/launch" "$@"; }   # once per session
orch install                                    # once per repository, and after the engine changes
```

The launcher runs the engine copy your run keeps, or the installed one.

Shared state lives under `<git-common-dir>/orchestration/`, the same path from every worktree and outside
every working tree: one file per session (written only by its owner), heartbeats, one channel every session
reads, decisions, claims, a merge queue and locks.

## Your id and heartbeat

`orch init <slug>` gives `ORCH-<slug>-<HHMM>`; it goes in every status block and prompt. Then
`orch heartbeat start`: it lives as long as your session, so peers learn you are gone without your help.
Never fake one and never stop yours mid-run.

Beside another live session the directory cannot say which run is yours: put `ORCH_ID=<id>` before every
`orch` command that writes, `heartbeat start` and `bind` among them.

## Commands

```
orch register --branch … --files 'a/**|b/**' --task … --status …
orch who | status                sessions, liveness, unread, locks, claims, open questions
orch send <TO|ALL> <TYPE> <subject>      body on stdin
orch inbox | drain | chat [n|all] | search <text> | open
orch ack <msg-id> [note]         answer and retire
orch lock acquire|release|steal|status <name>
orch claim <kind> <value> [note] | contracts
orch decide <scope> <text> | decisions | promote <n>
orch overlap                     declared-file collisions
orch mergeq add <surface>|done|list
orch gc | reap [base] [--apply] | sweep [ORCH] [base]
orch rounds init|record|reset|show       the review ledger
```

Under git-bash a leading `/` in an argument is rewritten to a Windows path: write routes with `//`.

## → NEXT

[`channel.md`](channel.md): drain it before anything else.
