#!/usr/bin/env bash
# Rebuilds Pellworth's safe project, its Part Finder service and the agent library in one go.
# Safe to run again: it skips whatever is already there. Nothing it creates costs money while idle.
set -uo pipefail
LAB="$HOME/pellworth-desk"
LOG="$LAB/rebuild.log"
mkdir -p "$LAB/partfinder" && cd "$LAB" || exit 1
# Forget any other project this terminal was using, then load this one.
unset PROJECT_ID BILLING_ACCOUNT
touch env.sh && source ./env.sh

say()  { echo; echo "== $1"; }
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
# try TIMES COMMAND...: a new account or API can take a minute to exist everywhere, so ask again.
try() {
  local times=$1 i; shift
  for i in $(seq "$times"); do
    "$@" >> "$LOG" 2>&1 && return 0
    [ "$i" -lt "$times" ] && sleep 10
  done
  return 1
}

say "1 of 8  Who and what pays"
echo "Signed in as $(gcloud config get-value account 2>/dev/null)"
read -r -p "Is that your personal account? Type y or n: " yes
[ "$yes" = "y" ] || stop "Switch to a browser profile with your personal account"
if [ -z "${BILLING_ACCOUNT:-}" ]; then
  ids=(); names=()
  while IFS=$'\t' read -r id name; do
    [ -n "$id" ] && ids+=("${id#billingAccounts/}") && names+=("$name")
  done < <(gcloud billing accounts list --filter=open=true --format='value(name,displayName)' 2>> "$LOG")
  [ "${#ids[@]}" -gt 0 ] || stop "No open billing account found. Create one in the billing console"
  for i in "${!ids[@]}"; do echo "  $((i + 1))) ${names[$i]}"; done
  read -r -p "Which billing account is your personal one? Type its number: " n
  [[ "$n" =~ ^[1-9][0-9]*$ ]] && [ "$n" -le "${#ids[@]}" ] || stop "That number is not on the list"
  BILLING_ACCOUNT="${ids[$((n - 1))]}"
fi

say "2 of 8  Project, billing, region"
state=""
[ -n "${PROJECT_ID:-}" ] && state=$(gcloud projects describe "$PROJECT_ID" --format='value(lifecycleState)' 2>> "$LOG")
if [ -z "${PROJECT_ID:-}" ] || [ "$state" = "DELETE_REQUESTED" ]; then
  PROJECT_ID="pellworth-desk-$(openssl rand -hex 3)"; state=""
fi
cat > env.sh <<EOF
export PROJECT_ID=$PROJECT_ID
export REGION=asia-southeast1
export BILLING_ACCOUNT=$BILLING_ACCOUNT
export BUCKET=$PROJECT_ID-stock
export RUN_SA=partfinder-run@$PROJECT_ID.iam.gserviceaccount.com
export APP_SA=partfinder-app@$PROJECT_ID.iam.gserviceaccount.com
# ADK reads these three: use Google Cloud with your sign-in, in this project.
export GOOGLE_GENAI_USE_ENTERPRISE=TRUE
export GOOGLE_CLOUD_PROJECT=$PROJECT_ID
export GOOGLE_CLOUD_LOCATION=global
EOF
source ./env.sh
[ "$state" = "ACTIVE" ] || try 1 gcloud projects create "$PROJECT_ID" --name="Pellworth Desk" \
  || stop "The project was not created"
try 1 gcloud config set project "$PROJECT_ID" || stop "The project was not selected"
try 1 gcloud config set run/region "$REGION" || stop "The region was not set"
try 3 gcloud billing projects link "$PROJECT_ID" --billing-account="$BILLING_ACCOUNT" \
  || stop "Billing was not linked"

say "3 of 8  Switch on the products (1 to 2 minutes)"
try 3 gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com \
  billingbudgets.googleapis.com iam.googleapis.com iamcredentials.googleapis.com \
  storage.googleapis.com aiplatform.googleapis.com || stop "The products were not switched on"

say "4 of 8  Budget alert"
have_alert() {
  gcloud billing budgets list --billing-account="$BILLING_ACCOUNT" --format='value(displayName)' 2>> "$LOG" \
    | grep -qx "$PROJECT_ID-alert"
}
# 8 is in your billing currency. Credits are left out, so they cannot hide the spending.
make_alert() {
  have_alert || gcloud billing budgets create --billing-account="$BILLING_ACCOUNT" \
    --display-name="$PROJECT_ID-alert" --budget-amount=8 --calendar-period=month \
    --filter-projects="projects/$PROJECT_ID" --credit-types-treatment=exclude-all-credits \
    --threshold-rule=percent=0.5 --threshold-rule=percent=0.9 \
    --threshold-rule=percent=1.0,basis=forecasted-spend
}
try 12 make_alert || stop "The budget alert was not created"

say "5 of 8  Two identities and a private stock file"
ME=$(gcloud config get-value account 2>/dev/null)
make_account() {
  gcloud iam service-accounts describe "$1@$PROJECT_ID.iam.gserviceaccount.com" \
    || gcloud iam service-accounts create "$1" --display-name="$2"
}
try 6 make_account partfinder-run "Part Finder service" || stop "The service identity was not created"
try 6 make_account partfinder-app "Technician app" || stop "The app identity was not created"
try 12 gcloud iam service-accounts add-iam-policy-binding "$APP_SA" --member="user:$ME" \
  --role=roles/iam.serviceAccountTokenCreator --format=none || stop "You cannot test as the app yet"
