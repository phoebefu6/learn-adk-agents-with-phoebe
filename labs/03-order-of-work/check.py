"""Session 3 check. It only reads your own records, and prints no project IDs, addresses or tokens."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

LAB = Path.home() / "pellworth-desk"
passed = 0


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


def lines(name):
    try:
        return [json.loads(x) for x in (LAB / name).read_text().splitlines()]
    except (OSError, ValueError):
        return []


jobs = defaultdict(list)
for s in lines("steps.jsonl"):
    jobs[s["job"]].append(s)
orders = lines("orders.jsonl")
numbers = Counter(o["number"] for o in orders)


def times(job, step):
    return [s for s in jobs[job] if s["step"] == step]


def together(job):
    at = {s["step"]: s["at"] for s in reversed(jobs[job])}
    a, b = "look_up_stock", "look_up_orders"
    return f"{a} done" in at and f"{b} done" in at and at[a] < at[f"{b} done"] and at[b] < at[f"{a} done"]


def went_on(job):
    asked, placed = times(job, "ask_person"), times(job, "place_order")
    return (asked and placed and asked[0]["run"] != placed[0]["run"] and len(times(job, "read_request (Gemini)")) == 1
            and len(times(job, "check_again")) >= 1)


names = list(jobs)
report(any(times(j, "place_order") and not times(j, "ask_person") for j in names), "A small order went straight through",
       "No small order has gone straight through", "Run step 3 with a new job name and a site you have not used")
report(any(together(j) for j in names), "The two lookups ran at the same time", "The two lookups have not run together",
       "Save step 2 again, then run step 3 with a new job name")
report(any(times(j, "refuse") and not times(j, "ask_person") for j in names), "The rule refused a job without asking a person",
       "The rule has not refused anything yet", "Run the order for 500 in step 3")
report(any(went_on(j) for j in names), "A job waited for a person, stopped, and carried on without calling Gemini again",
       "No job has waited and carried on", "Run step 4 with a new job name, then answer yes")
report(any(times(j, "put_aside") and not numbers[j] for j in names), "A no stayed a no", "Nobody has said no yet",
       "Run step 5 with a new job name")
cut = [j for j in names if len(times(j, "place_order")) > 1]
report(cut and all(numbers[j] == 1 for j in cut), "After the power cut, the step ran twice but the order exists once",
       "No order step has run twice", "Run step 6 with a new job name and a site you have not used")
report(orders and max(numbers.values()) == 1 and all(1 <= o["quantity"] <= 10 for o in orders),
       f"Every order is within the limit and exists once: {len(orders)}", "There are no orders, or one is wrong",
       "Look inside ~/pellworth-desk/orders.jsonl")
print(f"\n{passed} of 7 ready")
sys.exit(passed != 7)
