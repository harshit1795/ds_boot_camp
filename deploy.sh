#!/usr/bin/env bash
# deploy.sh — Google Cloud Run Deployment Script for Streamlit DS & ML Bootcamp
set -euo pipefail

PROJECT_ID="ds-bootcamp-harshitgola"
REGION="us-central1"
SERVICE_NAME="ds-bootcamp"
DOMAIN="ds.harshitgola.com"

echo "=== Deploying $SERVICE_NAME to Google Cloud Run ($REGION) in project $PROJECT_ID ==="

# Set active account & project
gcloud config set project "$PROJECT_ID"

# Build & Deploy to Cloud Run
gcloud run deploy "$SERVICE_NAME" \
  --source . \
  --project="$PROJECT_ID" \
  --region="$REGION" \
  --platform=managed \
  --allow-unauthenticated \
  --port=8080 \
  --memory=4Gi \
  --cpu=2 \
  --timeout=300 \
  --min-instances=0 \
  --max-instances=5 \
  --quiet

SERVICE_URL=$(gcloud run services describe "$SERVICE_NAME" --project="$PROJECT_ID" --region="$REGION" --format="value(status.url)")
echo "✅ Deployed successfully: $SERVICE_URL"

# Map custom domain if verified
echo "Attempting domain mapping for $DOMAIN..."
if gcloud beta run domain-mappings create \
  --service="$SERVICE_NAME" \
  --domain="$DOMAIN" \
  --region="$REGION" \
  --project="$PROJECT_ID" 2>/dev/null; then
  echo "✅ Custom domain $DOMAIN mapped successfully!"
else
  echo "ℹ️ Domain mapping requires domain verification in Google Search Console."
  echo "Verify ownership here: https://search.google.com/search-console/welcome?authuser=0&new_domain_name=$DOMAIN"
  echo "Once verified, run:"
  echo "  gcloud beta run domain-mappings create --service=$SERVICE_NAME --domain=$DOMAIN --region=$REGION --project=$PROJECT_ID"
fi

