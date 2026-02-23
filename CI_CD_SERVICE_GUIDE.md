# Phase 5: CI/CD Service Dependencies & Testing Guide

This document explains how to work with the CI/CD pipelines and service dependencies for ClassyBites.

---

## 📦 Service Structure

```
ClassyBites
├── backend/
│   ├── menu-service/           # FastAPI service
│   │   ├── app/
│   │   │   ├── main.py         # Entry point
│   │   │   ├── database.py      # Database connection
│   │   │   ├── models.py        # SQLAlchemy models
│   │   │   └── schemas.py       # Pydantic schemas
│   │   ├── tests/               # Unit tests
│   │   ├── Dockerfile           # Container build
│   │   ├── requirements.txt      # Python dependencies
│   │   └── .dockerignore
│   │
│   └── order-service/           # FastAPI service
│       ├── app/
│       │   ├── main.py          # Entry point
│       │   ├── database.py       # Database connection
│       │   ├── models.py         # SQLAlchemy models
│       │   ├── schemas.py        # Pydantic schemas
│       │   └── api.py            # API endpoints
│       ├── tests/                # Unit tests
│       ├── Dockerfile            # Container build
│       ├── requirements.txt       # Python dependencies
│       └── .dockerignore
│
├── frontend/                    # React application
│   ├── src/
│   ├── tests/
│   ├── Dockerfile
│   ├── package.json
│   └── nginx.conf
│
└── gateway/                     # NGINX reverse proxy
    ├── Dockerfile
    └── nginx.conf
```

---

## 🔗 Service Dependencies

### Dependency Chain

```
frontend
    └── gateway
        ├── menu-service
        │   └── postgres
        │
        └── order-service
            ├── menu-service
            └── postgres

gateway
├── menu-service
└── order-service
```

### Detailed Dependencies

**frontend** (React)
- Depends on: gateway (for API calls)
- Build: `npm install` + `npm run build`
- Test: ESLint, unit tests
- Runtime: NGINX server

**gateway** (NGINX reverse proxy)
- Depends on: menu-service, order-service
- Build: Docker build
- Test: NGINX config validation
- Runtime: Port 80, routes to backend services

**menu-service** (FastAPI)
- Depends on: PostgreSQL
- Build: Python 3.11 + requirements.txt
- Test: pytest with database
- Runtime: Port 8080, GET /api/menu/items

**order-service** (FastAPI)
- Depends on: PostgreSQL, menu-service
- Build: Python 3.11 + requirements.txt
- Test: pytest with database + HTTP calls to menu-service
- Runtime: Port 8080, POST/GET /api/orders

**postgres** (Database)
- Depends on: Nothing
- Build: Docker image
- Test: Health checks
- Runtime: Port 5432, persists data

---

## 🧪 Testing Strategy

### Unit Tests (Run in CI)

**Python Services:**
```bash
# Install dependencies
pip install pytest pytest-cov

# Run tests with coverage
pytest backend/menu-service/tests/ \
  --cov=app \
  --cov-report=html \
  --cov-fail-under=70

# Generate coverage report
coverage report
```

**Frontend:**
```bash
cd frontend
npm install
npm test  # If configured in package.json
npm run lint
```

### Integration Tests (Optional)

```bash
# Requires services running
docker-compose up -d

# Run integration tests
pytest backend/tests/integration/ --live-server

# Cleanup
docker-compose down
```

### Test Coverage Goals

| Service | Coverage Target | Current |
|---------|-----------------|---------|
| menu-service | 70%+ | TBD |
| order-service | 70%+ | TBD |
| frontend | 60%+ | TBD |
| gateway | N/A | N/A |

---

## 📝 Creating Test Files

### Example: Menu Service Unit Test

File: `backend/menu-service/tests/test_main.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture(scope="function")
def test_db(monkeypatch):
    """Use test database for tests"""
    # monkeypatch.setenv("DATABASE_URL", "postgresql://test:test@localhost/test")
    yield

class TestMenuService:
    """Menu service endpoints"""

    def test_health_check(self):
        """GET /health should return 200"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_readiness_check(self):
        """GET /readiness should return 200"""
        response = client.get("/readiness")
        assert response.status_code == 200

    def test_list_menu_items(self, test_db):
        """GET /api/menu/items should return list"""
        response = client.get("/api/menu/items")
        assert response.status_code == 200
        data = response.json()
        assert "items" in data
        assert isinstance(data["items"], list)

    def test_get_menu_item(self, test_db):
        """GET /api/menu/items/{id} should return item"""
        response = client.get("/api/menu/items/1")
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "name" in data

    def test_invalid_menu_item(self, test_db):
        """GET /api/menu/items/999 should return 404"""
        response = client.get("/api/menu/items/999")
        assert response.status_code == 404
```

