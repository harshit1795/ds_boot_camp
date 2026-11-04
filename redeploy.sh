#!/usr/bin/env bash
# ==============================================================================
# redeploy.sh — End-to-End GCP Provisioning & Redeployment Action Command
# Data Analytics & Machine Learning Bootcamp | Harshit Gola
# ==============================================================================
set -euo pipefail

# Default Configuration
DEFAULT_PROJECT_ID="ds-bootcamp-harshitgola"
DEFAULT_REGION="us-central1"
DEFAULT_SERVICE_NAME="ds-bootcamp"
DEFAULT_DOMAIN="ds.harshitgola.com"

PROJECT_ID="${PROJECT_ID:-$DEFAULT_PROJECT_ID}"
REGION="${REGION:-$DEFAULT_REGION}"
SERVICE_NAME="${SERVICE_NAME:-$DEFAULT_SERVICE_NAME}"
DOMAIN="${DOMAIN:-$DEFAULT_DOMAIN}"
FULL_PROVISION=false
ACCOUNT=""

# Parse command line flags
while [[ $# -gt 0 ]]; do
  case "$1" in
    -p|--project)
      PROJECT_ID="$2"
      shift 2
      ;;
    -a|--account)
      ACCOUNT="$2"
      shift 2
      ;;
    -r|--region)
      REGION="$2"
      shift 2
      ;;
    -d|--domain)
      DOMAIN="$2"
      shift 2
      ;;
    --full-provision)
      FULL_PROVISION=true
      shift
      ;;
    -h|--help)
      echo "Usage: ./redeploy.sh [OPTIONS]"
      echo ""
      echo "Options:"
      echo "  -p, --project <ID>       GCP Project ID (default: $DEFAULT_PROJECT_ID)"
      echo "  -a, --account <EMAIL>    Google Account to authenticate/use"
      echo "  -r, --region <REGION>    GCP Region (default: $DEFAULT_REGION)"
      echo "  -d, --domain <DOMAIN>    Custom domain (default: $DEFAULT_DOMAIN)"
      echo "  --full-provision         Run full provisioning (create project, link billing, enable APIs)"
      echo "  -h, --help               Show this help message"
      exit 0
      ;;
    *)
      echo "Unknown option: $1"
      echo "Run ./redeploy.sh --help for usage instructions."
      exit 1
      ;;
  esac
done

echo "==================================================================="
echo "🚀 Streamlit DS & ML Bootcamp — Cloud Run Deployment Script"
echo "==================================================================="
echo "Target Project : $PROJECT_ID"
echo "Target Region  : $REGION"
echo "Service Name   : $SERVICE_NAME"
echo "Custom Domain  : $DOMAIN"
if [[ -n "$ACCOUNT" ]]; then
  echo "Google Account : $ACCOUNT"
fi
echo "==================================================================="

# 1. Switch or check Google Account
if [[ -n "$ACCOUNT" ]]; then
  echo "👉 Switching active account to $ACCOUNT..."
  if ! gcloud config set account "$ACCOUNT" 2>/dev/null; then
    echo "⚠️ Account $ACCOUNT not logged in locally. Initiating login..."
    gcloud auth login "$ACCOUNT"
    gcloud config set account "$ACCOUNT"
  fi
fi
CURRENT_ACCOUNT=$(gcloud config get-value account 2>/dev/null || echo "Unknown")
echo "👤 Active GCP Account: $CURRENT_ACCOUNT"

