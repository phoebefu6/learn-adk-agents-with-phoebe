"""Look after the desk's long-term memory.
bank.py create | bank.py list | bank.py add "a fact" | bank.py forget NUMBER"""
import json
import os
import sys
import time
from pathlib import Path

LAB = Path.home() / "pellworth-desk"
FILE = LAB / "bank.json"
WHO = {"app_name": "desk", "user_id": "technician"}  # each person's memories are kept apart


def client():
    import agentplatform
    return agentplatform.Client(project=os.environ["GOOGLE_CLOUD_PROJECT"], location=os.environ["GOOGLE_CLOUD_LOCATION"])


def bank_id():
    try:
        return json.loads(FILE.read_text())["id"]
    except (OSError, ValueError, KeyError):
        sys.exit("There is no memory bank yet. Run this first: bank.py create")


def full_name():
    return (f"projects/{os.environ['GOOGLE_CLOUD_PROJECT']}/locations/{os.environ['GOOGLE_CLOUD_LOCATION']}"
            f"/reasoningEngines/{bank_id()}")


def patiently(do):
    """A new project or a new role can take a few minutes to be let in."""
    for attempt in range(10):
        try:
            return do()
        except Exception as e:
            if getattr(e, "code", None) != 403 or attempt == 9:
                sys.exit(f"Memory Bank said no: {str(e).replace(os.environ['PROJECT_ID'], 'YOUR-PROJECT')[:300]}")
            print("Memory Bank is not ready for you yet, waiting 30 seconds")
            time.sleep(30)


def memories(bank):
    found = patiently(lambda: list(bank.memory_banks.memories.list(name=full_name())))
    return sorted((m for m in found if m.scope == WHO), key=lambda m: m.name)


def main():
    if os.environ.get("GOOGLE_CLOUD_PROJECT") != os.environ.get("PROJECT_ID", "?"):
        sys.exit("Run this first: source ~/pellworth-desk/env.sh")
    what, rest, bank = (sys.argv[1:] or [""])[0], sys.argv[2:], client()
    if what == "create":
        if not FILE.exists():
            print("Making the memory bank. The first one takes 1 to 2 minutes")
            made = patiently(lambda: bank.memory_banks.create(config={"display_name": "pellworth-desk"}))
            FILE.write_text(json.dumps({"id": made.name.split("/")[-1], "added": [], "forgotten": []}))
        memories(bank)  # prove that you may read it
        print("The memory bank is ready")
    elif what == "list":
        rows = memories(bank)
        for n, m in enumerate(rows, 1):
            print(f"  {n}. {m.fact}")
        print(f"Memories about this technician: {len(rows)}")
    elif what == "add" and len(rest) == 1:
        full_name()
        patiently(lambda: bank.memory_banks.memories.create(name=full_name(), fact=rest[0], scope=WHO))
        notes = json.loads(FILE.read_text())
        notes["added"].append(rest[0])
        FILE.write_text(json.dumps(notes))
        print("Added, with no check of whether it is true")
    elif what == "forget" and len(rest) == 1 and rest[0].isdigit():
        rows, n = memories(bank), int(rest[0])
        if not 1 <= n <= len(rows):
            sys.exit(f"There is no memory {n}. Run bank.py list first")
        patiently(lambda: bank.memory_banks.memories.delete(name=rows[n - 1].name))
        notes = json.loads(FILE.read_text())
        notes["forgotten"].append(rows[n - 1].fact)
        FILE.write_text(json.dumps(notes))
        print(f"Forgotten: {rows[n - 1].fact}")
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
