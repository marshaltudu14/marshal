---
name: compare-two-results
description: How to tell a real gain from noise. Use before saying one model, prompt or method is better than another or than today's.
license: Apache-2.0
metadata:
  agents: lead experiment-designer data-engineer evaluation-engineer experiment-runner feature-engineer methods-reviewer data-quality-auditor ml-code-reviewer
---

# Compare two results

1. **Same items, same measure, same budget.** A baseline tuned less than the candidate proves nothing.
2. **Pair them**: compare item by item, and count where each wins. The difference per item is much less noisy than
   two averages.
3. **Spread**: bootstrap the difference over items, resampling the same unit as the split (people, not rows); for
   training, several seeds; for sampled outputs, repeated runs.
4. **Read it**: a difference whose interval holds zero is no gain. A gain smaller than the bar is not met, however
   certain.
5. **Count the tries**: the best of forty attempts looks good by chance. Choose on validation, confirm once on the
   sealed set.
6. **Look inside**: slices that matter, and the items the winner loses. An average can rise while the group that
   matters falls.
7. **Report** the numbers, the spread, the count of items and of tries, and the baseline's number beside them.
