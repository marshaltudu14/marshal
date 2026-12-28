---
name: measure-before-speeding-up
description: Profile before optimizing. Use when something is slow, heavy or costly and you are about to make it faster, or must show that a change did.
license: Not yet chosen
metadata:
  agents: refactor-optimizer
  kinds: "*"
---

# Measure before speeding up

The slow part is seldom where reading the code suggests.

1. **Name the number** someone feels: time to see the list, time for the job, size downloaded, memory, cost per
   run. Say what would be good enough, so that you know when to stop.
2. **Fix the conditions**: the same data at realistic size, the same machine, a release-like build. First runs
   and warm runs differ; decide which one the complaint is about and measure that one.
3. **Take a baseline** of several runs. Note the middle value and the bad tail; the spread is the smallest
   difference you can claim.
4. **Profile** to see where the time goes: waiting (database, network, disk, locks) or working (processor,
   drawing). Use a profiler or timing around the stages, not a feeling.
5. **Take the largest share first.** A part that is a tenth of the total can never save more than a tenth. Doing
   less beats doing it faster: fewer round trips, fewer rows, work moved out of the path the person waits on.
6. **Change one thing and measure the same way.** Keep it only if the gain is larger than the spread and worth
   what it adds to the code; otherwise take it out. A cache also needs an answer to "when is it wrong?".

Report before and after with the conditions, so that someone else can repeat it.
