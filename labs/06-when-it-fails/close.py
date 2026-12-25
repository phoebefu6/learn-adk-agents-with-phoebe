"""Shut Pellworth's project down: budget alert, billing, then the project itself. It asks before it deletes."""
import re
import subprocess
import sys
from pathlib import Path

LAB = Path.home() / "pellworth-desk"
# Read from the file, not from the terminal: the terminal may still remember another project.
env = dict(re.findall(r"^export (\w+)=(\S+)$", (LAB / "env.sh").read_text(), re.M))
project, billing = env["PROJECT_ID"], env["BILLING_ACCOUNT"]
if not re.fullmatch(r"pellworth-desk-[0-9a-f]{6}", project):
    sys.exit("STOPPED: this is not a Pellworth lab project, so nothing was touched")


def gcloud(*args):
    r = subprocess.run(["gcloud", *args, "--quiet"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def alerts():
    out = gcloud("billing", "budgets", "list", f"--billing-account={billing}", "--format=value(name,displayName)")
    if out is None:
        return None
    return [line.split("\t")[0] for line in out.splitlines() if line.split("\t")[-1] == f"{project}-alert"]


def state():
    return gcloud("projects", "describe", project, "--format=value(lifecycleState)")


if state() == "DELETE_REQUESTED":
    sys.exit("Already shut down. Nothing left to do")
if not (LAB / "done.txt").exists() and sys.argv[1:] != ["--unfinished"]:
    sys.exit("STOPPED: session 6 is not finished, and afterwards there is no project to finish it in.\n"
             "Run check6.py first. If you want to stop here anyway, run: close.py --unfinished")

print("This shuts down your Pellworth project: Part Finder, the supplier, the stock file,\nthe identities, and everything the desk remembers about people.")
print("Your files in ~/pellworth-desk stay. You can bring the project back for 30 days, but not all of its data.")
if input("Type delete to go on: ").strip() != "delete":
    sys.exit("Nothing was deleted")

for name in alerts() or []:
    gcloud("billing", "budgets", "delete", name)
no_alert = alerts() == []
gcloud("billing", "projects", "unlink", project)
no_billing = gcloud("billing", "projects", "describe", project, "--format=value(billingEnabled)") == "False"
if no_billing:
    gcloud("projects", "delete", project)
gone = state() == "DELETE_REQUESTED"
if gone:
    gcloud("config", "unset", "project")

done = [(no_alert, "The budget alert is removed", "Remove the alert by hand, in Billing, Budgets and alerts"),
        (no_billing, "Billing is disconnected", "Wait a minute, then run close.py again"),
        (gone, "The project is shut down", "Wait a minute, then run close.py again")]
for ok, good, fix in done:
    print(f"PASS  {good}" if ok else f"TODO  {fix}")
print(f"\n{sum(ok for ok, _, _ in done)} of 3 closed")
