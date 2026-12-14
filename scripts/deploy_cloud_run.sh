#!/usr/bin/env bash
# Deploy AuraRec Recommendation API + Demo UI to serverless Google Cloud Run (scale-to-zero)
# Co-located in us-west1 alongside AlloyDB Express & GCS Iceberg bucket.
#
# Usage:
#   ./scripts/deploy_cloud_run.sh
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:-pso-query-benchmark}"
REGION="${GCP_REGION:-us-west1}"
SERVICE_NAME="${CLOUD_RUN_SERVICE:-aurarec-api}"
CLUSTER_ID="${ALLOYDB_CLUSTER:-aurarec-express-v2}"
INSTANCE_ID="${ALLOYDB_INSTANCE:-aurarec-primary}"
DB_NAME="${DB_NAME:-aurarec}"
GCS_BUCKET="${GCS_BUCKET:-pso-query-benchmark-aurarec-usw1}"
SECRET_NAME="${DB_PASSWORD_SECRET:-aurarec-db-password}"
SA_NAME="aurarec-run-sa"
SA_EMAIL="${SA_NAME}@${PROJECT_ID}.iam.gserviceaccount.com"
GCLOUD_CONFIG="${GCLOUD_CONFIG:-default}"

export CLOUDSDK_METRICS_ENVIRONMENT="${CLOUDSDK_METRICS_ENVIRONMENT:+$CLOUDSDK_METRICS_ENVIRONMENT }datacloud.antigravity"

# Load DB_PASSWORD from .env.local if not set
if [[ -z "${DB_PASSWORD:-}" && -f ".env.local" ]]; then
  DB_PASSWORD=$(grep '^DB_PASSWORD=' .env.local | cut -d= -f2-)
fi

if [[ -z "${DB_PASSWORD:-}" ]]; then
  echo "Error: DB_PASSWORD must be set in env or .env.local" >&2
  exit 1
fi

echo "==> 1. Creating dedicated least-privilege Cloud Run service account (${SA_EMAIL})..."
if ! gcloud -q --configuration="${GCLOUD_CONFIG}" iam service-accounts describe "${SA_EMAIL}" --project="${PROJECT_ID}" >/dev/null 2>&1; then
  gcloud -q --configuration="${GCLOUD_CONFIG}" iam service-accounts create "${SA_NAME}" \
    --project="${PROJECT_ID}" \
    --display-name="AuraRec Cloud Run Serverless API"
  sleep 10
fi

for role in roles/alloydb.client roles/serviceusage.serviceUsageConsumer roles/aiplatform.user roles/storage.objectUser roles/secretmanager.secretAccessor; do
  gcloud -q --configuration="${GCLOUD_CONFIG}" projects add-iam-policy-binding "${PROJECT_ID}" \
    --member="serviceAccount:${SA_EMAIL}" \
    --role="${role}" \
    --condition=None >/dev/null
done

echo "==> 2. Storing DB password in Secret Manager (${SECRET_NAME})..."
if ! gcloud -q --configuration="${GCLOUD_CONFIG}" secrets describe "${SECRET_NAME}" --project="${PROJECT_ID}" >/dev/null 2>&1; then
  gcloud -q --configuration="${GCLOUD_CONFIG}" secrets create "${SECRET_NAME}" \
    --project="${PROJECT_ID}" \
    --replication-policy=automatic
fi
printf '%s' "${DB_PASSWORD}" | gcloud -q --configuration="${GCLOUD_CONFIG}" secrets versions add "${SECRET_NAME}" \
  --project="${PROJECT_ID}" \
  --data-file=- >/dev/null

INSTANCE_URI="projects/${PROJECT_ID}/locations/${REGION}/clusters/${CLUSTER_ID}/instances/${INSTANCE_ID}"
PUBLIC_DNS=$(gcloud -q --configuration="${GCLOUD_CONFIG}" alpha alloydb instances describe "${INSTANCE_ID}" \
  --project="${PROJECT_ID}" --cluster="${CLUSTER_ID}" --region="${REGION}" \
  --format="value(networkInfo.publicDnsName)" | sed 's/\.$//')

echo "==> 3. Building & deploying serverless Cloud Run service (${SERVICE_NAME}, min=0, max=10)..."
gcloud -q --configuration="${GCLOUD_CONFIG}" run deploy "${SERVICE_NAME}" \
  --project="${PROJECT_ID}" \
  --region="${REGION}" \
  --source=. \
  --service-account="${SA_EMAIL}" \
  --min-instances=0 \
  --max-instances=10 \
  --memory=1Gi \
  --cpu=1 \
  --timeout=120 \
  --concurrency=40 \
  --allow-unauthenticated \
  --set-env-vars="\
APP_ENV=production,\
GCP_PROJECT_ID=${PROJECT_ID},\
GCP_REGION=${REGION},\
VERTEX_AI_LOCATION=global,\
GEMINI_VISION_MODEL=gemini-4-neon,\
GEMINI_IMAGE_MODEL=gemini-3.1-flash-lite-image,\
ALLOYDB_LLM_MODEL=gemini-4-neon,\
ALLOYDB_EMBEDDING_MODEL=gemini-embedding-2,\
ALLOYDB_CLUSTER=${CLUSTER_ID},\
ALLOYDB_INSTANCE=${INSTANCE_ID},\
ALLOYDB_INSTANCE_URI=${INSTANCE_URI},\
DB_HOST=${PUBLIC_DNS},\
DB_PORT=5432,\
DB_NAME=${DB_NAME},\
DB_USER=postgres,\
USE_ALLOYDB_CONNECTOR=true,\
GCS_BUCKET=${GCS_BUCKET},\
STORE_UPLOADED_PHOTOS=false,\
ENABLE_LIVE_WEATHER=true,\
ENABLE_SMART_BATCHING=true" \
  --set-secrets="DB_PASSWORD=${SECRET_NAME}:latest"

URL=$(gcloud -q --configuration="${GCLOUD_CONFIG}" run services describe "${SERVICE_NAME}" \
  --project="${PROJECT_ID}" --region="${REGION}" --format="value(status.url)")

echo ""
echo "=========================================================="
echo " AuraRec deployed (serverless scale-to-zero)!"
echo " Demo Studio UI : ${URL}/"
echo " OpenAPI / Docs : ${URL}/docs"
echo " Health Check   : ${URL}/api/v1/health"
echo "=========================================================="
