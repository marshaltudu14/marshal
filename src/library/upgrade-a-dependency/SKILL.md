---
name: upgrade-a-dependency
description: Move a library, framework, runtime or SDK to a newer version safely. Use when bumping any version, clearing a security advisory, or when something broke after an update.
license: Not yet chosen
metadata:
  agents: backend-implementer frontend-builder
  kinds: "*"
---

# Upgrade a dependency

The risk is in what changed between two versions, and a passing build does not show changes of behavior.

1. **Know the start and the target**: the version actually installed (the lock file, not the manifest) and why
   you are moving. A security fix may exist on your current major line.
2. **Read the notes for every version in between**: breaking changes, deprecations, changed defaults, new minimum
   runtime. Follow the maker's migration guide where there is one.
3. **Find where you touch it**: imports, configuration, wrappers, generated files, and other packages that require
   a matching version of it.
4. **Know the way back** before you start: which files restore the old state, and whether the new version writes
   data, formats or schema that the old one cannot read. If it does, that is a decision to raise first.
5. **Move one dependency at a time**, or one family that must move together, in a change of its own, with the
   lock file made by the package tool rather than edited.
6. **Check behavior, not only compilation**: tests at the places found in step 3, above all those touching a
   changed default. Read the new warnings.

Say what moved from which version to which, what the notes said affects this project, and how to go back.
