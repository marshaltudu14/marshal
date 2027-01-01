## Who does what

The steps name duties. This is who holds each in this domain.

| Duty | Role | Work |
|---|---|---|
| business planner | `business-planner` | Business case, any business question, what else should exist (one per business area) |
| flow architect | `ux-flow-architect` | Flows and every state |
| screen architect | `ui-architect` | Sections, components, their states |
| design director | `design-director` | Art direction and design system (never the builder) |
| contract architect | `architect-tech-lead` | Contracts, data models, modules |
| data architect | `database-migration-architect` | Schema, rights, indexes, migration and rollout (design and review) |
| server builder | `backend-implementer` | Server build, migration files, seed data, scale fixes |
| screen builder | `frontend-builder` | Screen build, exactly to the design system, on real contracts |
| test writer | `test-engineer` | Unit and integration tests, failing test first |
| server code reader | `backend-reviewer` | Review of a unit that is mostly server side |
| screen code reader | `frontend-reviewer` | Review of a unit that is mostly screens |
| page-set reader | `ux-reviewer` | All pages of an area side by side |
| security reader | `security-auditor` | Review of sensitive surfaces |
| business reader | `business-validator` | Whether the built thing serves its purpose |
| walker | `qa-technical-validator` | Live walk, when you do not look yourself (finds and reports only) |
| cleaner | `dead-code-cleaner` | Deletes what nothing reaches |
| refiner | `refactor-optimizer` | Quality of live code only |
| pull request reader | `pr-reviewer` | The whole pull request |

## Questions of this domain

| About | To |
|---|---|
| Module boundaries, contracts, where behaviour belongs | `architect-tech-lead` |
| Tables, constraints, policies, indexes, existing rows | `database-migration-architect` |
| Look, hierarchy, the design system | `design-director` |
| Journeys and states | `ux-flow-architect` |
