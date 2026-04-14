# Demo Environment Guide

This guide shows you how to test the Railway deployment locally and via Railway CLI.

## Quick Start Options

You have **3 ways** to test/deploy:

| Option | Time | Best For | Requires |
|--------|------|----------|----------|
| **Local Docker Demo** | 5 min | Testing locally | Docker |
| **Railway CLI** | 10 min | Direct Railway deployment | Railway CLI |
| **Railway Dashboard** | 15 min | Full control + UI | Web browser |

---

## Option 1: Local Docker Demo (Recommended First)

### What It Does
- Runs everything locally with PostgreSQL
- Tests the full stack without uploading to Railway
- Good for verification before real deployment

### Steps

#### 1. Run the Setup Script
```bash
cd /Users/harrydekoning/IdeaProjects/datahubspecs
./DEMO_SETUP.sh
```

This will:
1. Build the Docker image
2. Start PostgreSQL container
3. Start the application container
4. Wait for services to be ready
5. Test the health endpoint

#### 2. Access Your Local App

**Frontend:**
```
http://localhost:5000
```

**API Documentation:**
```
http://localhost:5000/docs
```

**Health Check:**
```bash
curl http://localhost:5000/health
```

#### 3. Test the API

**Upload a file for validation:**
```bash
curl -X POST http://localhost:5000/validate \
  -F "file=@test.csv" \
  -F "schema_name=demo_schema"
```

**View validation results:**
```bash
curl http://localhost:5000/validate/xyz123
```

**List schemas:**
```bash
curl http://localhost:5000/schemas
```

#### 4. View Logs

```bash
# Follow logs in real-time
docker-compose logs -f

# View specific service logs
docker-compose logs -f datahubspecs
docker-compose logs -f postgres
```

#### 5. Stop the Demo

```bash
docker-compose down -v
```

---

## Option 2: Railway CLI Deployment

### Prerequisites

```bash
# Install Railway CLI (if not already installed)
brew install railway

# Login to Railway
railway login
```

### Quick Deployment Steps

#### 1. Create Railway Project
```bash
cd /Users/harrydekoning/IdeaProjects/datahubspecs

# Initialize new project (interactive)
railway init

# Choose:
# - "Create a new project"
# - Name: datahubspecs-demo
# - Environment: production
```

#### 2. Add PostgreSQL Database
```bash
# Add PostgreSQL service
railway add --name postgres postgres

# Railway automatically sets DATABASE_URL
```

#### 3. Deploy
```bash
# Deploy to Railway
railway up

# This will:
# 1. Build Docker image
# 2. Upload to Railway
# 3. Deploy container
# 4. Connect database
# 5. Start service
```

#### 4. Monitor Deployment
```bash
# View live logs
railway logs -f

# Check status
railway status

# Open dashboard
railway open
```

#### 5. Access Your App
```bash
# Get service URL
railway status

# Then visit: https://<your-railway-url>
```

#### 6. Test the Deployment
```bash
# Health check
curl https://<your-railway-url>/health

# Open in browser
open https://<your-railway-url>
```

### Useful Railway CLI Commands

```bash
# View all projects
railway list

# Link existing project
railway link <project-id>

# View current project
railway status

# View environment variables
railway variable list

# Set a variable
railway variable set KEY=VALUE

# View logs
railway logs -f

# Restart service
railway restart

# Rollback to previous deployment
railway down

# Delete project
railway delete
```

---

## Option 3: Railway Dashboard (Web UI)

See **DEPLOY_NOW.md** for step-by-step web dashboard instructions.

---

## Testing the Application

### Frontend Test
```bash
# Visit the app
curl http://localhost:5000/

# Check frontend loads (should return HTML)
curl http://localhost:5000/ | head -20
```

### API Test
```bash
# Health endpoint
curl http://localhost:5000/health
# Response: {"status": "ok", "service": "datahub-specs", "version": "0.1.0"}

# Interactive API docs
# Visit http://localhost:5000/docs in browser
```

