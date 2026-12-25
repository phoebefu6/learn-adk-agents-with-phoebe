"""Session 4 check. It only reads your results, and prints no project IDs, addresses or tokens."""
import json
import sys
from pathlib import Path

from compare import saved, table

LAB = Path.home() / "pellworth-desk"
passed = 0


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


rows = saved()
try:
    broken = json.loads((LAB / "broken.json").read_text())
except (OSError, ValueError):
    broken = {}
one, team = ([r for r in rows if r["who"] == w] for w in ("one", "team"))
for mine, label in ((one, "One agent"), (team, "The team")):
    report({r["n"] for r in mine} == set(range(1, 13)), f"{label} answered all 12 requests",
           f"{label} has not answered all 12 requests", "Run step 3 again. It goes on where it stopped")
    lost = sum(r["answer"].startswith("(no answer") or not r["answer"] for r in mine)
    report(mine and not lost, f"{label} always gave an answer", f"{label} left {lost} requests without an answer" if mine else f"{label} has not started",
           "If the stock system was asleep, delete ~/pellworth-desk/compare.jsonl and run step 3 again")
names = {name for r in team for name, _ in r["notes"]}
report({"stock_agent", "manual_agent", "supplier_agent"} <= names, "All three specialists were used",
       f"Specialists used so far: {len(names)} of 3", "Run step 3 again")
report(broken.get("one", "").startswith("(no answer") and broken.get("team") and not broken["team"].startswith("(no answer"),
       "With a crashing tool, one agent gave no answer and the team still did", "You have not seen a crash hit both",
       "Run step 5 again")
print(f"\n{passed} of 6 ready")
print("\nYour numbers, safe to share:")
table()
sys.exit(passed != 6)
