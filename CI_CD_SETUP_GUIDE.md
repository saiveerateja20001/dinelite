# How to Setup GitHub Actions CI/CD

This guide walks you through setting up the CI/CD pipelines for ClassyBites.

---

## 1️⃣ Prerequisites

### Required
- GitHub repository (public or private)
- Docker Hub account (or private registry)
- Kubernetes cluster (for staging deployments)
- Git installed locally

### Optional
- Slack workspace (for notifications)
- OWASP ZAP installation (for local testing)

---

## 2️⃣ GitHub Repository Setup

### Step 1: Add Secrets

Go to your GitHub repository → **Settings** → **Secrets and variables** → **Actions**

Click **New repository secret** and add:

#### Docker Registry Credentials
```
Name: DOCKER_REGISTRY_USERNAME
Value: your-docker-username
```

```
Name: DOCKER_REGISTRY_PASSWORD
Value: your-docker-token
```

**⚠️ Important:** Use a Docker access token, NOT your password!

How to generate Docker token:
1. Go to https://hub.docker.com/settings/security
2. Click "New Access Token"
3. Grant read/write permissions
4. Copy token and paste in GitHub Secrets

```
Name: DOCKER_REGISTRY_URL
Value: docker.io
```

#### Kubernetes Configuration (for staging deployments)

```
Name: KUBE_CONFIG
Value: <base64-encoded kubeconfig>
```

To generate:
```bash
# Get your kubeconfig and encode it
cat ~/.kube/config | base64 | tr -d '\n'
# Copy the output and paste in GitHub Secrets
```

#### Slack Webhook (Optional)

```
Name: SLACK_WEBHOOK_URL
Value: https://hooks.slack.com/services/YOUR/WEBHOOK/URL
```

