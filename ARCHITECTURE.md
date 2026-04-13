# DataHub Specs - Railway Architecture

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      Railway Platform                            │
│  (https://datahubspecs-production.up.railway.app)               │
└─────────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┼─────────────┐
                │             │             │
        ┌───────▼─────┐  ┌────▼──────┐  ┌──▼──────────┐
        │   Frontend  │  │  Backend   │  │ PostgreSQL  │
        │  (React)    │  │ (FastAPI)  │  │ (Database)  │
        │ src/static/ │  │ port 5000  │  │             │
        └─────────────┘  └────────────┘  └─────────────┘
              │                │              │
              │                └──────────────┘
              │              DATABASE_URL
              │
        Serves from /
```

## Build Pipeline

### Local Development
```
┌────────────────────────────────────────┐
│         Source Code (Local)            │
├────────────────────────────────────────┤
│ frontend/                              │
│   ├── src/                             │
│   ├── package.json (npm dependencies) │
│   └── vite.config.js                  │
│                                        │
│ src/                                   │
│   ├── server.py (FastAPI)             │
│   ├── config.py                       │
│   ├── database.py                     │
│   └── validators/                     │
│                                        │
│ pyproject.toml (Python dependencies)  │
└────────────────────────────────────────┘
           │
           │ git push
           ▼
┌────────────────────────────────────────┐
│        GitHub Repository               │
└────────────────────────────────────────┘
```

### Railway Build Process
```
┌─────────────────────────────────────────┐
│   Dockerfile (Multi-stage Build)        │
├─────────────────────────────────────────┤
│                                         │
│  STAGE 1: Frontend Builder              │
│  ┌─────────────────────────────────┐   │
│  │ FROM node:18-alpine             │   │
│  │ npm ci                          │   │
│  │ npm run build                   │   │
│  │ → frontend/dist                 │   │
│  └─────────────────────────────────┘   │
│            │                            │
│  STAGE 2: Backend + Frontend Merger     │
│  ┌─────────────────────────────────┐   │
│  │ FROM python:3.11-slim           │   │
│  │ COPY --from=builder frontend/.. │   │
│  │ → src/static/                   │   │
│  │ pip install -e .                │   │
│  │ EXPOSE 5000                     │   │
│  └─────────────────────────────────┘   │
│                                         │
└─────────────────────────────────────────┘
           │
           │ Build Image
           ▼
┌─────────────────────────────────────────┐
│   Docker Image (Production Ready)      │
│   - React built and embedded            │
│   - FastAPI with dependencies           │
│   - Health checks included              │
└─────────────────────────────────────────┘
           │
           │ Deploy to Railway
           ▼
┌─────────────────────────────────────────┐
│   Railway Container (Running)           │
│   - Port 5000 exposed                   │
│   - DATABASE_URL injected               │
│   - Environment variables set           │
└─────────────────────────────────────────┘
```

## Runtime Architecture

### Container Startup Flow
```
1. Railway launches container
   ↓
2. Python starts (src/server.py)
   ↓
3. Database initialization
   ├─ Connect to PostgreSQL
   ├─ Create tables (if needed)
   └─ Load schema registry
   ↓
4. FastAPI app starts
   ├─ Mount static files from src/static/
   ├─ Configure CORS
   ├─ Register middleware
   └─ Listen on 0.0.0.0:5000
   ↓
5. Health check endpoint ready
   GET /health → {"status": "ok"}
   ↓
6. Ready to serve requests
```

## Request Flow

### Frontend Request (SPA)
```
User Browser
    │
    │ GET https://railway-domain.app/
    │
    ▼
┌──────────────────────────────┐
│   FastAPI Server (5000)      │
├──────────────────────────────┤
│ StaticFiles Mount ("/")      │
│   ├─ index.html             │
│   ├─ assets/app-xyz.js      │
│   └─ assets/styles.css      │
└──────────────────────────────┘
    │
    │ ← React app loads
    │
    ▼
Browser renders React
    │
    │ Subsequent API calls
    ├─ POST /validate
    ├─ GET /schema/xyz
    └─ GET /rules?phase=1
```

### API Request Flow
```
Request to /validate (with file)
    │
    ▼
FastAPI receives POST /validate
    │
    ├─ File validation middleware
    │  ├─ Check file size
    │  └─ Check content-length
    │
    ├─ Parse upload
    │  └─ Read file content
    │
    ├─ Generate file hash
    │  └─ Check for duplicates
    │
    ├─ Run validators
    │  ├─ Phase 1-2 (hard gates)
    │  ├─ Phase 3-7 (soft checks)
    │  └─ Return comprehensive report
    │
    ├─ Store result in database
    │  ├─ validation_results table
    │  └─ rule_executions table
    │
    ▼
Return JSON response
    └─ file_hash
    ├─ status
    ├─ phases
    └─ summary
```

## File Structure (After Deployment)

### In Railway Container
```
/app/
├── Procfile              ← Process definition
├── Dockerfile           ← Build instructions
├── pyproject.toml       ← Python dependencies
│
├── src/
│   ├── server.py        ← FastAPI app (MAIN)
│   ├── config.py        ← Configuration
│   ├── database.py      ← ORM models
│   ├── validators/      ← 48 validation checks
│   │   ├── phase1.py    ← File checks
│   │   ├── phase2.py    ← Structure checks
│   │   └── ...
│   │
│   └── static/          ← FRONTEND BUILD OUTPUT
│       ├── index.html   ← React entry point
│       ├── assets/
│       │   ├── app.js
│       │   └── styles.css
│       └── ...
│
└── frontend/            ← Source (not in container)
    └── [Source files - not needed at runtime]
```

## Environment & Configuration

### Environment Variables Flow
```
Railway Dashboard
    ├─ DATABASE_URL (from PostgreSQL service)
    ├─ PORT (Railway injects)
    └─ Custom variables (you set)
       │
       ▼
   Injected into container
       │
       ▼
   Python os.getenv() reads them
       │
       ├─ config.py gets vars
       ├─ server.py uses config
       └─ database.py connects
```

### Configuration Precedence
```
1. Environment variables (Railway injected)
   └─ Highest priority
   
2. Defaults in config.py
   └─ Fallback values
   
3. Dockerfile ENV statements
   └─ Container defaults
   
4. Hardcoded in code
   └─ Last resort (avoid)
```

## Database Connection

### PostgreSQL Integration
```
┌─────────────────────────┐
│   Railway Service       │
│   PostgreSQL            │
│   (Auto-provisioned)    │
└─────────────────────────┘
           │
           │ SERVICE_URL
           │ (internally available)
           │
┌─────────────────────────────────────────┐
│   Railway Environment                   │
│   DATABASE_URL =                        │
│   postgresql://user:pass@hostname:5432/ │
│                                         │
└─────────────────────────────────────────┘
           │
           │ Injected into container
           │
┌─────────────────────────────────────────┐
│   Container                             │
│   os.getenv("DATABASE_URL")             │
│   → SQLAlchemy engine                   │
│   → Database connection pool            │
│   → Tables created automatically        │
└─────────────────────────────────────────┘
```

## Deployment Timeline

```
You: git push
    │
    ▼ (0-1 min)
GitHub: Webhook notification
    │
    ▼ (0 min)
Railway: Detect changes
    │
    ▼ (1-2 min)
Build phase 1: Frontend build
    ├─ npm ci
    ├─ npm run build
    └─ Create frontend/dist
    │
    ▼ (2-4 min)
Build phase 2: Backend + merge
    ├─ Copy frontend to src/static
    ├─ pip install dependencies
    └─ Prepare Docker image
    │
    ▼ (4-6 min)
Push image to registry
    │
    ▼ (6-8 min)
Deploy to Railway
    ├─ Start container
    ├─ Initialize database
    └─ Run health check
    │
    ▼ (8-10 min)
Live at railway-domain.app
    │
    ▼ (10+ min)
You: curl /health ✓
```

## Scaling Considerations

### Current Setup (Single Replica)
```
Railway Domain
    │
    └─ 1 Container Instance
       ├─ 0.5-1 vCPU
       ├─ 512MB-1GB RAM
       └─ Port 5000
```

### If You Need More Instances
```
Railway Domain (Load Balancer)
    │
    ├─ Container 1
    ├─ Container 2
    └─ Container 3
    
(All share same PostgreSQL)

Database: PostgreSQL
    └─ Shared connection pool
```

## Monitoring & Logging

### What Railway Tracks
```
Railway Dashboard
├─ Deployments (build history)
├─ Logs (stdout/stderr)
├─ Metrics
│  ├─ CPU usage
│  ├─ Memory usage
│  └─ Network I/O
└─ Alerts
```

### What You Can Monitor
```
curl /health
    └─ Service status

Logs:
    Railway → Services → Logs tab
    └─ All console output

Database:
    Railway → PostgreSQL service
    └─ Connection stats
```

## Security Architecture

### Network
```
┌──────────────────────────────────────┐
│        Internet                      │
└──────────────────────────────────────┘
           │
           │ HTTPS (Railway SSL)
           │
┌──────────────────────────────────────┐
│        Railway Domain                │
└──────────────────────────────────────┘
           │
           │ Internal (port 5000)
           │
┌──────────────────────────────────────┐
│        FastAPI Container             │
└──────────────────────────────────────┘
           │
           │ Internal (PostgreSQL protocol)
           │
┌──────────────────────────────────────┐
│        PostgreSQL Container          │
└──────────────────────────────────────┘
```

### CORS Configuration
```
Frontend requests to /validate, /schema, etc.
    │
    ▼
CORS Middleware checks
    ├─ Origin header
    ├─ Allowed origins: ["*"] in production
    └─ Allow methods: POST, GET, OPTIONS
    │
    ▼
If allowed → Forward request
If denied  → 403 Forbidden
```

---

This architecture ensures:
- ✅ Efficient builds (multi-stage Docker)
- ✅ Single container deployment (cheaper)
- ✅ Automatic database provisioning
- ✅ Environment variable injection
- ✅ Health monitoring
- ✅ Zero-downtime deployments
- ✅ Automatic SSL/HTTPS
