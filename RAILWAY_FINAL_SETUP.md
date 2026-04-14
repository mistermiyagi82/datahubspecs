# Railway Setup - Complete via Dashboard

Your Railway project is created and ready. Complete the setup via the web dashboard (2 minutes):

## 🎯 Your Project Dashboard

**Open this link:**
```
https://railway.com/project/bd1e6098-cf03-41c0-8c58-0a1ea4f2cd28
```

## ✅ Step 1: Deploy from GitHub (Link Service)

1. Click **+ New** → **Service**
2. Select **GitHub repository**
3. **Choose:**
   - Repository: `datahubspecs`
   - Branch: `railway-demo` ← **Important! This has the fixed Dockerfile**
4. Click **Deploy**

Railway will:
- Auto-detect the Dockerfile
- Build your frontend (React) + backend (FastAPI)
- Deploy to production
- Takes ~5-10 minutes

## ✅ Step 2: Add PostgreSQL Database

1. Click **+ New** → **Database**
2. Select **PostgreSQL**
3. Click **Create**

Railway will:
- Provision a PostgreSQL instance
- Auto-inject `DATABASE_URL` into your service

## ✅ Step 3: Monitor

Watch the **Deployments** tab:
- 🟡 Yellow = Building
- 🟢 Green = Ready
- 🔴 Red = Failed (check logs)

## 📍 Your App Will Be Available At

Once green, visit:
```
https://datahubspecs-demo.up.railway.app
```

## What's Been Fixed

✅ **Dockerfile** - Corrected COPY path for frontend build  
✅ **railway-demo branch** - Pushed to GitHub with fix  
✅ **Configuration** - All files ready  

## Why Dashboard vs CLI?

The Railway CLI hit authorization limits when trying to add services. The web dashboard doesn't have these limitations and is the recommended way to add databases.

---

## Quick Summary

| Action | Status | How |
|--------|--------|-----|
| Project created | ✅ Done | CLI created it |
| Fix Dockerfile | ✅ Done | Fixed and pushed to GitHub |
| Deploy service | ⏳ Do this | Dashboard: + New → GitHub repo → choose `railway-demo` |
| Add database | ⏳ Do this | Dashboard: + New → PostgreSQL |
| Access app | ⏳ Auto | Visit your Railway domain |

---

**Next:** Visit your dashboard link above and add the GitHub service + PostgreSQL database. Done! 🚀