To generate Slack webhook:
1. Go to your Slack workspace
2. Create Slack App (https://api.slack.com/apps)
3. Enable Incoming Webhooks
4. Create New Webhook to Channel
5. Copy Webhook URL

---

## 3️⃣ Workflow Configuration

### Step 1: Create Workflows Directory

The workflows directory is already created:
```
.github/workflows/
├── pr-checks.yml
├── release.yml
└── dast.yml
```

These files were created in Phase 5.

### Step 2: Configure ZAP Rules (Optional)

Create `.zap/rules.tsv` for OWASP ZAP configuration:

```bash
mkdir -p .zap
```

Content of `.zap/rules.tsv`:
```
# OWASP ZAP Rules Configuration
# Format: rule_id:severity_code

# Severity codes:
# 1: CRITICAL
# 2: HIGH
# 3: MEDIUM
# 4: LOW
# 5: INFORMATIONAL

# Examples - customize based on your app:

# Charset - Lower severity
10011:4

# X-Content-Type-Options Header - Medium
10035:3

# X-Frame-Options Header - Medium
10034:3

# Information Disclosure - High
10037:2

# Strict-Transport-Security Header - Medium
10038:3

# Missing Anti-CSRF Token - High
20012:2

# Insecure Authentication - Critical
40014:1

# SQL Injection - Critical
40018:1

# Cross Site Scripting (XSS) - High
40019:2
```

Commit this file:
```bash
git add .zap/
git commit -m "Add OWASP ZAP configuration"
git push origin main
```

---

## 4️⃣ Branch Protection Rules

### Set up PR Requirements

1. Go to **Settings** → **Branches**
2. Click **Add rule** under "Branch protection rules"
3. Enter branch name pattern: `main`
4. Enable these options:

```
☑ Require status checks to pass before merging
   - Select these checks:
   ☑ lint-and-test
   ☑ sast
   ☑ scan

☑ Require branches to be up to date before merging

☑ Require code reviews before merging
   - Require number of reviewers: 1

☑ Dismiss stale pull request approvals when new commits are pushed
```

---

## 5️⃣ Testing Locally (Optional)

### Install GitHub Actions Emulator

```bash
# Install 'act' - GitHub Actions emulator
#For macOS
brew install act

# For Linux
curl https://raw.githubusercontent.com/nektos/act/master/install.sh | sudo bash

# Verify installation
act --version
```

### Run PR Checks Locally

```bash
# Simulate PR checks
act pull_request -j lint-and-test

# Run all jobs
act

# Run with debug output
act --verbose
```

### Run Release Workflow Locally

```bash
# Simulate release workflow
act push --event-path=/path/to/event.json
```

---

## 6️⃣ Manual Workflow Triggers

### Trigger DAST Scan

1. Go to your GitHub repository
2. Click **Actions** tab
3. Select **DAST Scan** workflow on the left
4. Click **Run workflow** button
5. Select options:
   - Environment: `staging`
   - Scan type: `baseline`
6. Click **Run workflow**

### Trigger PR Checks Manually

```bash
# Create feature branch and commit
git checkout -b feature/my-feature
git add .
git commit -m "My feature"
git push origin feature/my-feature

# Create PR on GitHub
# PR Checks automatically trigger
```

---

## 7️⃣ Monitoring Workflows

### Check Workflow Status

1. Go to **Actions** tab in your GitHub repository
2. Click on the workflow run
3. View detailed logs for each job

### Check PR Status

1. Go to your open PR
2. Scroll to the bottom to see checks:
   ```
   ✅ Lint & Test
   ✅ SAST
   ✅ Build
   ✅ Scan
   ✅ Frontend Check
   → Ready to review
   ```

### Download Artifacts

1. Go to workflow run
2. Scroll down to "Artifacts" section
3. Download reports (SBOM, security reports, etc.)

---

## 8️⃣ Common Commands

### Create and Push PR

```bash
# Create feature branch
git checkout -b feature/add-sorting
git add backend/menu-service/app/main.py
git commit -m "Add sorting to menu items"
git push origin feature/add-sorting

# Open PR on GitHub
# Actions tab will show workflow running
```

### Create Release

```bash
# Tag the commit
git tag v1.2.3
git push origin v1.2.3

# Or let it trigger from main automatically
# Release workflow runs and creates GitHub Release
```

### View Logs

```bash
# Using GitHub CLI (if installed)
gh run list
gh run view <run-id> --log

# Or view in web browser
# GitHub → Actions → Click run → Click job → View logs
```

---

## 9️⃣ Troubleshooting

### Workflow Not Triggering

**Problem:** PR created but no checks running

**Solution:**
```bash
# Check workflows are in correct location
ls -la .github/workflows/

# Verify YAML syntax
yamllint .github/workflows/pr-checks.yml

# Push to trigger
git add .github/workflows/
git commit -m "Fix workflow"
git push origin main
```

### Docker Push Fails

**Problem:** `Error: denied: requested access to the resource is denied`

**Solution:**
```bash
# 1. Verify secrets are set
# Go to Settings → Secrets → Verify names match

# 2. Test Docker credentials locally
docker login -u $DOCKER_USERNAME -p $DOCKER_PASSWORD

# 3. Ensure using token, not password
# Generate new token at https://hub.docker.com/settings/security
```

### Tests Fail in CI but Pass Locally

**Problem:** Pytest passes locally but fails in GitHub Actions

**Solution:**
```bash
# 1. Check Python version matches
python --version  # Should be 3.11

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate      # Windows

# 3. Install exact dependencies
pip install -r backend/menu-service/requirements.txt

# 4. Run same commands as workflow
pytest backend/menu-service/tests/ --cov=app --cov-fail-under=70
```

### Helm Update Fails

**Problem:** `fatal: Could not read Username`

**Solution:**
```bash
# Verify git config in workflow
git config user.name "GitHub Actions"
git config user.email "actions@github.com"

# Verify GITHUB_TOKEN has write permissions
# GitHub Actions automatically provides this token
```

---

## 🔟 Next Steps

### 1. Add Real Tests

Add unit tests to your services:

```bash
# Create tests directory
mkdir -p backend/menu-service/tests

# Create test file
cat > backend/menu-service/tests/test_main.py << 'EOF'
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200

def test_menu_items():
    response = client.get("/api/menu/items")
    assert response.status_code == 200
    assert "items" in response.json()
EOF

git add backend/menu-service/tests/
git commit -m "Add unit tests"
git push origin develop
```

### 2. Add Code Formatting

Install code formatters locally:

```bash
# Install black for auto-formatting
pip install black

# Auto-format code
black backend/

# Check formatting (what CI checks)
black --check backend/
```

### 3. Enable Slack Notifications

Edit `.github/workflows/release.yml` and uncomment Slack sections:

```yaml
- name: Send Slack notification
  # Already configured - just needs SLACK_WEBHOOK_URL secret
```

### 4. Add More Tests

Create comprehensive test coverage:

```python
# More test examples
def test_create_order():
    response = client.post("/api/orders", json={
        "items": [{"id": 1, "quantity": 2}],
        "customer": "John Doe"
    })
    assert response.status_code == 201

def test_invalid_menu_item():
    response = client.post("/api/orders", json={
        "items": [{"id": 999, "quantity": 1}],
        "customer": "John Doe"
    })
    assert response.status_code == 400
```

---

## 📚 Reference

### Workflow Files Location

```
.github/workflows/
├── pr-checks.yml          # 250+ lines
├── release.yml            # 300+ lines
└── dast.yml               # 250+ lines
```

### Key Files Modified

- `.github/workflows/*` - All workflow files
- `.zap/rules.tsv` - OWASP ZAP configuration
- `Repository Secrets` - Credentials in GitHub

### Environment Variables Available

```yaml
# Always available in GitHub Actions
GITHUB_SHA              # Current commit SHA
GITHUB_REF              # Current branch/tag
GITHUB_REPOSITORY       # repo owner/name
GITHUB_ACTOR            # Who triggered workflow
GITHUB_EVENT_NAME       # pull_request, push, etc.

# Set in workflow env section
REGISTRY                # docker.io
REGISTRY_USERNAME       # From secrets
REGISTRY_PASSWORD       # From secrets
```

---

## ✨ Success Indicators

✅ **Workflows are working when:**
- PR created → Checks appear within 1-2 minutes
- Checks show ✅ or ❌ status
- All jobs complete
- Comments appear on PR with results

✅ **Release workflow working when:**
- Code merged → Images pushed to Docker Hub
- `docker pull classybites/menu-service` works
- GitHub Release created with changelog
- Helm values updated with new tags

✅ **DAST workflow working when:**
- Manual trigger → Staging deployed
- Scan completes → Report generated
- Slack notification received
- Staging cleanup completed

---

## 🎯 You're All Set!

Your CI/CD pipeline is now fully configured with:

✅ Automated PR checks (lint, test, security scan)  
✅ Automated release & deployment  
✅ Security scanning (SAST, container scan, DAST)  
✅ GitOps-ready commits  
✅ Slack notifications  
✅ Comprehensive logging & artifacts  

**Next:** Create your first PR and watch the magic happen! 🚀

