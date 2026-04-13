# Railway Deployment Guide

This guide walks you through deploying DataHub Specs on Railway.

## What's Configured

✅ **Single Docker container** - Frontend built and served from FastAPI backend  
✅ **PostgreSQL database** - Automatic Railway integration  
✅ **Environment variables** - Pre-configured for Railway  
✅ **Health checks** - Built into Dockerfile  
✅ **CORS configuration** - Allows frontend-to-backend communication  

## Prerequisites

- [Railway account](https://railway.app)
- GitHub repository connected to Railway
- GitHub CLI or web interface access

## Step 1: Create a Railway Project

1. Go to [railway.app](https://railway.app)
2. Click **New Project**
3. Select **Deploy from GitHub repo**
4. Connect your GitHub account (if not already connected)
5. Select the `datahubspecs` repository

## Step 2: Add PostgreSQL Database

1. In your Railway project dashboard
2. Click **Add Service** → **Database** → **PostgreSQL**
3. Railway will provision a PostgreSQL instance
4. The `DATABASE_URL` environment variable will be **automatically injected**

## Step 3: Configure Environment Variables

Railway automatically detects environment variables from:
1. The `DATABASE_URL` from PostgreSQL (auto-injected)
2. The `PORT` variable (Railway sets this automatically)

You can add additional variables in the Railway dashboard if needed:

1. Go to your service settings
2. Click **Variables**
3. Add:
   ```
   SERVER_HOST=0.0.0.0
   DEBUG=False
   MAX_FILE_SIZE=5368709120
   REQUEST_TIMEOUT=600
   CHUNK_SIZE=50000
   ```

## Step 4: Deploy

Once connected, Railway automatically:
1. Detects the `Dockerfile` in your root directory
2. Builds the Docker image (Frontend + Backend)
3. Deploys the container
4. Exposes it on Railway's domain

**First deploy takes ~5-10 minutes.**

## Step 5: Verify Deployment

Check the health endpoint:
```bash
curl https://your-railway-app.up.railway.app/health
```

Expected response:
```json
{
  "status": "ok",
  "service": "datahub-specs",
  "version": "0.1.0"
}
```

Access the frontend:
```
https://your-railway-app.up.railway.app
```

## How It Works

### Build Process
1. **Frontend stage**: Node.js builds React app with Vite → `frontend/dist`
2. **Backend stage**: Python with built frontend → `src/static`
3. **Runtime**: FastAPI serves static frontend + REST API

### Architecture
```
Railway Domain (e.g., datahubspecs.up.railway.app)
    ├── Static Frontend (React) → /
    ├── API Endpoints → /validate, /schema, /rules
    └── PostgreSQL (automatic via SERVICE_URL)
```

### Frontend-to-Backend Communication
The frontend is built with API calls to relative paths:
- Development: `http://localhost:5000/api/*`
- Production: `https://your-railway-app.up.railway.app/*`

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | *(auto from PostgreSQL)* | PostgreSQL connection string |
| `SERVER_HOST` | `0.0.0.0` | Server host (keep as-is for Railway) |
| `SERVER_PORT` | `5000` | Server port (Railway overrides with `PORT` env var) |
| `DEBUG` | `False` | Debug mode (set to `True` only for development) |
| `MAX_FILE_SIZE` | `5368709120` | Max upload size in bytes (5GB) |
| `REQUEST_TIMEOUT` | `600` | Request timeout in seconds (10 minutes) |
| `CHUNK_SIZE` | `50000` | Rows to process at once |

## Troubleshooting

### Build Fails
Check Railway logs:
1. Go to **Deployments** tab
2. Click the failed deployment
3. View **Build Logs**

Common issues:
- Missing `package.json` → Verify frontend files exist
- Python dependency errors → Check `pyproject.toml`
- Node version issues → Dockerfile uses Node 18 (Alpine)

### Database Connection Fails
1. Verify PostgreSQL service is running in Railway
2. Check `DATABASE_URL` environment variable is set
3. View service logs for connection errors

### Frontend Shows "Cannot GET /"
1. Verify `frontend/dist` exists after build
2. Check `Dockerfile` COPY commands are correct
3. Ensure vite build outputs to `src/static`

### API 500 Errors
1. Check Railway logs: **Services** → **Logs**
2. Verify database is connected
3. Check environment variables are set correctly

## Updating Your Deployment

### Push Changes to GitHub
```bash
git add .
git commit -m "Updates for Railway deployment"
git push origin main
```

Railway automatically detects the push and redeploys.

### Manual Redeploy
1. Go to Railway dashboard
2. Click **Services** → your service
3. Click **Redeploy** (top right)

## Local Testing Before Deployment

### Build Docker Image Locally
```bash
docker build -t datahubspecs .
```

### Run Locally
```bash
docker run -e DATABASE_URL="postgresql://user:pass@localhost/datahub" \
           -e DEBUG=True \
           -p 5000:5000 \
           datahubspecs
```

Then visit `http://localhost:5000`

## Cost Estimate (Railway)

- **Compute**: ~$5-10/month for small app
- **PostgreSQL**: ~$15/month (or free tier with limits)
- **Total**: ~$20-25/month

Railway offers a $5/month free tier credit.

## Next Steps

1. ✅ Push code to GitHub
2. ✅ Connect to Railway
3. ✅ Verify deployment
4. ✅ Test API endpoints
5. ✅ Share public URL

## Support

- Railway Docs: https://docs.railway.app
- FastAPI Docs: https://fastapi.tiangolo.com
- React Docs: https://react.dev
