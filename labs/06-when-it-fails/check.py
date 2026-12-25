"""Session 6 check. It writes what-held.md, a record you can show. No project IDs, addresses or passes in it."""
import os
import sys
from pathlib import Path

from trouble import book, rows, written

if not os.environ.get("PROJECT_ID"):
    sys.exit("Run this first: source ~/pellworth-desk/env.sh")
passed, lines = 0, ["# What held when the supplier broke", "", "| The supplier | Seconds | Tries | What the technician got |", "|---|---|---|---|"]


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


def newest(kind, mode, **more):
    return next((r for r in reversed(rows()) if r["kind"] == kind and r["mode"] == mode
                 and all(bool(r[k]) == v for k, v in more.items())), None)


r = newest("ask", "none")
report(r and not r["backup"] and "9" in r["answer"], "Healthy: the desk passed on the supplier's 9 days", "No healthy answer yet", "Run step 3 again")
for mode, name, step in (("down", "Down", 4), ("slow", "Slow", 4), ("wrong", "Wrong", 4)):
    r = newest("ask", mode)
    report(r and r["backup"] and r["answer"] and r["seconds"] < 60, f"{name}: the desk still answered, from its backup",
           f"{name}: no backup answer yet", f"Run step {step} again for {mode}")
try:
    entries = book()
except Exception:
    entries = []
same, none = newest("order", "lost", number=True), newest("order", "lost", number=False)
once, twice = (written(r, entries) if r else 0 for r in (same, none))
report(same and once == 1 and not same["backup"], "Lost reply, with an order number: two tries, one order",
       "Lost reply, with an order number: not seen yet", "Run step 5, wait a minute, then check again")
report(none and twice >= 2, f"Lost reply, without a number: {twice} orders for one job, as you saw",
       "Lost reply, without a number: the double order is not in the log yet", "Run step 5, wait a minute, then check again")
for kind, mode, what in (("ask", "none", "healthy"), ("ask", "down", "failed at once"), ("ask", "slow", "too slow"), ("ask", "wrong", "impossible answer")):
    r = newest(kind, mode)
    if r:
        lines.append(f"| {what} | {r['seconds']} | {r['tries']} | {r['answer'].replace('|', ' ')} |")
for r, count, what in ((same, once, "confirmation lost, same order number"), (none, twice, "confirmation lost, no order number")):
    if r:
        lines.append(f"| {what} | {r['seconds']} | {r['tries']} | orders in the supplier's book: {count} |")
(Path.home() / "pellworth-desk" / "what-held.md").write_text("\n".join(lines) + "\n")
print(f"\n{passed} of 6 ready\n\nYour record, safe to share (also in what-held.md):\n")
print("\n".join(lines))
if passed == 6:
    (Path.home() / "pellworth-desk" / "done.txt").write_text("session 6 passed\n")
sys.exit(passed != 6)
