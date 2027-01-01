---
id: 03-surfaces/live-app-and-browser
title: "Running the app for the look and the walk"
read-when: "A batch is written and its types and tests are green, or anyone is about to start a server or open a browser or device."
part-of: orchestrate
---

# The running app

> **Read when:** before the look. How this product starts, signs in and which devices it has:
> `{{folder}}/project.md`. No screen: run the product as its user does and record that as the look.

**Surfaces.** Screens here means every surface of the project's kinds, and each step holds there as strictly. A
surface falls away only when every kind of the project lists it in `fallsAway` (`domains/<id>/domain.json`).

Tests do not see clipping, overlap, contrast or a control off the screen. Every feature is used in the really
running app before it is called done. While code is being written nobody starts a server, browser or device.

## 1 · Is a browser or device connected?

First, and a hard stop. If none answers, do not start servers and never turn the look into a code read: mark
the feature `LIVE: blocked, no browser`, ask the user to connect one, go on with work that needs none, and
probe again when they say it is ready.

## 2 · Bring it up

1. No builder running; no other session holds the servers or device (ask by message). Take `MIGLOCK`
   ([`miglock-shared-stack.md`](miglock-shared-stack.md)).
2. Shared backing services are brought up from the home checkout only; a bring-up from a worktree can create a
   second, empty stack.
3. Apply this feature's migrations and start **this tree's** servers on your own ports. Never reuse a server
   you did not start. Move every origin-bearing setting together. Send outgoing mail to the log.
4. **Prove the latest code is served** before every look and walk: restart your own servers by recorded
   process id after code changes, read the newest change through them, and record `SERVERS-LATEST: <ports>,
   started <time>, proof <read>`. A stale server answers successfully with old code.
5. Write `LIVE: <feature>@<ports>` on the Board.

One owner per server, browser profile and device; two milestones use them one at a time.

## 3 · Look

One looker, **each page on every device side by side**, then the next page. By default you; you may give the
whole of it to one `qa-technical-validator`. Builders and code readers never open a browser and report layout
as read from source. What is looked at and recorded:
[`../05-stages/batch-build-and-check.md`](../05-stages/batch-build-and-check.md) and
[`../05-stages/step-9-validate.md`](../05-stages/step-9-validate.md).

The narrow width is device emulation, never a forced viewport larger than the screen; read the measured width
before trusting a measurement. Several roles: one isolated browser session per role; sign-in by the project's
script, never a typed password.

**Allowed:** read service status, logs and data; use the app, including every write through the screens;
call the API. **Never:** stack lifecycle commands, direct database writes, git changes. A verdict that needs
one of these is `BLOCKED`.

## 4 · Stop

Stop your servers, confirm the ports are free, clear `LIVE:`, release `MIGLOCK`, tell the other session. Run
this also when the look failed; mend with the lease released.

## → NEXT

[`../05-stages/step-9-validate.md`](../05-stages/step-9-validate.md). The app will not start: that is a defect
of this feature, fixed as a slice.
