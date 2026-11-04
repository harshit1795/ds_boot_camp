# 📖 Cloud Deployment & Migration Cookbook

> **Application:** Data Analytics & Machine Learning Bootcamp (Streamlit)  
> **Author:** Harshit Gola  
> **Live Domain:** [https://ds.harshitgola.com](https://ds.harshitgola.com)  
> **Architecture:** Docker Container on Google Cloud Run (Fully Managed, Auto-scaling)

---

## ⚡ 1. Quick Action Commands

### Standard Redeployment (Current Project)
Whenever you make updates to the code, notebooks, or datasets:
```bash
./redeploy.sh
```

### Full Provisioning & Deployment to a NEW Google Account (3 Months Later)
When migrating to a brand-new Google Cloud account with a new project:
```bash
./redeploy.sh --full-provision -a new-account@gmail.com -p ds-bootcamp-newproject
```

---

## 🧭 2. Step-by-Step Guide for New Account Migration

Follow these exact steps when moving this app to a new Google Cloud account:

### Step 1: Sign in with the New Google Account
```bash
gcloud auth login new-account@gmail.com
gcloud config set account new-account@gmail.com
```

### Step 2: Run the Full Provisioning Script
The `./redeploy.sh` script automates all cloud setup:
```bash
./redeploy.sh --full-provision -p <NEW_PROJECT_ID> -a <NEW_ACCOUNT_EMAIL>
```
**What the script does automatically:**
1. Creates the new GCP project: `<NEW_PROJECT_ID>`
2. Detects and links your active GCP Billing Account
3. Enables required APIs (`run.googleapis.com`, `cloudbuild.googleapis.com`, `artifactregistry.googleapis.com`)
4. Builds the Docker container from `Dockerfile` with 2 vCPU & 4 GiB RAM (required for TensorFlow, PySpark, and SciPy)
5. Deploys the service to Cloud Run on port 8080 with `--allow-unauthenticated`
6. Overrides and binds the custom domain `ds.harshitgola.com` to the new service using `--force-override`

---

### Step 3: Delegate Domain Ownership to the New Account (Takes 30 Seconds)
Google Cloud requires that the GCP account deploying the domain mapping has verified ownership of `harshitgola.com` in Google Search Console. 

**You do NOT need to touch Hostinger DNS again** if you delegate ownership:
1. Open **[Google Search Console](https://search.google.com/search-console)** using your original verified account (`harshit.gola.off@gmail.com`).
2. Select property **`harshitgola.com`**.
3. In the left sidebar, click **Settings** ⚙️ → **Users and permissions**.
4. Click **Add User** (top right).
5. Enter your **new Google Cloud account email** and set the Role to **Owner**.
6. Click **Add**.

*Done! The new account now instantly inherits domain ownership for all subdomains without having to create new DNS TXT records.*

---

### Step 4: Hostinger DNS Settings (Permanent Reference)
Your Hostinger DNS record for `ds` **never needs to change**, because `ghs.googlehosted.com` is Google's universal edge entry point:

| Type | Name / Host | Target / Value | TTL |
|---|---|---|---|
| **CNAME** | `ds` | `ghs.googlehosted.com.` | 14400 (or default) |

*(If you ever need to re-verify root domain ownership, the TXT record at `@` is used: `google-site-verification=...`).*

---

### Step 5: SSL Certificate Issuance
When a custom domain mapping is created or reassigned:
* Google Cloud Run's automated Certificate Authority issues a free Google-managed SSL certificate.
* **Timeline:** Typically takes **5 to 15 minutes**.
* **During provisioning:** Visiting `https://ds.harshitgola.com` may show `ERR_CONNECTION_CLOSED` until the certificate is deployed across all Google edge nodes.
* **To check status in terminal:**
  ```bash
  gcloud beta run domain-mappings describe --domain=ds.harshitgola.com --region=us-central1
  ```
  Look for `type: Ready, status: 'True'`.

---

## ⚙️ 3. Resource & Container Architecture Reference

| Setting | Value | Rationale |
|---|---|---|
| **Port** | `8080` | Matched with Cloud Run standard and Dockerfile `EXPOSE 8080` |
| **CPU** | `2 vCPU` | Handles notebook parsing, concurrent Streamlit sessions, and ML model execution |
| **Memory** | `4 GiB` | Critical for importing TensorFlow, PySpark, NumPy, SciPy, and large pandas DataFrames |
| **Min Instances** | `0` | Scale to zero when idle (maximizes free-tier savings / reduces cost to ~$0) |
| **Max Instances** | `5` | Prevents runaway costs while handling spikes |
| **Timeout** | `300s` | Generous timeout for running intensive ML calculations |
| **Platform** | `managed` | Serverless container execution |

---

## 🗂️ 4. Useful Troubleshooting Commands

### View Live Container Logs
```bash
gcloud run services logs tail ds-bootcamp --region=us-central1
```

### Inspect Cloud Run Service Details
```bash
gcloud run services describe ds-bootcamp --region=us-central1
```

### Re-link Custom Domain Manually
```bash
gcloud beta run domain-mappings create \
  --service=ds-bootcamp \
  --domain=ds.harshitgola.com \
  --region=us-central1 \
  --force-override \
  --quiet
```

