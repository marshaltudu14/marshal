# Contract: shared and long work

Git only: no server, account or ticket system. One switch, `Plan shared: yes | no`, in the project facts. It
is suggested (yes when other people appear in the history), confirmed in one line, and changeable later. With
no answer it is no.

## Found out, never asked

| From | It means |
|---|---|
| a code owners file | who says yes for which area |
| the host's branch rules, where the host's own command can read them, or a refused push | merging stays with their rules |
| several people in the history | sharing is suggested; claims are looked up before work |
| the installed or held package version | how updates arrive |

With nothing found, the person who typed the command says yes. Steps, gates, team, papers and reviews are the
same for one person and for forty.

## What goes where

```
.marshal/
  project.md              committed; the project facts
  work/                   the plan: committed when shared, ignored when private
    <feature>/feature.md  requirement
    <feature>/plan.md
    <feature>/milestones/<name>.md
    <feature>/reviews/<date>-<name>.md     one finding or one wave each
    briefs/<date>-<name>.md
    decisions/<date>-<name>.md
  private/                never committed: board, run folders, agent reports, logs, scratch, overviews
```

`drafts/`, `proposals/` and `backup/` are never committed. The engine writes `.marshal/.gitignore`. One file per
thing, so two people seldom change the same one. A thing is closed by `state: done` in its file. Lists and
overviews are generated into `private/` and never edited or committed.

**Never committed:** passwords, keys, tokens, personal data, anything from `private/`. Before first sharing,
the lead lists every file that would become visible and checks each for key and credential patterns, email
addresses and phone numbers; later the same check runs on each commit of these files and refuses with the
line. A pattern check does not find everything, and the lead says so. Security findings stay in `private/`
until mended. Sharing later is one step; un-sharing cannot remove what git history already holds.

## Claiming a milestone between people

The claim is the branch `marshal/<feature>/<milestone>`: the same name for everybody.

1. Fetch. If that branch exists on the remote, or the milestone is done, refuse and name who holds it.
2. Make the branch from the base, commit `holder:` (the git user name), `claimed:` into the milestone file.
3. Push so that it succeeds **only if the branch does not exist yet**
   (`git push --force-with-lease=refs/heads/<branch>: <remote> <branch>`).
4. Only then start building.

Two people who take it before either has pushed: the first push wins; the second is rejected, fetches, is
told who holds it, drops its claim commit and picks other work. Nothing was built twice. The lead asks once
whether claims may be pushed. With no remote or no connection the claim is local, the lead says that nobody
else can see it, and pushes it when it can; a rejection then is shown before anything is merged.

A claim whose branch has had no commit for `claimMaybeFreeDays` is shown as "maybe free". It is taken over
only on the user's word. A holder frees a milestone by saying so. On one computer the present locks and
mailbox stay as they are.

## At every start

- **Since you were last here**, five lines: what was finished and by whom, claims that changed, new decisions
  (first those whose `affects:` names your milestone), and what changed under your open work.
- **Old plan against new code:** a milestone records `checkedAt:` (a base commit) and `touches:` (paths). If
  those paths changed since, the lead checks the milestone against the code before building, and says so.
- A colleague clones, types the command, and carries on from `work/` alone.
- Reading stays level: only open things are listed, so month six reads no more than day one.

## What git alone cannot give

No view of a colleague's unpushed work, no notice until a fetch, no hold on someone who does not use the
package, no proof of who a holder name is, and no claim where the host forbids creating such branches (the
lead says so).

## Proof to play

One person, one evening. Two people, three weeks, one ill in the second. Six people, five months, two leads
on one plan. Each includes two claims of one milestone at once.
