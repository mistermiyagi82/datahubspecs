# 🚀 Deploy to Railway in 5 Minutes

## What's Ready

Your project is **fully configured for Railway deployment**. All Docker, environment, and build configuration is complete.

## Quick Start

### Step 1: Commit & Push (2 minutes)
```bash
cd /Users/harrydekoning/IdeaProjects/datahubspecs

git add .
git commit -m "Configure Railway deployment: add Dockerfile, Procfile, and environment setup"
git push origin main
```

### Step 2: Connect to Railway (3 minutes)

1. Go to **https://railway.app**
2. Sign up or log in with GitHub
3. Click **New Project**
4. Select **Deploy from GitHub repo**
5. Choose your `datahubspecs` repository
6. Select `main` branch
7. Click **Deploy** (Railway auto-detects Dockerfile)

### Step 3: Add Database (1 minute)

1. In Railway dashboard, click **Add Service**
2. Select **Database** → **PostgreSQL**
3. Wait for green checkmark
4. Done! `DATABASE_URL` is auto-injected

### Step 4: Verify (Automated)

Railway automatically:
- Builds Docker image (frontend + backend)
- Runs migrations
- Starts the service
- Sets up database
- Deploys to production

**That's it! Your app is live.**

---

## What Got Deployed

```
🌐 Frontend (React)
   ├── Built with Vite
   ├── Served from FastAPI
   └── Accessible at your Railway domain

⚙️ Backend (FastAPI)
   ├── Validates files
   ├── Manages schemas
   └── REST API available

💾 Database (PostgreSQL)
   ├── Automatic provisioning
   └── Auto-connected via DATABASE_URL
```

## Access Your App

After deployment completes:
- **Frontend**: `https://datahubspecs-production.up.railway.app`
- **API**: `https://datahubspecs-production.up.railway.app/health`
- **Docs**: `https://datahubspecs-production.up.railway.app/docs` (FastAPI Swagger UI)

*(Replace with your actual Railway domain from dashboard)*

## Testing Locally First (Optional)

If you want to test locally before deploying:

```bash
# Requires Docker to be running

# Option 1: Using docker-compose (includes PostgreSQL)
docker-compose up --build

# Option 2: Manual Docker build
docker build -t datahubspecs .
docker run -e DATABASE_URL="sqlite:///./datahub.db" -p 5000:5000 datahubspecs

# Test it
curl http://localhost:5000/health
open http://localhost:5000
```

## Files Added

| File | Purpose |
|------|---------|
| `Dockerfile` | Multi-stage build (frontend + backend) |
| `Procfile` | Process definition for Railway |
| `railway.json` | Railway-specific config |
| `.dockerignore` | Build optimization |
| `docker-compose.yml` | Local testing with PostgreSQL |
| `.env.example` | Environment variable reference |
| `RAILWAY_SETUP.md` | Detailed deployment guide |
| `RAILWAY_CHECKLIST.md` | Pre/post deployment checklist |
| `build.sh` | Frontend build script |

## Code Changes

| File | Change |
|------|--------|
| `frontend/vite.config.js` | Updated build output to `src/static` |
| `src/server.py` | Added static file serving & imports |

## Environment Variables (Auto-Configured)

- `DATABASE_URL` ← Auto-injected by PostgreSQL service
- `SERVER_HOST=0.0.0.0` ← Already in Dockerfile
- `SERVER_PORT=5000` ← Already in Dockerfile
- `DEBUG=False` ← Already in Dockerfile

## How Build Works

```
1. GitHub Push
   ↓
2. Railway Detects Dockerfile
   ↓
3. Multi-stage Build
   ├─ Frontend: Node.js builds React with Vite
   ├─ Backend: Python installs dependencies
   └─ Combines: Frontend → src/static, served by FastAPI
   ↓
4. Container Starts
   ├─ FastAPI runs on port 5000
   ├─ Serves React from /
   └─ API endpoints at /validate, /schema, /rules
   ↓
5. Database Connects
   ├─ PostgreSQL service ready
   ├─ DATABASE_URL injected
   └─ Tables created automatically
   ↓
6. Live on railway.app domain
```

## Next Steps

✅ **Deploy immediately:**
```bash
git add . && git commit -m "Deploy to Railway" && git push origin main
```

✅ **Monitor deployment:**
1. Go to Railway dashboard
2. Click your service
3. Watch "Deployments" tab
4. Look for green checkmark (5-10 min)

✅ **Verify it works:**
- Visit your Railway domain
- Click "Health" link to test API
- Check "Logs" tab for errors

## Rollback

If something breaks:
```bash
# Revert last commit
git revert HEAD
git push origin main

# Railway auto-redeploys the previous version
```

## FAQ

**Q: How much does it cost?**  
A: Railway offers $5/month credit. App + database typically $20-30/month.

**Q: Can I use SQLite instead of PostgreSQL?**  
A: Not recommended for production. PostgreSQL is included in Railway setup.

**Q: How do I see logs?**  
A: Railway Dashboard → Services → Logs tab

**Q: Can I run migrations?**  
A: Yes, database auto-initializes. Add manual migrations in startup if needed.

**Q: How often does it redeploy?**  
A: Automatic on git push to main. Manual redeploy in dashboard anytime.

## Documentation

- **Setup Details**: `RAILWAY_SETUP.md` (comprehensive guide)
- **Checklist**: `RAILWAY_CHECKLIST.md` (pre-deployment steps)
- **Project README**: `README.md` (API documentation)

---

## 🎯 You're Ready!

Everything is configured. Your next step:

```bash
git push origin main
```

Then watch it deploy on Railway. Questions? Check `RAILWAY_SETUP.md` for detailed troubleshooting.

**Happy deploying! 🚀**
