# Railway Deployment Checklist

Use this checklist to ensure everything is ready for Railway deployment.

## Pre-Deployment

- [ ] Code is committed to GitHub
- [ ] No uncommitted changes in working directory
- [ ] Frontend builds successfully: `cd frontend && npm run build`
- [ ] All dependencies are in `pyproject.toml`
- [ ] `.env.example` is documented

## Files Created for Railway

- [x] `Dockerfile` - Multi-stage build (frontend + backend)
- [x] `Procfile` - Process definition (web service)
- [x] `railway.json` - Railway configuration
- [x] `.dockerignore` - Build optimization
- [x] `RAILWAY_SETUP.md` - Deployment guide
- [x] `docker-compose.yml` - Local testing with PostgreSQL
- [x] `.env.example` - Environment variables reference

## Configuration Changes

- [x] `frontend/vite.config.js` - Updated build output to `src/static`
- [x] `src/server.py` - Added static file serving middleware
- [x] CORS updated to accept all origins in production

## Testing (Before Pushing to Railway)

### Test Locally with Docker Compose
```bash
# Build and start with database
docker-compose up --build

# In another terminal, test:
curl http://localhost:5000/health
curl http://localhost:5000/
```

- [ ] Backend health check responds
- [ ] Frontend loads at root URL
- [ ] Database connection works
- [ ] No build errors in logs

### Test Production Build
```bash
docker build -t datahubspecs .
docker run -e DATABASE_URL="sqlite:///./datahub.db" -p 5000:5000 datahubspecs
curl http://localhost:5000/health
```

- [ ] Docker image builds successfully
- [ ] Container starts without errors
- [ ] Health endpoint responds
- [ ] No console errors

## Railway Setup

### Create Project
1. [ ] Go to https://railway.app
2. [ ] Click "New Project"
3. [ ] Select "Deploy from GitHub repo"
4. [ ] Authenticate with GitHub
5. [ ] Select `datahubspecs` repository
6. [ ] Select branch (default: `main`)

### Add Database
1. [ ] Click "Add Service" → "Database" → "PostgreSQL"
2. [ ] Wait for PostgreSQL to provision
3. [ ] Verify `DATABASE_URL` appears in environment variables

### Configure Environment
1. [ ] Open service settings
2. [ ] Go to "Variables" tab
3. [ ] Verify `DATABASE_URL` is present
4. [ ] Add any additional variables if needed
5. [ ] Save configuration

### Deploy
1. [ ] Trigger deployment (automatic on git push or manual redeploy)
2. [ ] Monitor "Deployments" tab
3. [ ] Wait for green checkmark (5-10 minutes)

## Post-Deployment

- [ ] Health check endpoint responds: `curl https://your-app.up.railway.app/health`
- [ ] Frontend loads: `https://your-app.up.railway.app/`
- [ ] API endpoints accessible
- [ ] Database connection verified in logs
- [ ] No 500 errors in production

## Monitoring

### Check Logs
1. Go to service page
2. Click "Logs" tab
3. Look for errors or warnings

### Common Checks
- [ ] No "connection refused" errors
- [ ] No "module not found" errors
- [ ] No permission errors
- [ ] Database queries work

## Rollback Plan

If something goes wrong:
1. Revert to previous commit: `git revert <commit>`
2. Push to GitHub: `git push origin main`
3. Railway auto-redeploys to previous version
4. OR manually trigger redeploy in Railway dashboard

## Next Deployments

After first successful deployment:
1. Make code changes locally
2. Commit to GitHub
3. Push to `main` branch
4. Railway automatically redeploys
5. Verify at `https://your-app.up.railway.app`

## Support Resources

- **Railway Docs**: https://docs.railway.app
- **Railway Discord**: https://railway.app/discord
- **Project Issues**: Check this repo's GitHub Issues
- **Logs Location**: Railway Dashboard → Services → Logs tab

---

**Status**: ✅ Ready for Railway deployment

All files configured. Ready to push to GitHub and deploy!