### Example: Order Service Unit Test

File: `backend/order-service/tests/test_main.py`

```python
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

class TestOrderService:
    """Order service endpoints"""

    def test_health_check(self):
        """GET /health should return 200"""
        response = client.get("/health")
        assert response.status_code == 200

    def test_create_order(self):
        """POST /api/orders should create order"""
        order_data = {
            "customer_name": "John Doe",
            "items": [
                {"menu_item_id": 1, "quantity": 2},
                {"menu_item_id": 3, "quantity": 1}
            ]
        }
        response = client.post("/api/orders", json=order_data)
        assert response.status_code == 201
        data = response.json()
        assert "id" in data
        assert data["customer_name"] == "John Doe"

    def test_get_order(self):
        """GET /api/orders/{id} should return order"""
        # Assuming order exists
        response = client.get("/api/orders/1")
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert "items" in data

    def test_list_orders(self):
        """GET /api/orders should return list"""
        response = client.get("/api/orders")
        assert response.status_code == 200
        data = response.json()
        assert "orders" in data or isinstance(data, list)
```

---

## 🚀 Local Development Workflow

### 1. Setup Local Environment

```bash
# Clone repository
git clone https://github.com/your-org/dinelite.git
cd dinelite

# Install Python dependencies
pip install -r backend/menu-service/requirements.txt
pip install -r backend/order-service/requirements.txt
pip install pytest pytest-cov black pylint

# Install Node dependencies
cd frontend
npm install
cd ..
```

### 2. Run Services Locally (Docker)

```bash
# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

### 3. Run Tests Locally

```bash
# Test menu-service
pytest backend/menu-service/

# Test order-service
pytest backend/order-service/

# Test with coverage
pytest backend/menu-service/ --cov=app --cov-report=html

# Test frontend (if configured)
cd frontend && npm test
```

### 4. Check Code Quality

```bash
# Lint Python code
pylint backend/menu-service/app/

# Check code formatting
black --check backend/menu-service/

# Auto-format code
black backend/menu-service/

# Lint frontend
cd frontend && npm run lint
```

### 5. Build Docker Images

```bash
# Build individual services
docker build -t classybites/menu-service backend/menu-service/
docker build -t classybites/order-service backend/order-service/
docker build -t classybites/gateway gateway/
docker build -t classybites/frontend frontend/

# Or use build script
bash scripts/docker-build.sh v1.0.0
```

---

## 🔄 CI/CD Workflow from Developer Perspective

### Step 1: Create Feature Branch

```bash
git checkout -b feature/add-pagination

# Make changes
vim backend/menu-service/app/main.py

# Add tests
vim backend/menu-service/tests/test_main.py

# Commit
git add .
git commit -m "feat: add pagination to menu items"
git push origin feature/add-pagination
```

### Step 2: Create Pull Request

Go to GitHub and create PR from `feature/add-pagination` to `main`

→ **PR Checks automatically run:**
```
Job 1: Lint & Test
  - Runs pylint on menu-service
  - Runs pytest on menu-service
  - Runs black --check
  → Should pass if tests pass locally

Job 2: SAST
  - Runs Bandit security scan
  → Should pass if no security issues

Job 3: Build
  - Builds Docker image for menu-service
  → Should pass if Dockerfile valid

Job 4: Scan
  - Runs Trivy vulnerability scan
  → Should pass unless critical vulnerabilities

Job 5: Frontend Check
  - ESLint and npm build (if changes)
  → Non-blocking, doesn't prevent merge

Job 6: Summary
  - Aggregates all results
  → Green ✅ = All checks passed
```

### Step 3: Code Review

Team member reviews code:
- Looks at changes
- Runs tests locally if needed
- Approves PR

### Step 4: Merge to Main

Click **Merge Pull Request**

→ **Release workflow automatically runs:**
```
Job 1: Build & Push
  - Builds Docker image
  - Pushes to docker.io/classybites/menu-service:latest
  - Also tags with commit SHA and version

Job 2: Update Helm
  - Updates Helm values.yaml with new image tags
  - Commits to main with signature

Job 3: Create Release
  - Generates changelog from commits
  - Creates GitHub Release

Job 4: Deploy Staging
  - Deploys to staging namespace using Helm
  - Waits for rollout

Job 5: Notify
  - Sends Slack notification
```

### Step 5: Manual Testing in Staging

```bash
# Get staging URL or port-forward
kubectl port-forward svc/gateway 8080:80 -n classybites-staging

# Test features
curl http://localhost:8080/api/menu/items

# Or run manual DAST
# Go to Actions → DAST Scan → Run workflow
```

### Step 6: Deploy to Production (Manual)

```bash
# Using Helm
helm install classybites ./helm/classybites-chart \
  -f values-prod.yaml \
  -n classybites \
  --create-namespace