# 2. Full Provisioning: Create Project & Link Billing if requested
if [[ "$FULL_PROVISION" == true ]]; then
  echo ""
  echo "🛠️ Step 1/5: Provisioning GCP Project [$PROJECT_ID]..."
  if ! gcloud projects describe "$PROJECT_ID" &>/dev/null; then
    echo "Creating new GCP project: $PROJECT_ID..."
    gcloud projects create "$PROJECT_ID" --name="DS ML Bootcamp" --quiet
    echo "✅ Project created."
  else
    echo "ℹ️ Project $PROJECT_ID already exists."
  fi

  echo "💳 Step 2/5: Linking Active Billing Account..."
  BILLING_ID=$(gcloud billing accounts list --format="value(name)" --filter="open=true" 2>/dev/null | head -1 || true)
  if [[ -n "$BILLING_ID" ]]; then
    # Extract ID from billingAccounts/XXXX-XXXX-XXXX
    BILLING_ID_SHORT="${BILLING_ID##*/}"
    echo "Found open billing account: $BILLING_ID_SHORT"
    gcloud billing projects link "$PROJECT_ID" --billing-account="$BILLING_ID_SHORT" --quiet || true
    echo "✅ Billing linked."
  else
    echo "⚠️ No open billing account detected automatically. Please ensure billing is enabled for $PROJECT_ID in GCP Console."
  fi

  echo "🔌 Step 3/5: Enabling required Cloud APIs (Cloud Run, Cloud Build, Artifact Registry)..."
  gcloud services enable \
    run.googleapis.com \
    cloudbuild.googleapis.com \
    artifactregistry.googleapis.com \
    --project="$PROJECT_ID" --quiet
  echo "✅ APIs enabled."
fi

# Set active project
gcloud config set project "$PROJECT_ID" --quiet

# 3. Build & Deploy Container to Cloud Run
echo ""
echo "📦 Step 4/5: Building and deploying container to Cloud Run..."
echo "Allocating: 2 vCPU, 4 GiB RAM, Port 8080 (TensorFlow/PySpark requirements)..."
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
echo "✅ Deployed successfully! Direct URL: $SERVICE_URL"

# 4. Custom Domain Mapping
echo ""
echo "🌐 Step 5/5: Configuring Custom Domain Mapping [$DOMAIN]..."

# Check if domain mapping exists in project
EXISTING_MAPPING=$(gcloud beta run domain-mappings list --project="$PROJECT_ID" --region="$REGION" --filter="metadata.name=$DOMAIN" --format="value(metadata.name)" 2>/dev/null || true)

if [[ -n "$EXISTING_MAPPING" ]]; then
  echo "ℹ️ Domain mapping for $DOMAIN already registered in this project."
else
  echo "Creating domain mapping with --force-override..."
  if gcloud beta run domain-mappings create \
    --service="$SERVICE_NAME" \
    --domain="$DOMAIN" \
    --region="$REGION" \
    --project="$PROJECT_ID" \
    --force-override \
    --quiet 2>/dev/null; then
    echo "✅ Custom domain $DOMAIN mapped successfully!"
  else
    echo "⚠️ Automatic mapping prompt returned non-zero. Attempting delete-and-recreate sequence..."
    gcloud beta run domain-mappings delete --domain="$DOMAIN" --project="$PROJECT_ID" --region="$REGION" --quiet 2>/dev/null || true
    if gcloud beta run domain-mappings create \
      --service="$SERVICE_NAME" \
      --domain="$DOMAIN" \
      --region="$REGION" \
      --project="$PROJECT_ID" \
      --force-override \
      --quiet; then
      echo "✅ Custom domain $DOMAIN mapped successfully!"
    else
      echo "❌ Notice: If ownership verification is needed on a new Google account:"
      echo "   1. Open Google Search Console: https://search.google.com/search-console/welcome"
      echo "   2. Add user '$CURRENT_ACCOUNT' as Owner under Property 'harshitgola.com' -> Settings -> Users."
      echo "   3. Re-run: gcloud beta run domain-mappings create --service=$SERVICE_NAME --domain=$DOMAIN --region=$REGION --project=$PROJECT_ID --force-override --quiet"
    fi
  fi
fi

echo ""
echo "==================================================================="
echo "🎉 DEPLOYMENT SUMMARY"
echo "==================================================================="
echo "Direct URL    : $SERVICE_URL"
echo "Custom Domain : https://$DOMAIN"
echo "Hostinger DNS : Ensure CNAME 'ds' -> 'ghs.googlehosted.com.'"
echo "Status        : Complete"
echo "==================================================================="

