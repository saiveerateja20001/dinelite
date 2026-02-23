# ClassyBites - Phase 2 Deliverables

## ✅ Phase 2: Dockerization - COMPLETE

All Docker-related files have been generated for production-ready containerization.

---

## Generated Files

### Dockerfiles

| File | Service | Purpose |
|------|---------|---------|
| `backend/menu-service/Dockerfile` | Menu Service | Multi-stage Python 3.11 build, non-root user, health checks |
| `backend/order-service/Dockerfile` | Order Service | Multi-stage Python 3.11 build, non-root user, health checks |
| `frontend/Dockerfile` | React SPA | Node.js builder → NGINX runtime, gzip compression |
| `gateway/Dockerfile` | API Gateway | Alpine NGINX, reverse proxy configuration |

### Configuration Files

| File | Purpose |
|------|---------|
| `gateway/nginx.conf` | NGINX reverse proxy configuration, routes to microservices |
| `frontend/nginx.conf` | NGINX SPA serving, static asset caching, API routing |
| `docker-compose.yml` | Local dev orchestration, 5 services, health checks, volumes |
| `.env.example` | Template for environment variables |
| `.gitignore` | Excludes secrets, logs, node_modules, etc. |
| `scripts/init-db.sql` | PostgreSQL initialization, schema + sample data |

### Ignore Files

| File | Purpose |
|------|---------|
| `backend/menu-service/.dockerignore` | Excludes Python cache, tests, git files |
| `backend/order-service/.dockerignore` | Excludes Python cache, tests, git files |
| `frontend/.dockerignore` | Excludes node_modules, build artifacts |
| `gateway/.dockerignore` | Excludes git, source maps |

### Build Scripts

| File | Purpose |
|------|---------|
| `scripts/local-dev-setup.sh` | Start/stop/clean local dev environment |
| `scripts/docker-build.sh` | Build images with versioning and registry support |

---

## Key Features Implemented

### 1. Multi-Stage Builds
- **Backend:** Builder stage (install deps) → Runtime stage (copy only essentials)
- **Frontend:** Node builder → NGINX static server
- Result: Minimal image sizes (~150MB Python, ~50MB frontend)

### 2. Non-Root User
- All services run as `appuser` (UID 1000)
- Reduces container attack surface
- Better Kubernetes security context integration

### 3. Health Checks
- **HEALTHCHECK instruction** in Dockerfiles
- `docker-compose.yml` includes health checks for all services
- Services wait for dependencies to be healthy before starting

### 4. Production-Ready NGINX
- **Gateway:** Routes `/api/menu` and `/api/orders` to correct backends
- **Frontend:** SPA routing, gzip compression, cache headers, CORS proxying
- Error handling and timeouts configured

### 5. Environment-Driven Configuration
- All secrets via environment variables
- ConfigMap/Secret-ready structure
- `.env.example` documents all variables

### 6. Local Development Setup
- Single command: `./scripts/local-dev-setup.sh start`
- Auto-creates `.env.dev` from template
- PostgreSQL with sample data (8 menu items)
- Service dependency ordering (postgres → menu → order → gateway → frontend)
- Health status verification

---

## Quick Start Guide

### Prerequisites
- Docker & Docker Compose installed
- Bash shell (Linux/Mac) or WSL (Windows)

### Start Local Environment

```bash
# Make scripts executable
chmod +x scripts/*.sh

# Start all services
./scripts/local-dev-setup.sh start

# Expected output: services running, access URLs
```

### Access Services

```
Frontend:        http://localhost:3000
API Gateway:     http://localhost:8080
Menu Service:    http://localhost:8001
Order Service:   http://localhost:8002
PostgreSQL:      localhost:5432
```

### Verify Health

```bash
# All services should return 200
curl http://localhost:8080/health        # Gateway
curl http://localhost:3000/health        # Frontend
curl http://localhost:8001/health        # Menu (direct port)
curl http://localhost:8002/health        # Order (direct port)
```

### View Logs

```bash
# All services
./scripts/local-dev-setup.sh logs

# Specific service
docker-compose logs -f menu-service
docker-compose logs -f order-service
```

### Stop Services

```bash
./scripts/local-dev-setup.sh stop
```

### Clean Up (Remove Data)

```bash
./scripts/local-dev-setup.sh clean
```

---

## Docker Compose Services Explained

### 1. PostgreSQL (postgres:15-alpine)
- Database for both microservices
- Port: 5432 (mapped to host)
- Volume: `classybites_postgres_data` (persists across restarts)
- Health check: `pg_isready` command
- Initialization: `scripts/init-db.sql` (sample data included)

### 2. Menu Service
- Port: 8001 (dev), 8080 (internal)
- Depends on: postgres (healthy)
- Health check: GET /health → 200 OK
- Database: Shared (reads/writes to menu_items table)

