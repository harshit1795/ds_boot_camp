# Python Data Science and Machine Learning Bootcamp

An interactive Streamlit web application showcasing notebook walkthroughs, exercises, capstone projects, and machine learning models for the Data Analytics & Machine Learning Bootcamp.

---

## 🚀 Live Application

- **Custom Domain:** [https://ds.harshitgola.com](https://ds.harshitgola.com)
- **Direct Cloud Run URL:** [https://ds-bootcamp-451724161550.us-central1.run.app](https://ds-bootcamp-451724161550.us-central1.run.app)

---

## ⚡ Deployment & Action Commands

### Quick Redeploy
To update the live application after making code or notebook changes:
```bash
./redeploy.sh
```

### Full Provisioning & Migration (New GCP Account / Project)
To deploy to a brand-new Google Cloud account (e.g. 3 months later):
```bash
./redeploy.sh --full-provision -a new-account@gmail.com -p new-project-id
```

For complete step-by-step instructions, domain delegation, troubleshooting, and architectural specifications, see the **[Deployment Cookbook](DEPLOYMENT_COOKBOOK.md)**.

---

## ☁️ Google Cloud Architecture

- **Platform:** Google Cloud Run (Fully Managed Serverless Container)
- **Project:** `ds-bootcamp-harshitgola`
- **Region:** `us-central1`
- **Account:** `harshit.gola.off@gmail.com`
- **Service Name:** `ds-bootcamp`
- **Specs:** 2 vCPU, 4 GiB Memory, Port 8080 (TensorFlow & PySpark support)
- **Scaling:** 0 to 5 instances (scales to zero when idle for maximum cost efficiency)
- **Domain Mapping:** `ds.harshitgola.com` via Hostinger CNAME `ghs.googlehosted.com.`
