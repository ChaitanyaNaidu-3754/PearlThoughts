# Deployment Guide

## Overview
This repository contains a full-stack deployment setup with:
- **Frontend**: React app deployed to GitHub Pages
- **Backend**: Python serverless API on Vercel Functions
- **CMS**: Strapi with IaC templates (Terraform for Fly/Render, Pulumi for Docker image building)

## Quick Deploy Steps

### 1. Frontend → GitHub Pages

Update `frontend/package.json` homepage:
```json
"homepage": "https://<YOUR_GITHUB_USERNAME>.github.io/<YOUR_REPO_NAME>"
```

Commit and push to `main` or `master`. The GitHub Actions workflow will automatically build `frontend` and deploy to GitHub Pages.

### 2. Backend → Vercel Functions

Install Vercel CLI:
```bash
npm i -g vercel
```

Deploy from `deployment/vercel`:
```bash
cd deployment/vercel
vercel --prod
```

After deployment, note the function URL (e.g., `https://<project>.vercel.app/api/predict`).

Update `frontend/.env.production`:
```
REACT_APP_API_URL=https://<project>.vercel.app/api/predict
```

### 3. Strapi Deployment

#### Option A: Fly (Terraform)
```bash
export FLY_API_TOKEN=<your-token>
cd strapi/terraform/fly
terraform init
terraform apply
```

#### Option B: Render (Terraform)
```bash
export RENDER_API_KEY=<your-key>
cd strapi/terraform/render
terraform init
terraform apply -var="repo_url=https://github.com/<user>/<repo>" -var="dockerfile_path=strapi/Dockerfile"
```

#### Option C: Local Docker (no cloud signup required)
```bash
docker build -t my-strapi ./strapi
docker run -p 1337:1337 -e DATABASE_CLIENT=sqlite -e DATABASE_FILENAME=./data/data.db my-strapi
```

## Backend API Usage

POST to `/api/predict` with CSV:
```bash
curl -X POST https://<vercel-url>/api/predict \
  -H "Content-Type: text/csv" \
  --data-binary @data.csv
```

Response includes:
- Summary statistics
- Base64-encoded EDA charts (histograms)
- Optional model metrics (classification or regression)

## Serverless Optimizations

- `matplotlib.use('Agg')` prevents display backend issues
- Model cached globally to reuse on warm invocations
- RandomForest with 50 trees (tuned for fast execution)
- Features: CSV upload, EDA, predictions, visualization

## Directory Structure
```
.
├── deployment/vercel/
│   ├── api/predict.py
│   ├── requirements.txt
│   └── vercel.json
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   └── .env.production
├── strapi/
│   ├── Dockerfile
│   ├── terraform/
│   │   ├── fly/
│   │   └── render/
│   └── pulumi/
├── .github/workflows/
│   └── deploy-gh-pages.yml
└── README-DEPLOYMENT.md
```

## Notes
- No credit card required for GitHub Pages, Vercel free tier, or local deployment
- Fly/Render may require signup; use local Docker fallback if needed
- Package size constraints on Vercel; consider trimming dependencies if needed
- All code uses free/open-source tools