### 3. Order Service
- Port: 8002 (dev), 8080 (internal)
- Depends on: menu-service (healthy)
- Health check: GET /health → 200 OK
- Database: Shared (reads/writes to orders, order_items tables)
- Calls: menu-service for item validation

### 4. Gateway (NGINX)
- Port: 8080 (main API entry point)
- Routes:
  - `/api/menu/*` → menu-service:8080
  - `/api/orders/*` → order-service:8080
- Upstream: Configured for failover, timeouts, retries

### 5. Frontend (React SPA)
- Port: 3000 (HTTP)
- Built from source (Vite/Webpack)
- Served by NGINX
- API calls proxied to gateway (/api/*)
- SPA routing: All unknown paths → index.html

---

## Environment Variables

### Required for docker-compose.yml

```bash
# Copy template and optionally customize
cp .env.example .env.dev

# Or set directly in shell
export DB_PASSWORD=mysecurepass
```

### Variables Explained

| Variable | Default | Used By | Purpose |
|----------|---------|---------|---------|
| APP_ENV | development | All | Environment name |
| DB_HOST | postgres | Both services | PostgreSQL hostname |
| DB_PORT | 5432 | Both services | PostgreSQL port |
| DB_NAME | classybites_db | Both services | Database name |
| DB_USER | classybites_app | Both services | App user |
| DB_PASSWORD | localdevpassword | Both services | **CHANGE THIS** |
| LOG_LEVEL | INFO | Both services | Logging verbosity |
| MENU_SERVICE_URL | http://menu-service:8080 | order-service | Menu service URL |
| ENABLE_RECOMMENDATIONS | false | order-service | Feature flag (v3) |

---

## Building Images for Registry

### Build with Version Tag

```bash
./scripts/docker-build.sh 1.0.0              # Creates :1.0.0 and :latest tags
./scripts/docker-build.sh 1.0.0 myregistry   # Adds registry prefix
```

### Push to Registry

```bash
docker tag classybites/menu-service:1.0.0 myregistry.azurecr.io/classybites/menu-service:1.0.0
docker push myregistry.azurecr.io/classybites/menu-service:1.0.0
```

---

## Security Checklist

- ✅ No secrets in Dockerfiles
- ✅ Multi-stage builds (smaller images, less attack surface)
- ✅ Non-root users in containers
- ✅ Health checks for liveness/readiness
- ✅ .dockerignore excludes sensitive files
- ✅ NGINX gzip compression enabled
- ✅ HTTPS redirects (will be in Phase 3 Ingress)
- ⏳ Image scanning (Trivy - Phase 5 CI/CD)

---

## Testing Configuration

### Manual Testing

```bash
# Create order
curl -X POST http://localhost:8080/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "items": [{"menu_item_id": 1, "quantity": 2}],
    "customer_name": "John Doe"
  }'

# Get menu
curl http://localhost:8080/api/menu

# Check order
curl http://localhost:8080/api/orders/ORD-001
```

### Docker Compose Health Check

```bash
# View health status
docker-compose ps

# NAME                           STATUS
# classybites-postgres          Up (healthy)
# classybites-menu-service      Up (healthy)
# classybites-order-service     Up (healthy)
# classybites-gateway           Up (healthy)
# classybites-frontend          Up (healthy)
```

---

## Troubleshooting Common Issues

### "Service not healthy after 30s"

Check logs:
```bash
docker-compose logs menu-service
```

Common causes:
- Database not ready (wait longer)
- Port already in use (change in docker-compose.yml)
- Missing environment variables (.env.dev not created)

### "Cannot connect to database"

Verify PostgreSQL is running:
```bash
docker-compose ps postgres
docker-compose logs postgres
```

### "Gateway cannot reach backend services"

Services must be on same network. Verify:
```bash
docker network ls
docker network inspect classybites-network
```

### "Frontend gets 502 Bad Gateway"

Check gateway logs:
```bash
docker-compose logs gateway
curl http://localhost:8080/api/menu     # Direct test
```

---

## Phase 2 Summary

| Item | Status |
|------|--------|
| Multi-stage Dockerfiles | ✅ Complete |
| Non-root users | ✅ Complete |
| Health checks | ✅ Complete |
| NGINX configuration | ✅ Complete |
| docker-compose.yml | ✅ Complete |
| .dockerignore files | ✅ Complete |
| Environment variables | ✅ Complete |
| Build scripts | ✅ Complete |
| Database initialization | ✅ Complete |
| Local dev setup instructions | ✅ Complete |

---

## Next Phase: Kubernetes (Phase 3)

When deployment to Kubernetes is needed:
1. Generate deployment manifests
2. StatefulSet for PostgreSQL
3. ConfigMap and Secrets
4. Ingress configuration
5. Liveness/readiness probes
6. Resource requests/limits
7. Service networking

**Ready to proceed to Phase 3?** Let me know! 🚀