### Database Test
```bash
# Connect to database
docker-compose exec postgres psql -U datahub -d datahub

# Inside psql:
SELECT * FROM schemas;
SELECT * FROM validation_results;
.exit
```

### File Validation Test

Create a test CSV:
```bash
cat > test.csv << 'EOF'
id,name,age
1,Alice,30
2,Bob,25
3,Charlie,35
EOF
```

Upload and validate:
```bash
curl -X POST http://localhost:5000/validate \
  -F "file=@test.csv" \
  -F "schema_name=test_schema"
```

Expected response includes validation report.

---

## Troubleshooting

### Local Demo Issues

**"docker-compose: command not found"**
```bash
# Install Docker Desktop or update Docker
brew install docker-compose
```

**"Cannot connect to Docker daemon"**
```bash
# Start Docker
open -a Docker

# Wait 30 seconds, try again
./DEMO_SETUP.sh
```

**"Port 5000 already in use"**
```bash
# Stop existing service
lsof -ti:5000 | xargs kill -9

# Then run setup
./DEMO_SETUP.sh
```

**"Health check failing"**
```bash
# Wait a bit longer (services starting up)
sleep 5
curl http://localhost:5000/health

# Or view logs
docker-compose logs -f datahubspecs
```

### Railway CLI Issues

**"Project not found"**
```bash
# List projects
railway list

# Link existing
railway link <id-from-list>
```

**"DATABASE_URL not set"**
```bash
# Check variables
railway variable list

# Or add database again
railway add --name postgres postgres
```

**"Deployment stuck"**
```bash
# View logs
railway logs -f

# Cancel and redeploy
Ctrl+C
railway up
```

---

## Comparison: Local vs Railway

| Feature | Local | Railway CLI | Railway Web |
|---------|-------|------------|------------|
| Setup time | 5 min | 10 min | 15 min |
| Database | Local PostgreSQL | Cloud PostgreSQL | Cloud PostgreSQL |
| URL | localhost:5000 | https://railway.app | https://railway.app |
| Editing code | Fast (local) | Needs git push | Needs git push |
| Logs | docker logs | railway logs | Dashboard UI |
| Scaling | Manual | CLI command | Web UI |
| Cost | $0 | ~$20-30/mo | ~$20-30/mo |

---

## Next Steps After Testing

### If Local Demo Works ✅
1. You've verified the setup is correct
2. Ready to deploy to Railway
3. Choose either Railway CLI or Dashboard

### If You Want to Use Railway CLI
```bash
railway init
railway add --name postgres postgres
railway up
```

### If You Want to Use Railway Dashboard
1. Go to https://railway.app
2. Click "New Project"
3. Select "Deploy from GitHub"
4. Choose your repo
5. Select main branch

---

## Keeping It Running

### Local (for testing)
```bash
# Keep running in foreground
docker-compose up

# Or run in background
docker-compose up -d

# View logs
docker-compose logs -f
```

### Railway
```bash
# Runs continuously on Railway
# Just visit your domain to access

# View logs from any terminal
railway logs -f
```

---

## Cleanup

### After Local Testing
```bash
# Stop containers
docker-compose down -v

# Or just stop (keep data)
docker-compose down

# Rebuild next time
docker-compose up --build
```

### After Railway Testing
```bash
# Delete Railway project
railway delete

# Or keep it and just redeploy
railway redeploy
```

---

## Documentation Reference

- **DEPLOY_NOW.md** — 5-min quick start (web dashboard)
- **RAILWAY_SETUP.md** — Comprehensive guide
- **RAILWAY_CLI_SETUP.md** — Detailed CLI reference
- **ARCHITECTURE.md** — System design
- **README.md** — API documentation

---

## Questions?

1. Check the relevant doc above
2. View logs: `docker-compose logs -f` or `railway logs -f`
3. Check status: `docker-compose ps` or `railway status`
4. Railway docs: https://docs.railway.app

Good luck! 🚀
