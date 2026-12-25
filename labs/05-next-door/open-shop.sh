#!/usr/bin/env bash
# Puts the supplier online as its own private service. Safe to run again.
set -uo pipefail
cd "$HOME/pellworth-desk" && source ./env.sh || exit 1
LOG="$PWD/open-shop.log"
SHOP_SA="supplier-run@$PROJECT_ID.iam.gserviceaccount.com"
stop() { echo; echo "STOPPED: $1"; echo "Fix that, then run this script again. Details are in $LOG"; exit 1; }
try() {
  local times=$1 i; shift
  for i in $(seq "$times"); do
    "$@" >> "$LOG" 2>&1 && return 0
    [ "$i" -lt "$times" ] && sleep 10
  done
  return 1
}

echo "1 of 4  An identity of its own, with one role: use the AI products"
make_account() {
  gcloud iam service-accounts describe "$SHOP_SA" --project="$PROJECT_ID" \
    || gcloud iam service-accounts create supplier-run --project="$PROJECT_ID" --display-name="Supplier service"
}
try 6 make_account || stop "The supplier's identity was not created"
try 12 gcloud projects add-iam-policy-binding "$PROJECT_ID" --member="serviceAccount:$SHOP_SA" \
  --role=roles/aiplatform.user --condition=None --format=none || stop "The supplier may not use Gemini yet"

echo "2 of 4  Build and deploy, with the door locked (3 to 6 minutes)"
try 2 gcloud run deploy supplier --source supplier --project="$PROJECT_ID" --region="$REGION" --quiet \
  --service-account="$SHOP_SA" --no-allow-unauthenticated --max-instances=1 --memory=1Gi \
  --set-env-vars="GOOGLE_GENAI_USE_ENTERPRISE=TRUE,GOOGLE_CLOUD_PROJECT=$PROJECT_ID,GOOGLE_CLOUD_LOCATION=global" \
  || stop "The supplier was not deployed"

echo "3 of 4  Write its address on its card, and invite the technician app"
SHOP_URL=$(gcloud run services describe supplier --project="$PROJECT_ID" --region="$REGION" --format='value(status.url)' 2>> "$LOG")
[ -n "$SHOP_URL" ] || stop "The supplier has no address"
try 3 gcloud run services update supplier --project="$PROJECT_ID" --region="$REGION" --quiet \
  --update-env-vars="SERVICE_URL=$SHOP_URL" || stop "The address was not written on the card"
try 6 gcloud run services add-iam-policy-binding supplier --project="$PROJECT_ID" --region="$REGION" \
  --member="serviceAccount:$APP_SA" --role=roles/run.invoker --format=none || stop "The app was not let in"

echo "4 of 4  Wait until the door opens for the app"
for i in $(seq 30); do
  .venv/bin/python call.py --card >> "$LOG" 2>&1 && { echo; echo "OPEN. The supplier is online, and only the app can get in"; exit 0; }
  sleep 10
done
stop "The supplier is online but does not let the app in yet"
