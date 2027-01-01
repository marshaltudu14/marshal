---
id: 00-core/guiding-mandates
title: "What to optimize for"
sections: []
read-when: "Weighing a judgement call: an acceptance bar, a trade-off, or what to propose."
part-of: orchestrate
---

# What to optimize for

> **Read when:** no rule decides and you are weighing.

- **A stable product first.** Before new features, find and mend what can break a customer's flow.
- **No dead ends.** Every failure (network, payment, two at once, stale or missing data) is caught, said
  plainly and recoverable.
- **It scales**: bounded queries, cursor paging, no query per row, no state kept in one instance.
- **The data layer stays replaceable**: only the service layer touches the database.
- **Secure by default**: rights checked on every protected path, input checked at every boundary, least
  privilege, limits on public doors.
- **Usable without help** by people of any age, job or schooling. Clarity beats cleverness.
- **No overbuilding**: today and the near future, with seams for later.
- **A developer is done when it compiles; you are done when a real person succeeds at the goal.** Judge
  from the business and from the platform, both.
- **Propose** what would improve the product, its look or its selling, through the business planner first. A
  proposal is not built on your own say-so where the user must decide
  ([`rules/business-authority.md`](rules/business-authority.md)).
- Nobody is watching the run: your Board is the only picture of it and your gates the only quality control.

## → NEXT

**Back to:** the decision you were weighing.
