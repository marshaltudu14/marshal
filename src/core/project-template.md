# Project facts

> **Read when:** a repository has no `{{folder}}/project.md` yet.

Copy to `{{folder}}/project.md` and fill it. The workflow is the same in every repository; what is true only
here is in that file. Do not copy what the project's instruction file already holds: link to it. Keep the
headings. A heading that does not apply says "N/A, because <reason>". A `<...>`, `[unknown]` or "N/A" value is
ignored. Release branches and commands add to the usual ones and never replace them. Setup adds
`kinds:` and `Plan shared: yes | no` at the top ([`setup/templates.md`](setup/templates.md)).

## Product and business document

- Product: <name, one line on who pays for it>
- Product document the workflow maintains: <path>

## Branches and release

Base branch: <branch features merge into>
Release branches: <branches that release>
Document paths: <folders that hold documents only, comma separated>

Release commands: <patterns of commands that deploy, comma separated>
Deployed database commands: <patterns of commands that write to a deployed database>

- Release: <what releases, and what runs before it>
- Pull requests: <where, and the command; N/A without a host>

## Packages and commands

- <how to run the changed tests, the type check, lint and build; what is never run locally>

## Starting the app

- <backing services; a feature's own ports; what else must run>

## Roles and sign-in for the look

- Roles to walk: <roles, a limited-scope role, an outsider>
- Sign-in: <the only way to sign in; nobody types a password>

## Devices

- <which surfaces exist: wide web, small-screen web, phone app (which phone systems); the tool that drives each>
- <the project's own pattern documents for phone screens>

## Database and migrations

- <tool, how a migration is written and applied locally, what is forbidden, the shared resource a lock guards>

## Documents to keep current

- <Help, prices, legal, changelog, demo data, sales documents and so on, each with when it must change>

## Design rules

- <documents, shared components, design skill>

## Machine limits

Heavy commands: <patterns of commands that must run one at a time>
Uncommitted files: <number, 60 without this line>

- <what else must not run together>

## Organizations the business readers play

- <at least four unlike organizations: sector, size, country>

## Standing rules of this project's owner

- <what the owner has ruled, and what always needs the owner's word>

## Skills of this project

<only where a shipped skill is replaced or unwanted, one line each: `skill <id>: <path> | none`; the
project's own skills need no line>

## Words that must never appear in the workflow

One bullet for each name that would tie the workflow to this repository, written as a regular expression in
backticks. The engine's check searches the workflow for them.

## → NEXT

Back to [`INSTALL.md`](INSTALL.md).
