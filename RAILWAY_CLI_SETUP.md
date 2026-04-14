# Railway CLI Setup Guide

If you want to deploy using Railway CLI instead of the web dashboard, follow these steps.

## Prerequisites

- Railway CLI installed: `brew install railway`
- Logged in to Railway: `railway login`
- This repo cloned and current directory is the repo root

## Quick Setup (CLI Method)

### Step 1: Create a New Railway Project

```bash
# Create the project interactively
railway init

# Follow prompts:
# - Choose "Create a new project"
# - Name: datahubspecs-demo
# - Environment: production (or staging)
```

This creates a `.railway` directory with your project configuration.

### Step 2: Add PostgreSQL Service

```bash
# Add PostgreSQL database
railway add --name postgres postgres

# This provisions a PostgreSQL instance and sets DATABASE_URL automatically
```

### Step 3: Deploy

```bash
# Deploy from current directory
railway up

# Railway will:
# 1. Detect Dockerfile
# 2. Build Docker image
# 3. Deploy to Railway
# 4. Connect PostgreSQL
```

### Step 4: View Your App

```bash
# Open dashboard
railway open

# View logs
railway logs

# Get your service URL
railway status
```

---

## Manual Commands (Without Prompts)

If you already have a Railway project:

```bash
# Link existing project
railway link <project-id>

# Or set workspace and project
export RAILWAY_WORKSPACE=<workspace-id>
export RAILWAY_PROJECT=<project-id>

# Deploy
railway up

# View status
railway status

# View logs
railway logs -f

# Stop
railway down
```

---

## Environment Variables (CLI)

Set environment variables:

```bash
# Set a variable
railway variable set DATABASE_URL postgresql://...

# View all variables
railway variable list

# Delete a variable
railway variable delete DEBUG
```

---

## Deployment Modes

### Development
```bash
railway dev
```
Runs Railway services locally with hot reload.

### Production
```bash
railway up
```
Deploys to Railway cloud.

---

## Useful Commands

```bash
# List all projects
railway list

# View current project status
railway status

# View build logs
railway logs --service <service-name>

# SSH into a service
railway ssh --service <service-name>

# Restart a service
railway restart

# Redeploy latest
railway redeploy

# View deployment history
railway deployment list

# Rollback to previous deployment
railway down
```

---

## Troubleshooting

### Login Issues
```bash
railway logout
railway login
```

### Project Not Found
```bash
# List your projects
railway list

# Link existing project
railway link <project-id-from-list>
```

### Deployment Failing
```bash
# View detailed build logs
railway logs --service <service-name> -f

# Check variables are set
railway variable list

# Verify dockerfile exists
ls Dockerfile
```

### Database Not Connecting
```bash
# View DATABASE_URL
railway variable list | grep DATABASE_URL

# Test connection
psql $DATABASE_URL -c "SELECT 1"
```

---

## Local Development with Railway

### Run Locally with Railway Variables

```bash
# Start local development with Railway environment
railway dev

# Or run a specific command with Railway variables
railway run python -m src.server
```

### Test Production Build Locally

```bash
# Build Docker image locally
docker build -t datahubspecs .

# Run with Railway-like environment
docker run -e DATABASE_URL="sqlite:///./datahub.db" -p 5000:5000 datahubspecs
```

---

## CI/CD Integration

### Deploy on Git Push

You can set up Railway to auto-deploy on GitHub pushes:

1. Link your GitHub repo: `railway link --github`
2. Enable auto-deploy in Railway dashboard
3. Every push to main auto-deploys

Or use Railway's GitHub Action:

```yaml
# .github/workflows/deploy.yml
name: Deploy to Railway

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: denrase/railway-deploy@main
        env:
          RAILWAY_TOKEN: ${{ secrets.RAILWAY_TOKEN }}
          RAILWAY_PROJECT_ID: ${{ secrets.RAILWAY_PROJECT_ID }}
```

---

## Scaling

```bash
# Scale to multiple replicas
railway scale --replicas 3

# View current scaling
railway status
```

---

## Monitoring

### View Real-time Logs
```bash
railway logs -f
```

### View Metrics
```bash
railway status
# Shows CPU, memory, deployments
```

### Set Up Alerts
Use Railway dashboard to configure alerts for:
- Deployment failures
- High CPU/memory
- Service crashes

---

## Additional Resources

- Railway CLI Docs: https://docs.railway.app/reference/cli-api
- Railway Dashboard: https://railway.app
- Get Help: `railway --help`

---

## Example: Complete Setup in One Go

```bash
# Navigate to project
cd /Users/harrydekoning/IdeaProjects/datahubspecs

# Create new project
railway init

# Add database
railway add --name postgres postgres

# Deploy
railway up

# Open dashboard
railway open

# View logs
railway logs -f
```

That's it! Your app is now on Railway.
