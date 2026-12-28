---
name: read-a-query-plan
description: Measure a database query and choose its index. Use for a slow list, search, report or job, a new query on a table that grows, or before adding or dropping an index.
license: Not yet chosen
metadata:
  agents: database-migration-architect backend-implementer
  kinds: "*"
---

# Read a query plan

A plan on a nearly empty table says nothing: the planner rightly scans it. Measure where the row counts, and
their spread across customers, look like the real thing, with fresh statistics.

1. **Take the query as the application sends it**, with its access rules, filters, order and page size, for an
   ordinary customer and for the largest one.
2. **Ask the engine what it did**, not only what it intends: its plan with actual times and rows. That form runs
   the statement, so use it on reads; a write needs a throwaway copy of the data.
3. **Read from the innermost step** and look for:
   - rows estimated far from rows met: stale statistics, or columns that move together;
   - many rows read and then thrown away by a filter: the index does not cover the condition;
   - a step repeated thousands of times inside a join;
   - a sort or hash that spilled to disk;
   - a full read of a large table to return a few rows;
   - time spent evaluating an access rule once per row.
4. **Shape the index on the query**: equality columns first, then the range or sort column, in the same direction
   and null order as the query. A partial index suits a filter that never changes. A condition that wraps a column
   in a function needs an index on that expression.
5. **Check the price**: every index slows writes and takes space. Look for one that already starts with the same
   columns before adding another.
6. **Run the same measurement again** and keep both plans. An index the planner does not use is removed from the
   proposal.
