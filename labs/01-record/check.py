"""Session 1 check. It only reads, and prints no project IDs, billing IDs, addresses or tokens."""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

LAB = Path.home() / "pellworth-desk"
GEMINI_PLATFORM = "services/C7E2-9256-1C43"  # billing service ID, from Google's spend cap docs
APIS = {"run.googleapis.com", "cloudbuild.googleapis.com", "artifactregistry.googleapis.com",
        "billingbudgets.googleapis.com", "aiplatform.googleapis.com"}
if "PROJECT_ID" not in os.environ:
    sys.exit("Run this first: source ~/pellworth-desk/env.sh")
project, region, billing, run_sa, app_sa = (
    os.environ[k] for k in ("PROJECT_ID", "REGION", "BILLING_ACCOUNT", "RUN_SA", "APP_SA"))
passed = 0


def gcloud(*args):
    """The command's output, or None if it failed. A failure must never count as a pass."""
    r = subprocess.run(["gcloud", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else None


def as_json(*args):
    out = gcloud(*args, "--format=json")
    return json.loads(out) if out else {}


def fetch(url, token=None, **headers):
    """(status, parsed body). Status 0 means no answer at all."""
    if token:
        headers["Authorization"] = f"Bearer {token}"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        return e.code, {}
    except (OSError, ValueError):
        return 0, {}


def report(ok, good, bad, fix):
    global passed
    passed += bool(ok)
    print(f"PASS  {good}" if ok else f"TODO  {bad}\n      {fix}")


info = as_json("projects", "describe", project)
paid = gcloud("billing", "projects", "describe", project, "--format=value(billingEnabled)")
report(info.get("lifecycleState") == "ACTIVE" and paid == "True",
       "The project is active and billing is linked", "The project or its billing is missing",
       "Run rebuild.sh again")

on = set((gcloud("services", "list", "--enabled", f"--project={project}", "--format=value(config.name)") or "").split())
report(APIS <= on, "The products are on, Gemini included",
       "Still off: " + ", ".join(sorted(APIS - on)), "Run rebuild.sh again")

status, data = fetch(f"https://billingbudgets.googleapis.com/v1/billingAccounts/{billing}/budgets?pageSize=100",
                     gcloud("auth", "print-access-token"), **{"x-goog-user-project": project})
alert, cap = False, None
for b in data.get("budgets", []):
    f = b.get("budgetFilter", {})
    if f.get("projects") not in ([f"projects/{project}"], [f"projects/{info.get('projectNumber')}"]):
        continue
    state = b.get("spendCap", {}).get("outputState")
    if state and f.get("services") == [GEMINI_PLATFORM]:
        cap = state
    elif not state and f.get("creditTypesTreatment") == "EXCLUDE_ALL_CREDITS" and b.get("thresholdRules"):
        alert = True
unread = "" if status == 200 else f" (could not read your budgets: {status})"
report(alert, "A budget alert watches this project, before credits", "No budget alert" + unread, "Run rebuild.sh again")
report(cap in ("CONFIGURED", "ENFORCED"),
       "The Gemini spend cap is armed" + (", and is pausing Gemini right now" if cap == "ENFORCED" else ""),
       ("No Gemini spend cap for this project" if cap is None else f"The spend cap is not armed: {cap}") + unread,
       "Do the spend cap step again: this project, one service, Gemini Enterprise Agent Platform")

svc = as_json("run", "services", "describe", "partfinder", f"--project={project}", f"--region={region}")
url = svc.get("status", {}).get("url", "")
identity = svc.get("spec", {}).get("template", {}).get("spec", {}).get("serviceAccountName")
stranger = fetch(f"{url}/PW-100")[0] if url else 0
app_status, app_body = 0, {}
for _ in range(3 if url else 0):
    token = gcloud("auth", "print-identity-token", f"--impersonate-service-account={app_sa}",
                   f"--audiences={url}", "--include-email")
    app_status, app_body = fetch(f"{url}/PW-100", token) if token else (0, {})
    if app_status == 200:
        break
    time.sleep(10)
report(identity == run_sa and stranger == 403 and app_status == 200 and app_body.get("in_stock") is True,
       "Part Finder is back: it answers the app and refuses strangers",
       f"Part Finder is not right (app got {app_status}, stranger got {stranger})", "Run rebuild.sh again")

try:
    adk = subprocess.run([str(LAB / ".venv/bin/python"), "-c", "from importlib.metadata import version; print(version('google-adk'))"],
                         capture_output=True, text=True).stdout.strip()
except OSError:
    adk = ""
report(adk == "2.17.1" and os.environ.get("GOOGLE_CLOUD_PROJECT") == project, "ADK 2.17.1 is ready, and points at this project",
       f"ADK is not ready (found {adk or 'nothing'})", "Run rebuild.sh again, then source env.sh")


def lines(name):
    try:
        return [json.loads(x) for x in (LAB / name).read_text().splitlines()]
    except (OSError, ValueError):
        return []


talks, drafts = lines("record.jsonl"), lines("drafts.jsonl")
together = [t for t in talks if t["lookups"] and t["end"] == "answered"
            and sum(s["does"] == "returns" and "in_stock" in (s["result"] or {}) for s in t["steps"]) > 1]
report(together, "Two lookups in one step, both answered and on the record", "No question used two lookups at once",
       "Run the two-part question again")
asked = [(s, r) for t in talks for s, r in zip(t["steps"], t["steps"][1:]) if s.get("tool") == "draft_order" and s["does"] == "asks"]
big = [r for s, r in asked if isinstance(s["with"].get("quantity"), (int, float)) and s["with"]["quantity"] > 10]
report(big and all("refused" in (r.get("result") or {}) for r in big), "The order for 500 was refused by your code",
       "Gemini has not asked for the big order yet", "Run the order for 500 again")
made = [r for _, r in asked if (r.get("result") or {}).get("status")]
report(drafts and len(drafts) == len(made) and all(d["status"] == "waiting for a person" and 1 <= d["quantity"] <= 10 for d in drafts),
       "The small order is a draft, waiting for a person", "The drafts on file do not match the record" if drafts else "No draft yet",
       "Run the small order again" if not drafts else "Delete drafts.jsonl and record.jsonl, then ask the three questions again")

keys = [k for k in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "GOOGLE_APPLICATION_CREDENTIALS") if os.environ.get(k)]
key_files = [p for p in LAB.glob("*.json") if '"private_key"' in p.read_text(errors="ignore")]
report(not keys and not key_files, "No API key and no key file in use",
       "A key is lying around: " + ", ".join(keys + [p.name for p in key_files]), "Unset it or delete it")

print(f"\n{passed} of 10 ready")
print("\nYour numbers so far, safe to share:")
for t in talks:
    print(f"  {len(t['sent'])} model calls, tokens sent {t['sent']}, back {t['back']}"
          + (f", lookups {t['lookups'][0]:.2f} s {'one by one' if t['one_by_one'] else 'together'}" if t["lookups"] else "")
          + (", stopped by the limit" if t["end"] == "limit" else ""))
sys.exit(passed != 10)