# Or use ArgoCD (Phase 9)
```

---

## 📊 Checklist for PR Authors

Before creating a PR, ensure:

- ✅ Code runs locally (`docker-compose up`)
- ✅ Tests pass locally (`pytest backend/...`)
- ✅ Code formatted (`black backend/...`)
- ✅ No lint errors (`pylint backend/...`)
- ✅ Test coverage > 70% (`pytest ... --cov-fail-under=70`)
- ✅ Docstrings added (per function)
- ✅ No hardcoded passwords/secrets
- ✅ Database migrations included (if needed)
- ✅ CHANGELOG updated (if applicable)
- ✅ PR description explains changes

---

## 🔐 Security Scanning Details

###  SAST (Bandit)

What it checks:
- SQL injection vulnerabilities
- Hardcoded passwords/tokens
- Insecure use of cryptography
- Unsafe deserialization
- Command injection
- Path traversal

Common false positives:
```python
# This triggers Bandit but is safe in tests:
import password = "test123"  # nosec B105

# Mark as safe with comment:
command = f"bash -c {user_input}"  # nosec B602
```

### Container Scanning (Trivy)

What it checks:
- Known CVEs in dependencies
- Misconfigurations
- License issues
- Base image vulnerabilities

Fix vulnerabilities:
```bash
# Update base image
FROM python:3.11-slim-bullseye  # Older
FROM python:3.11-slim           # Newer

# Rebuild
docker build -t classybites/menu-service backend/menu-service/
docker run classybites/menu-service  # Verify works

# Push and wait for scan
```

### DAST (OWASP ZAP)

What it checks:
- XSS vulnerabilities
- CSRF issues
- Insecure authentication
- SQL injection
- Weak cryptography
- Security headers

Can't check (update securely):
- Secrets in code (caught by SAST)
- Dependency vulnerabilities (caught by Trivy)
- Business logic issues (manual review)

---

## 🆘 Common Issues & Solutions

### Tests Fail in CI but Pass Locally

```bash
# 1. Check Python version
python --version  # Should be 3.11

# 2. Create clean environment
python -m venv venv
source venv/bin/activate
pip install -r backend/menu-service/requirements.txt

# 3. Run exact same command as CI
pytest backend/menu-service/tests/ \
  --cov=app \
  --cov-report=xml \
  --cov-fail-under=70
```

### Image Too Large

```bash
# Check image size
docker images | grep classybites

# Reduce by:
# - Using Alpine base image (already done)
# - Removing __pycache__ (in .dockerignore)
# - Using multi-stage build (already done)
# - Removing test files from production image
```

### Bandit Reports False Positive

```yaml
# Mark as safe with comment
subprocess.run("ls -la", shell=True)  # nosec B602

# Or configure rules in .flake8/.bandit
# Example .bandit.yaml:
# skips: ['B602']  # subprocess with shell=True
```

### Trivy Detects Old Dependency

```bash
# Update requirements.txt
pip install --upgrade package-name

# Verify still works
pip install -r backend/menu-service/requirements.txt
pytest backend/menu-service/tests/

# Commit update
git add requirements.txt
git commit -m "chore: upgrade dependencies"
```

---

## 📚 Reference Documentation

### Useful Commands

```bash
# Check workflow syntax
yamllint .github/workflows/pr-checks.yml

# Test workflow locally (requires 'act')
act pull_request

# View recent workflow runs
gh run list

# Check specific run
gh run view --log <run-id>

# Re-run failed workflow
gh run rerun <run-id>

# View workflow YAML structure
gh workflow view pr-checks.yml
```

### Environment Variables in Tests

```python
import os

# Access environment variables
db_url = os.getenv("DATABASE_URL")
api_key = os.getenv("API_KEY")  # From GitHub secrets

# In pytest
@pytest.fixture(autouse=True)
def clear_env(monkeypatch):
    monkeypatch.delenv("SECRET_KEY", raising=False)
```

---

## ✨ Summary

**For Developers:**
1. Work on feature branch
2. Write tests
3. Run tests locally (`pytest ...`)
4. Create PR (tests run automatically)
5. Fix any failures
6. Get approval
7. Merge (release runs automatically)

**For DevOps:**
1. Monitor workflow runs
2. Investigate failures
3. Update CI/CD as needed
4. Manage secrets and credentials
5. Monitor security scan results

**Pipeline handles:**
✅ Linting & formatting  
✅ Unit testing  
✅ Security scanning  
✅ Image building  
✅ Container scanning  
✅ Release management  
✅ Helm updates  
✅ Deployment  
✅ Notifications  

Ready to start using CI/CD! 🚀

