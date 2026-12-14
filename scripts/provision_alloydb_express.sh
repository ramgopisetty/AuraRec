#!/usr/bin/env bash
# Reproducible provisioning script for AuraRec on AlloyDB Express (PostgreSQL 18)
# Usage:
#   DB_PASSWORD="your-strong-password" ./scripts/provision_alloydb_express.sh
set -euo pipefail

PROJECT_ID="${GCP_PROJECT_ID:-pso-query-benchmark}"
REGION="${GCP_REGION:-us-west1}"   # Supported US preview region for AlloyDB Express
CLUSTER_ID="${ALLOYDB_CLUSTER:-aurarec-express}"
INSTANCE_ID="${ALLOYDB_INSTANCE:-aurarec-primary}"
DB_NAME="${DB_NAME:-aurarec}"
MY_IP="${AUTHORIZED_CIDR:-$(curl -s --max-time 5 https://checkip.amazonaws.com)/32}"
GCLOUD_CONFIG="${GCLOUD_CONFIG:-default}"

if [[ -z "${DB_PASSWORD:-}" ]]; then
  echo "Error: set DB_PASSWORD environment variable (or source .env.local)" >&2
  exit 1
fi

export CLOUDSDK_METRICS_ENVIRONMENT="${CLOUDSDK_METRICS_ENVIRONMENT:+$CLOUDSDK_METRICS_ENVIRONMENT }datacloud.antigravity"

echo "==> 1. Enabling required APIs on ${PROJECT_ID}..."
gcloud -q --configuration="${GCLOUD_CONFIG}" services enable \
  alloydb.googleapis.com \
  aiplatform.googleapis.com \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  storage.googleapis.com \
  secretmanager.googleapis.com \
  --project="${PROJECT_ID}"

echo "==> 2. Creating AlloyDB Express cluster (${CLUSTER_ID}, PostgreSQL 18) in ${REGION}..."
gcloud -q --configuration="${GCLOUD_CONFIG}" alpha alloydb clusters create "${CLUSTER_ID}" \
  --project="${PROJECT_ID}" \
  --region="${REGION}" \
  --database-version=POSTGRES_18 \
  --enable-express \
  --password="${DB_PASSWORD}"

echo "==> 3. Creating 1-vCPU Express primary instance (${INSTANCE_ID}) with AI + Iceberg + ScaNN flags..."
gcloud -q --configuration="${GCLOUD_CONFIG}" alpha alloydb instances create "${INSTANCE_ID}" \
  --project="${PROJECT_ID}" \
  --cluster="${CLUSTER_ID}" \
  --region="${REGION}" \
  --instance-type=PRIMARY \
  --cpu-count=1 \
  --enable-public-dns \
  --authorized-external-networks="${MY_IP}" \
  --labels=app=aurarec,hackathon=alloydb-express \
  --database-flags="\
google_columnar_engine.enabled=on,\
google_columnar_engine.enable_iceberg_reads=on,\
google_ml_integration.enable_model_support=on,\
google_ml_integration.enable_ai_query_engine=on,\
google_ml_integration.enable_preview_ai_functions=on,\
google_ml_integration.enable_ai_function_acceleration=on,\
google_ml_integration.enable_faster_embedding_generation=on,\
alloydb.iam_authentication=on,\
scann.enable_inline_filtering=on"

echo "==> 4. Granting Vertex AI User role to AlloyDB service agent..."
PROJECT_NUMBER=$(gcloud -q --configuration="${GCLOUD_CONFIG}" projects describe "${PROJECT_ID}" --format="value(projectNumber)")
gcloud -q --configuration="${GCLOUD_CONFIG}" projects add-iam-policy-binding "${PROJECT_ID}" \
  --member="serviceAccount:service-${PROJECT_NUMBER}@gcp-sa-alloydb.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user" \
  --condition=None

echo "==> 5. Public DNS endpoint:"
gcloud -q --configuration="${GCLOUD_CONFIG}" alpha alloydb instances describe "${INSTANCE_ID}" \
  --project="${PROJECT_ID}" \
  --cluster="${CLUSTER_ID}" \
  --region="${REGION}" \
  --format="value(networkInfo.publicDnsName)"

echo "Done! Next run: .venv/bin/python scripts/init_db.py"
