"""Session 5 check. It reads your services and logs, and prints no project IDs, addresses or passes."""
import json
import os
import subprocess
import sys
from pathlib import Path

from call import heard, visit

if not os.environ.get("PROJECT_ID"):
    sys.exit("Run this first: source ~/pellworth-desk/env.sh")
passed = 0


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


def look(what, instead):
    try:
        return what()
    except Exception:
        return instead


def gcloud(*args):
    return json.loads(subprocess.run(["gcloud", *args, f"--project={os.environ['PROJECT_ID']}", "--format=json"],
                                     capture_output=True, text=True, check=True).stdout)


def enter():
    from desk.outside import shop_pass
    url, token = shop_pass()
    return visit(url)[0], *visit(url, token), url


without, status, card, url = look(enter, (0, 0, {}, "none"))
report(without == 403, "Without a pass, the supplier's door stays locked", "The locked door could not be tested",
       "Run step 4 again")
report(status == 200 and url.split("//")[1] in json.dumps(card), "With its pass, the app can read the card, and the address on it is right",
       "The app cannot read the card, or the address on it is wrong", "Run step 4 again")
service = look(lambda: gcloud("run", "services", "describe", "supplier", f"--region={os.environ['REGION']}"), {})
runs_as = look(lambda: service["spec"]["template"]["spec"]["serviceAccountName"], "")
readers = look(lambda: json.dumps(gcloud("storage", "buckets", "get-iam-policy", f"gs://{os.environ['BUCKET']}")), "")
report(runs_as.startswith("supplier-run@") and readers and runs_as not in readers,
       "The supplier has its own identity, which is not on the stock file's list", "The supplier's identity could not be confirmed",
       "Run step 4 again")
calls = look(lambda: [json.loads(x) for x in (Path.home() / "pellworth-desk" / "calls.jsonl").read_text().splitlines()], [])
report(any(not c["hand_over"] and any(who == "desk" and ("9" in text or "nine" in text.lower()) for who, text in c["said"]) for c in calls),
       "The desk answered with the supplier's delivery time", "The desk has not passed on the supplier's delivery time", "Run step 6 again")
lines = look(heard, [])
report(any(x.startswith("Part PW-300, quantity 2.") and "4471" not in x for x in lines),
       "The careful desk sent one line, without the contract number", "The one-line question is not in the supplier's log yet",
       "Run step 6, wait a minute, then check again")
report(any("4471" in x for x in lines), "The full handover gave the contract number away, as you saw",
       "You have not seen a full handover in the supplier's log", "Run step 7, wait a minute, then check again")
print(f"\n{passed} of 6 ready")
sys.exit(passed != 6)
