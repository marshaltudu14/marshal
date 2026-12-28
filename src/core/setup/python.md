---
id: setup-python
title: "Python is missing"
read-when: "The first check of a call failed."
part-of: {{command}}
---

# Python

> **Read when:** `orch python-check` failed. No Python is needed for anything on this page.

The engine needs Python 3.9 or newer. **No run starts without it**, and no step begins until the check passes.

**1. Say so, before anything else:** Python 3.9 or newer was not found, so no step can be enforced.

**2. Show the command for this system.** See which system this is, then show its line:

| System | Command |
|---|---|
| Windows | `winget install --id Python.Python.3.13 -e --scope user` |
| macOS | `brew install python`; without Homebrew, the installer from python.org |
| Debian, Ubuntu | `sudo apt-get install python3` |
| Fedora, RHEL | `sudo dnf install python3` |
| Arch | `sudo pacman -S python` |
| openSUSE | `sudo zypper install python3` |
| Alpine | `sudo apk add python3` |

On Windows a `python` that only points to the Microsoft Store counts as missing, and the hooks need Git Bash:
where the check cannot start because there is no `sh`, say that Git Bash is needed too.

**3. Ask whether to install it now.** Run the command only after the user says yes; never silently, and
nothing else with it. **Never type `sudo`** or run anything as administrator on your own: a command that needs
elevated rights is for the user to run in their own terminal, and you wait until they say it is done.

**4. Check again** with `orch python-check`. If it still fails, say so and stop: a new terminal or session may
be needed to see the new program, or the version this system offers is older than 3.9.

A user who says no gets no run. Say that the same words will work once Python is installed.

## → NEXT

The check passes: the call, from [the router](../router.md).
