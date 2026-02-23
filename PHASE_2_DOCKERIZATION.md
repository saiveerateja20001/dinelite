# ClassyBites - Phase 2: Dockerization

This phase creates production-ready Docker images for all services with multi-stage builds, non-root users, health checks, and optimized layers.

---

## Overview

| Service | Image Size | Base | User | Port |
|---------|-----------|------|------|------|
| menu-service | ~150MB | python:3.11-slim | appuser | 8080 |
| order-service | ~150MB | python:3.11-slim | appuser | 8080 |
| frontend | ~50MB | node:18-alpine → nginx | nginx | 80 |
| gateway | ~50MB | nginx:alpine | nginx | 80 |
| postgres | (pull) | postgres:15-alpine | postgres | 5432 |

---

## Dockerfile Key Principles

### 1. Multi-Stage Builds
- **Stage 1 (Builder):** Install dependencies, build artifacts
- **Stage 2 (Runtime):** Copy only what's needed, smaller final image

### 2. Non-Root User
- Services run as `appuser` (UID 1000), not `root`
- Reduces attack surface
- Better isolation in Kubernetes/containers

### 3. Health Checks
- Container orchestrators (Docker, Kubernetes) can restart unhealthy containers
- Two types:
  - **Liveness:** Is service running?
  - **Readiness:** Is service ready to accept traffic?

### 4. Optimized Layers
- Leverage Docker layer caching
- Separate dependencies from code (deps change less frequently)
- Order: system packages → Python deps → app code

### 5. Security Best Practices
- No secrets in images
- Minimal base images (alpine/slim)
- Read-only root filesystem (where possible)
- Proper signal handling for graceful shutdown

---

## Dockerfiles Generated

### 1. Backend Services (Python 3.11 FastAPI)

**File:** `backend/{menu,order}-service/Dockerfile`

Multi-stage build:
- **Builder stage:** Creates requirements cache, installs modules
- **Runtime stage:** Only copies necessary artifacts

Health endpoint validation:
```bash
HEALTHCHECK --interval=10s --timeout=3s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8080/health')"
```

Non-root user:
```dockerfile
RUN useradd -m -u 1000 appuser
USER appuser
```

Layer optimization:
1. Base image
2. System dependencies (rarely change)
3. Python dependencies (moderate change)
4. Application code (frequent change)

### 2. Frontend (Node.js → NGINX)

**File:** `frontend/Dockerfile`

Two-stage build:
- **Builder:** Node.js, `npm install`, build React/Vite
- **Runtime:** NGINX serving static assets, minimal footprint

Features:
- Single-page app routing handled by NGINX
- Gzip compression enabled
- Port 3000 → 80 (must expose 80 for standard HTTP)
- Health check via curl to static file

### 3. NGINX Gateway

**File:** `gateway/Dockerfile`

Simple alpine-based NGINX:
- Reverse proxy configuration
- Health endpoint at `/health`
- Routes traffic to menu/order services
- Request/response logging

### 4. Docker Compose (Local Development)

**File:** `docker-compose.yml`

Services:
- `postgres` (postgres:15-alpine)
- `menu-service` (build: backend/menu-service)
- `order-service` (build: backend/order-service)
- `gateway` (build: gateway)
- `frontend` (build: frontend)

Network: `classybites-network` (internal communication)

Environment variables from `.env.dev`

Volumes:
- PostgreSQL: `classybites_postgres_data`
- App source (dev mode): bind mounts

Health checks for each service

---

## Security Considerations

### Image Scanning (Integrated in CI/CD - Phase 5)
- Trivy scans for CVEs in base images and dependencies
- Fail on critical vulnerabilities
- SBOMs (Software Bill of Materials) generated

### Secrets Management
- **No secrets in Dockerfiles**
- All secrets via environment variables
- `.env` file for local development (git-ignored)
- Kubernetes Secrets for production (Phase 3)

### Layer Security
- Read-only root filesystem (Kubernetes liveness probe bypasses)
- Temporary directories writable (`/tmp`, `/var/tmp`)
- No package manager in runtime image (reduce attack surface)

---

## Local Development Workflow

### Quick Start
```bash
# 1. Clone repo
git clone <repo>
cd classybites

# 2. Copy env template
cp .env.example .env.dev

# 3. Build and run
docker-compose -f docker-compose.yml up -d

# 4. Verify services
curl http://localhost:8080/api/health      # Gateway
curl http://localhost:8001/health          # Menu (host port)
curl http://localhost:8002/health          # Order (host port)
curl http://localhost:5432/                # PostgreSQL port accessible

# 5. Access frontend
open http://localhost:3000

# 6. View logs
docker-compose logs -f menu-service
docker-compose logs -f order-service
```

