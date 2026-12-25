"""Session 2 check. It only reads, and prints no project IDs, addresses or tokens."""
import json
import os
import sys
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


if os.environ.get("GOOGLE_CLOUD_PROJECT") != os.environ.get("PROJECT_ID", "?"):
    sys.exit("Run this first: source ~/pellworth-desk/env.sh")
talks = lines("talks.jsonl")
try:
    notes = json.loads((LAB / "bank.json").read_text())
except (OSError, ValueError):
    notes = {"added": [], "forgotten": []}
facts = None
if "id" in notes:
    from bank import client, memories
    facts = [m.fact for m in memories(client())]

lost = [t for a, t in zip(talks, talks[1:]) if a["chat"] == t["chat"] and a["store"] == t["store"] == "nowhere"]
report(lost and all(t["earlier"] == 0 and not t["site"] for t in lost), "Saved nowhere: the second run knew nothing",
       "You have not tried the same chat twice with --store nowhere", "Run step 3 again")
report(any(t["store"] == "file" and t["earlier"] > 0 for t in talks), "Saved in a file: the same chat carried on after a restart",
       "No chat has carried on yet", "Run step 4 again, with the same chat name twice")
report(any(t["store"] == "file" and t["earlier"] == 0 and t["site"] and not t["bank"] for t in talks),
       "A new chat still knew the site", "No new chat has started with a known site",
       "Run step 4 again. If the site is not saved, say: I work at the Tuas site")
made = [f for f in facts or [] if f not in notes["added"]]
report(made, f"Memory Bank made its own memories from what you said: {len(made)}", "Memory Bank has no memories of its own",
       "Run step 5 again")
report(any(t["bank"] and t["earlier"] == 0 and t["memories"] for t in talks), "A new chat used a long-term memory",
       "No new chat has used a long-term memory", "Run step 5 again, with a new chat name")
wrong = notes["added"][-1] if notes["added"] else None
used = [i for i, t in enumerate(talks) if wrong and wrong in t["memories"]]
clean = [t for t in talks[used[-1] + 1:] if t["bank"]] if used else []
report(used and clean and facts is not None and wrong not in facts, "The wrong memory was used, found and forgotten",
       "The wrong memory is still in play, or was never used" if wrong else "You have not added the wrong memory yet",
       "Do step 6 in order: add, ask, list, forget, ask again")
print(f"\n{passed} of 6 ready")
sys.exit(passed != 6)
