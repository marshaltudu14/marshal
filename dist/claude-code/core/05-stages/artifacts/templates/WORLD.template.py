"""Lets plans live in many invented worlds and tells what happens in bad, middle and good ones.

Copy it and change the three parts marked CHANGE. The example is a repair shop that must decide how many mechanics it
needs. How and when to use it: 05-stages/simulate.md.

    python WORLD.template.py            all plans under the same luck
    python WORLD.template.py --turn     which assumption changes the result most
"""
import random
import sys

WORLDS, STEPS = 300, 250  # here a step is a working day

# CHANGE 1: what is not known. Name: (low, high, why). One value is drawn for each world.
UNKNOWN = {
    "jobs_a_day": (6, 14, "guess: last year 9, a rival closed"),
    "hours_a_job": (1.5, 3.0, "read: trade association"),
    "sick_share": (0.02, 0.08, "known: last three years"),
    "patience_days": (2, 6, "guess"),
}
PLANS = {"2 mechanics": {"mechanics": 2}, "3 mechanics": {"mechanics": 3}, "4 mechanics": {"mechanics": 4}}


# CHANGE 2: one world from beginning to end. Returns what happened, numbers only.
def live(plan, world, luck):
    waiting_hours = lost = done = idle = 0
    for _ in range(STEPS):
        hours = sum(8 for _ in range(plan["mechanics"]) if luck.random() > world["sick_share"])
        for _ in range(round(luck.gauss(world["jobs_a_day"], 2))):
            if waiting_hours > world["patience_days"] * 8 * plan["mechanics"]:
                lost += 1
            else:
                waiting_hours += world["hours_a_job"]
        worked = min(hours, waiting_hours)
        waiting_hours -= worked
        done += worked / world["hours_a_job"]
        idle += hours - worked
    return {"left": done * 60 - plan["mechanics"] * STEPS * 150, "customers lost": lost, "idle hours": idle}


# CHANGE 3: what counts as a world that went wrong, and the result the plans are compared by.
RESULT = "left"


def failed(result):
    return result["left"] < 0


def draw(number, fixed=None):
    luck = random.Random(number)  # the same number is the same world for every plan
    world = {name: luck.uniform(low, high) for name, (low, high, _) in UNKNOWN.items()}
    return {**world, **(fixed or {})}


def worlds(plan, fixed=None):
    return [live(plan, draw(number, fixed), random.Random(-number - 1)) for number in range(WORLDS)]


def at(values, share):
    return sorted(values)[min(len(values) - 1, int(share * len(values)))]


def compare():
    for name, plan in PLANS.items():
        results = worlds(plan)
        print(f"\n{name}: goes wrong in {sum(map(failed, results)) / WORLDS:.0%} of the worlds   (low, middle, high)")
        for key in results[0]:
            values = [result[key] for result in results]
            print(f"  {key:<20}" + "".join(f"{at(values, share):>12,.0f}" for share in (0.1, 0.5, 0.9)))


def turn():
    for name, plan in PLANS.items():
        print(f"\n{name}: middle '{RESULT}' when one assumption is at its low and at its high end")
        rows = []
        for key, (low, high, why) in UNKNOWN.items():
            ends = [at([result[RESULT] for result in worlds(plan, {key: end})], 0.5) for end in (low, high)]
            rows.append((abs(ends[1] - ends[0]), key, ends, why))
        for _, key, ends, why in sorted(rows, reverse=True):
            print(f"  {key:<20}{ends[0]:>12,.0f}{ends[1]:>12,.0f}   {why}")


if __name__ == "__main__":
    turn() if "--turn" in sys.argv else compare()