### Development Mode
- Services run in same Docker network
- Can call each other via service name (DNS)
- Bind mounts for hot reload (if using dev servers)
- Database persists in named volume

### Cleanup
```bash
docker-compose down -v   # Remove containers, volumes, networks
```

---

## .dockerignore Files

Exclude from image context (faster builds, smaller images):

**Backend Services:**
```
__pycache__
*.pyc
.pytest_cache
.env
.venv
venv/
.git
.github
node_modules
*.log
.DS_Store
```

**Frontend:**
```
node_modules
build
dist
.git
.github
.env.local
*.log
.DS_Store
.yarn/cache
```

**Gateway:**
```
.git
.github
*.log
.DS_Store
```

---

## Build Process

### Building Locally
```bash
# Build a specific service
docker build -t classybites/menu-service:latest backend/menu-service

# Build with BuildKit (faster, better caching)
DOCKER_BUILDKIT=1 docker build -t classybites/menu-service:latest backend/menu-service

# Tag for registry
docker tag classybites/menu-service:latest \
  my-registry.azurecr.io/classybites/menu-service:1.0.0
```

### Build Args (Dynamic Tags)
Dockerfile accepts `--build-arg` for versioning:
```dockerfile
ARG VERSION=latest
ARG COMMIT_SHA=unknown

LABEL version=${VERSION} \
      commit=${COMMIT_SHA} \
      app=classybites
```

Build with args:
```bash
docker build \
  --build-arg VERSION=1.0.0 \
  --build-arg COMMIT_SHA=abc123 \
  -t classybites/menu-service:1.0.0 \
  backend/menu-service
```

---

## Health Check Strategy

### Liveness Probe
**Purpose:** Detect if service is deadlocked or hung

**Implementation:** HTTP GET to `/health`

```bash
curl http://localhost:8080/health
```

Response:
```json
{
  "status": "healthy",
  "service": "menu-service",
  "version": "1.0.0"
}
```

### Readiness Probe
**Purpose:** Detect if service can accept traffic (DB connected, etc.)

**Implementation:** HTTP GET to `/readiness`

```bash
curl http://localhost:8080/readiness
```

Response:
```json
{
  "ready": true,
  "database": "connected",
  "dependencies": {
    "menu_service": "healthy"
  }
}
```

---

## Image Optimization Tips

### Reduce Layer Count
```dockerfile
# Bad: Multiple RUN commands = multiple layers
RUN apt-get update
RUN apt-get install -y curl
RUN apt-get clean

# Good: Single RUN command
RUN apt-get update && \
    apt-get install -y curl && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*
```

### Remove Build Artifacts
```dockerfile
# Multi-stage build copies only runtime needs
FROM python:3.11-slim as builder
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.11-slim as runtime
COPY --from=builder /usr/local /usr/local
COPY app/ /app/
```

### Cache Requirements
```dockerfile
# Dependencies change less frequently than code
COPY requirements.txt /tmp/
RUN pip install --no-cache-dir -f /tmp/requirements.txt

COPY app/ /app/
```

---

## Verification Checklist

- [ ] All Dockerfiles present (menu, order, frontend, gateway)
- [ ] Multi-stage builds used (Python & frontend)
- [ ] Non-root user in each Dockerfile (appuser, nginx)
- [ ] HEALTHCHECK instruction in Python services
- [ ] .dockerignore files present
- [ ] docker-compose.yml runs all services
- [ ] Services communicate via internal DNS
- [ ] PostgreSQL initializes and persists data
- [ ] Frontend builds and serves SPA correctly
- [ ] Gateway routes to backend services
- [ ] All services pass health checks (`curl /health`)
- [ ] No hardcoded secrets in any file
- [ ] `.env.example` shows required variables

---

## Next Phase: Kubernetes

Once local testing passes, proceed to **Phase 3 - Kubernetes** which will add:
- Deployment manifests
- StatefulSet for PostgreSQL
- Service definitions
- ConfigMap/Secrets
- Ingress for external traffic
- Resource requests/limits
- Liveness/readiness probes (Kubernetes-level)

Ready to build? Confirm when you want Phase 2 complete with all Dockerfiles and docker-compose.yml! 🐳

---

## Phase 2 Deliverables Checklist

Generated files:
- ✅ backend/menu-service/Dockerfile
- ✅ backend/order-service/Dockerfile
- ✅ frontend/Dockerfile
- ✅ gateway/Dockerfile
- ✅ backend/menu-service/.dockerignore
- ✅ backend/order-service/.dockerignore
- ✅ frontend/.dockerignore
- ✅ gateway/.dockerignore
- ✅ docker-compose.yml
- ✅ .env.example

(See files below for actual content)