cat > stock.json <<'END_OF_STOCK'
{
  "PW-100": {"quantity": 42, "arrives_in_days": 1},
  "PW-200": {"quantity": 7, "arrives_in_days": 1},
  "PW-300": {"quantity": 0},
  "PW-400": {"quantity": 15, "arrives_in_days": 2}
}
END_OF_STOCK
make_bucket() {
  gcloud storage buckets describe "gs://$BUCKET" --format='value(name)' \
    || gcloud storage buckets create "gs://$BUCKET" --location="$REGION" \
         --uniform-bucket-level-access --public-access-prevention
}
try 6 make_bucket || stop "The private bucket was not created"
try 6 gcloud storage cp stock.json "gs://$BUCKET/stock.json" || stop "The stock file was not copied"
try 12 gcloud storage buckets add-iam-policy-binding "gs://$BUCKET" --member="serviceAccount:$RUN_SA" \
  --role=roles/storage.objectViewer --format=none || stop "Part Finder may not read the stock file yet"

say "6 of 8  Part Finder (3 to 5 minutes, a good time to set your spend cap)"
cat > partfinder/Dockerfile <<'END_OF_DOCKERFILE'
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1
WORKDIR /app
COPY main.py .
CMD ["python", "main.py"]
END_OF_DOCKERFILE
cat > partfinder/main.py <<'END_OF_APP'
"""Part Finder: is this part in stock? Writes one line of JSON to the logs for every answer."""
import json
import os
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REVISION = os.environ.get("K_REVISION", "local")  # Cloud Run fills this in
TOKEN_URL = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token"
PROJECT = os.environ.get("PROJECT_ID", "")
STOCK_URL = f"https://storage.googleapis.com/storage/v1/b/{os.environ.get('BUCKET', '')}/o/stock.json?alt=media"


def fetch(url, headers):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=10) as r:
        return json.load(r)


def load_stock():
    # Google hands the service a short-lived token for whichever identity it runs as.
    token = fetch(TOKEN_URL, {"Metadata-Flavor": "Google"})["access_token"]
    return fetch(STOCK_URL, {"Authorization": f"Bearer {token}"})


def log(severity, message, trace, **fields):
    # One JSON object per line. Cloud Logging turns each field into something you can search.
    line = {"severity": severity, "message": message, **fields}
    if PROJECT and trace:
        line["logging.googleapis.com/trace"] = f"projects/{PROJECT}/traces/{trace}"
    print(json.dumps(line), flush=True)


def answer(part, trace):
    if not part:
        return 200, {"service": "Part Finder"}
    try:
        stock = load_stock()
        if part not in stock:
            log("WARNING", "unknown part", trace, part=part)
            return 404, {"error": "unknown part"}
        item = stock[part]
        body = {"part": part, "in_stock": item["quantity"] > 0, "arrives_in_days": item.get("arrives_in_days")}
    except urllib.error.HTTPError as e:
        log("ERROR", "failed", trace, part=part, why=f"stock file refused: {e.code}")
        return 500, {"error": "something broke"}  # visitors get no details, the logs do
    except Exception as e:
        log("ERROR", "failed", trace, part=part, why=f"{type(e).__name__}: {e}")
        return 500, {"error": "something broke"}
    log("INFO", "answered", trace, part=part)
    return 200, body


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        trace = self.headers.get("X-Cloud-Trace-Context", "").split("/")[0]
        status, body = answer(self.path.strip("/").upper(), trace)
        body["served_by"] = REVISION
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # the default of 5 drops visitors when many arrive at once


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    Server(("0.0.0.0", port), Handler).serve_forever()
END_OF_APP
deploy() {
  gcloud run deploy partfinder --source partfinder --project="$PROJECT_ID" --region="$REGION" --quiet \
    --service-account="$RUN_SA" --set-env-vars="BUCKET=$BUCKET,PROJECT_ID=$PROJECT_ID" \
    --no-allow-unauthenticated --max-instances=2
}
if ! try 1 deploy; then
  echo "The first build was refused. Giving the builder its role, then trying again."
  NUMBER=$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)' 2>> "$LOG")
  try 6 gcloud projects add-iam-policy-binding "$PROJECT_ID" --role=roles/run.builder --condition=None \
    --member="serviceAccount:$NUMBER-compute@developer.gserviceaccount.com" --format=none \
    || stop "The builder did not get its role"
  sleep 60
  try 2 deploy || stop "Part Finder was not deployed"
fi
try 6 gcloud run services add-iam-policy-binding partfinder --project="$PROJECT_ID" --region="$REGION" \
  --member="serviceAccount:$APP_SA" --role=roles/run.invoker --format=none || stop "The app was not let in"

say "7 of 8  The agent library, one exact version"
ADK=2.17.1
have_adk() { .venv/bin/python -c "from importlib.metadata import version as v; assert v('google-adk') == '$ADK'"; }
get_adk() { have_adk || { python3 -m venv .venv && .venv/bin/pip install -q "google-adk==$ADK" && have_adk; }; }
try 3 get_adk || stop "The agent library was not installed. It needs Python 3.11 or newer"
echo "google-adk $ADK is ready"

say "8 of 8  Ask Part Finder one question, as the technician app"
URL=$(gcloud run services describe partfinder --project="$PROJECT_ID" --region="$REGION" --format='value(status.url)' 2>> "$LOG")
for i in $(seq 30); do
  ID_TOKEN=$(gcloud auth print-identity-token --impersonate-service-account="$APP_SA" \
    --audiences="$URL" --include-email 2>> "$LOG")
  answer=$(curl -sf -H "Authorization: Bearer $ID_TOKEN" "$URL/PW-100") && break
  answer=""; sleep 10
done
[ -n "$answer" ] || stop "Part Finder is up but did not answer the app"
echo "$answer"
echo
echo "REBUILT. In this terminal, now run: source ~/pellworth-desk/env.sh"
