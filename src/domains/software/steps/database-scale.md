# The database scale ladder

## Do: the ladder

1. Write per table the largest volume one customer realistically reaches, with the reason.
2. Rungs: the fixtures, then the mature workspace ([`step-6.5-seed.md`](../../../core/05-stages/step-6.5-seed.md)), then each ten times
   larger in a throwaway database, up to that ceiling.
3. Stop when two rungs ten times apart keep the plan and less than double the time (the higher one at least 100k
   rows and within ten times of the ceiling), at the ceiling, or at the budget. Re-measure only what is not yet
   flat. A path not flat at the end fails.

**Budget:** free disk over three times the load, at most 1.5 GB per run and 10 minutes per rung, one measuring
process with two connections, everything in the foreground with a timeout.

**The throwaway database.** Announce it first. Name it `scale_<feature>_<milestone>`, create it from the
**migrated test template** (never from the shared database, never write synthetic rows there). Drop secondary
indexes while loading, recreate, `ANALYZE`. Measure with `EXPLAIN (ANALYZE, BUFFERS)` (or the database's own
equivalent) through the real services, as the application role with its context set: reads, writes, counts, sorts
and what triggers and policies run. Keep it only while a finding needs it, then drop it and show that no
`scale_%` database, session or loader is left.

**Fails:** a sequential scan or an unusable index on a hot path; a changed plan; `OFFSET` paging, an unbounded
result or count on a growing table; a query per row; an access predicate evaluated per row; a lock that grows
with the table; growth with no retention; a left-over database. Each is a slice, closed by a new plan measured on
the rung where it failed. **Stop:** a schema change is needed: `database-migration-architect`, then schema, seed
and walk again. A design trade-off: [`../00-core/rules/business-authority.md`](../../../core/00-core/rules/business-authority.md).

