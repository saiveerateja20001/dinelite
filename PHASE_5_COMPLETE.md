# ClassyBites - Phase 5: CI/CD Pipelines - COMPLETE

This phase implements fully automated CI/CD pipelines using GitHub Actions for continuous integration, security scanning, building, and deployment.

---

## ✅ Phase 5 Deliverables

### GitHub Actions Workflows

**CI/CD Workflow Files**
- ✅ `.github/workflows/pr-checks.yml` - Pull request checks (lint, test, SAST, build, scan)
- ✅ `.github/workflows/release.yml` - Release workflow (build, push, update Helm, deploy)
- ✅ `.github/workflows/dast.yml` - Dynamic security scanning (OWASP ZAP)

**Documentation**
- ✅ `PHASE_5_CI_CD.md` - Comprehensive CI/CD pipeline planning and documentation

---

## 🎯 Pipeline Architecture

### Workflow 1: PR Checks (`pr-checks.yml`)

**Triggers:** Pull requests, manual dispatch

**Pipeline Steps:**
```
PR Created
    ↓
1. Lint & Test
   - pylint (Python code quality)
   - black --check (code formatting)
   - pytest (unit tests with coverage)
   ↓
2. SAST (Bandit)
   - Security code scan
   - Fail on HIGH/CRITICAL
   ↓
3. Build Docker Images
   - Build all service images (menu, order, gateway)
   - Cache layers
   ↓
4. Container Scan (Trivy)
   - Scan for vulnerabilities
   - Fail on CRITICAL
   - Upload SARIF to GitHub Security tab
   ↓
5. Frontend Checks
   - ESLint
   - Build verification
   ↓
✅ All checks pass → PR ready to review
❌ Any check fails → Comment on PR with failure details
```

**Key Features:**
- Parallel jobs for speed
- Matrix strategy for multiple services
- Coverage reporting to Codecov
- PR comments with inline results
- Artifacts uploaded for review

---

### Workflow 2: Release (`release.yml`)

**Triggers:** Push to main, release tags, manual dispatch

**Pipeline Steps:**
```
Code Merged to Main / Tag Created
    ↓
1. Build & Push Images
   - Build Docker images
   - Push to Docker Hub (or custom registry)
   - Tag: latest, semver, commit SHA
   - Generate SBOM (Software Bill of Materials)
   ↓
2. Update Helm Chart
   - Clone repository
   - Update image tags in values.yaml
   - Commit changes with signature
   - Push back to main (GitOps)
   ↓
3. Create GitHub Release
   - Generate changelog
   - Attach SBOM reports
   - Create release notes
   ↓
4. Deploy to Staging (Optional)
   - Use Helm to deploy
   - Wait for rollout
   - Verify all services running
   ↓
✅ Release created → Ready for production deployment
```

**Key Features:**
- Semantic versioning support
- Automatic changelog generation
- SBOM generation for supply chain security
- GitOps-ready (commits back to repo)
- Slack notifications on success/failure

---

### Workflow 3: DAST (`dast.yml`)

**Triggers:** Manual dispatch, scheduled (Fridays 2 AM UTC)

**Pipeline Steps:**
```
Manual Trigger / Scheduled Time
    ↓
1. Setup Staging
   - Deploy latest code to staging
   - Wait for services ready
   - Get application URL
   ↓
2. OWASP ZAP Baseline Scan
   - Fast scan of all pages
   - Passive checks only
   - Report findings
   ↓
3. OWASP ZAP Full Scan (Optional)
   - Complete vulnerability scan
   - Active attacks
   - More comprehensive
   ↓
4. OWASP ZAP API Scan
   - Scan REST API endpoints
   - Uses OpenAPI spec if available
   ↓
5. Generate Report
   - Consolidate all findings
   - Upload artifacts
   - Comment on PR if applicable
   - Send Slack notification
   ↓
6. Cleanup
   - Delete staging environment
   - Free up resources
   ↓
📊 Security report generated
```

**Key Features:**
- Automatic staging deployment
- Multiple scan types (baseline, full, API)
- Findings aggregation
- Scheduled recurring scans
- Automatic cleanup

---

## 📊 Workflow Jobs Summary

### PR Checks Workflow Jobs

| Job | Purpose | Duration | Required |
|-----|---------|----------|----------|
| `lint-and-test` | Code quality & unit tests | ~2-3 min | ✅ Yes |
| `sast` | Security scanning (Bandit) | ~1 min | ✅ Yes |
| `build` | Build Docker images | ~5-8 min | ✅ Yes |
| `scan` | Container scanning (Trivy) | ~2-3 min | ✅ Yes |
| `frontend-check` | Frontend linting & build | ~1-2 min | ⚠️ Non-blocking |
| `summary` | Aggregate results | <1 min | ✅ Yes |

**Total PR Checks Duration:** ~12-18 minutes

---

### Release Workflow Jobs

| Job | Purpose | Condition | Duration |
|-----|---------|-----------|----------|
| `build-and-push` | Build & push images | Always | ~5-8 min |
| `update-helm` | Update Helm chart | Always | <1 min |
| `create-release` | Create GitHub release | Only on tags | <1 min |
| `deploy-staging` | Deploy to staging | Push to main | ~3-5 min |
| `notify` | Send notifications | Always | <1 min |

**Total Release Duration:** ~10-15 minutes

---

## 🔧 Configuration Required

### GitHub Repository Secrets

Add these secrets in: **Settings → Secrets and variables → Actions**

```yaml
# Docker Registry Credentials
DOCKER_REGISTRY_USERNAME=your-docker-username
DOCKER_REGISTRY_PASSWORD=your-docker-token  # not password!
DOCKER_REGISTRY_URL=docker.io               # or your registry

# Kubernetes Configuration (Base64 encoded)
KUBE_CONFIG=<base64-encoded kubeconfig>

# Slack Webhook (Optional)
SLACK_WEBHOOK_URL=https://hooks.slack.com/services/YOUR/WEBHOOK/URL

# GitHub Token (Auto-provided, not needed to set)
# GITHUB_TOKEN is automatically available
```

### Local Setup

```bash
# Create .zap/rules.tsv for ZAP configuration
mkdir -p .zap
cat > .zap/rules.tsv << 'EOF'
# OWASP ZAP rules - customize as needed
# 1: CRITICAL
# 2: HIGH
# 3: MEDIUM
# 4: LOW
# 5: INFORMATIONAL

# Example: Exclude rule 10011 (Charset)
10011:4
EOF

# Add to repository
git add .zap/
git commit -m "Add OWASP ZAP configuration"
```

---

## 🚀 Usage Examples

### Example 1: Creating a Pull Request

```bash
# Create feature branch
git checkout -b feature/add-menu-filtering
git add backend/menu-service/app/main.py
git commit -m "Add menu item filtering"
git push origin feature/add-menu-filtering

# Open PR on GitHub
# → PR Checks workflow automatically runs
# → Wait for all checks to pass (green checkmarks)
# → Submit for code review
# → Once approved, click "Merge"
```

**Expected Output:**
```
✅ Lint & Test - PASSED
✅ SAST - PASSED
✅ Build - PASSED
✅ Scan - PASSED
✅ Frontend Check - PASSED
✅ Summary - PASSED

→ Safe to merge!
```

---

### Example 2: Releasing a New Version

```bash
# Once PR is merged, tag the release
git tag v1.2.3
git push origin v1.2.3

# Or merge to main (if release workflow triggers on main)
git checkout main
git pull origin main

# → Release workflow automatically runs
# → Images built and pushed to Docker Hub
# → Helm chart updated
# → GitHub Release created
# → Staging deployed (if enabled)
```

**Result:**
```
✅ Images pushed:
   - docker.io/classybites/menu-service:v1.2.3
   - docker.io/classybites/order-service:v1.2.3
   - docker.io/classybites/gateway:v1.2.3

✅ Helm values updated with new tags

✅ GitHub Release created (with changelog + SBOMs)

✅ Staging deployment complete
```

---

### Example 3: Running Security Scan

```bash
# Go to GitHub Actions tab
# → Click "DAST Scan" workflow
# → Click "Run workflow" button
# → Select environment: staging
# → Select scan type: baseline
# → Click "Run workflow"

# Monitor the run:
# → Setup Staging (deploy latest code)
# → OWASP ZAP Baseline Scan (run tests)
# → Generate Report (consolidate findings)
# → Cleanup (delete staging)
```

**Expected Output:**
```
✅ Staging deployed
✅ Baseline scan completed
📊 Security report generated
✅ Staging cleanup complete

→ Check artifacts for detailed report
→ Review findings in GitHub Security tab
```

---

## 📋 Workflow Triggers

### PR Checks Trigger Points

```yaml
# Triggers automatically on:
- Pull requests opened/updated
- Push to main or develop branches
- Manual dispatch (workflow_dispatch)

# Conditions for running:
- Changed code in backend/
- Changed Docker files
- Changed Helm charts
```

### Release Trigger Points

```yaml
# Triggers automatically on:
- Push to main branch
- Push of tags matching v*.*.*
- Manual dispatch

# Example:
git tag v1.2.3
git push origin v1.2.3  # → Release workflow runs
```

### DAST Trigger Points

```yaml
# Triggers on:
- Manual dispatch (workflow_dispatch)
- Scheduled: Every Friday 2 AM UTC
- Can specify environment and scan type

# Manual example:
# GitHub Actions → DAST Scan → Run workflow
```

---

## 🔐 Security Pipeline

### Data Flow Protection

```
Source Code
    ↓
PR Checks (Lint/Test/SAST)
    ↓
Code Review (Human approval)
    ↓
Merge to Main
    ↓
Release Workflow (Build/Scan/Push)
    ↓
Signed Release + SBOM
    ↓
Deployment (via Helm with image digest)
    ↓
Post-Deploy DAST (Verify security)
```

### Vulnerability Management

**Detection → Reporting → Remediation:**

1. **Detection:**
   - Bandit: Source code vulnerabilities
   - Trivy: Container image vulnerabilities
   - OWASP ZAP: Runtime vulnerabilities

2. **Reporting:**
   - GitHub Security tab (SARIF format)
   - PR comments (inline feedback)
   - Slack notifications
   - Artifacts (reports)

3. **Remediation:**
   - Fix code issues
   - Update dependencies
   - Rebuild and test
   - Redeploy

---

## 📊 Monitoring & Alerts

### GitHub Actions Dashboard

```
Repository → Actions tab
├── All workflows listed
├── Filter by status (success/failure)
├── View logs for debugging
└── Monitor duration trends
```

### PR Status Badges

```
Your PR will show:
✅ All checks have passed (green)
❌ Some checks have failed (red)
```

### Slack Notifications

```
Release succeeded:
✅ Release Successful
   Branch: main
   Version: v1.2.3
   Author: john.doe

Release failed:
❌ Release workflow failed
   Branch: main
   Commit: abc123
   Author: john.doe
```

---

## 🛠️ Troubleshooting

### Common Issues & Solutions

**Issue 1: Docker Push Fails**
```
Error: denied: requested access to the resource is denied
Solution: 
- Check DOCKER_REGISTRY_USERNAME and DOCKER_REGISTRY_PASSWORD
- Ensure credentials are set in GitHub Secrets
- Verify Docker token (not password) is used
```

**Issue 2: Trivy Report "CRITICAL" Vulnerability**
```
Error: trivy found CRITICAL severity
Solution:
- Update base image to latest secure version
- Update dependencies in requirements.txt
- Rebuild and rescan
```

**Issue 3: Tests Fail Locally But Pass in CI**
```
Cause: Environment differences
Solution:
- Check Python version (use 3.11)
- Install exact dependencies: pip install -r requirements.txt
- Run same commands locally as CI
```

**Issue 4: Helm Update Fails**
```
Error: failed to update Helm chart
Solution:
- Verify git configuration (user.name, user.email)
- Check GITHUB_TOKEN permissions
- Verify values.yaml file format (valid YAML)
```

---

## 📈 Performance Optimization

### Workflow Duration

**Current:** ~15-20 minutes per PR check

**Optimization Strategies:**

1. **Use Caching**
   ```yaml
   - uses: actions/cache@v3
     with:
       path: ~/.cache/pip
       key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
   ```

2. **Parallel Jobs**
   - Already using matrix strategy
   - Lint, SAST, build running in parallel

3. **Skip Unnecessary Checks**
   ```yaml
   if: contains(github.event.head_commit.modified, 'backend/')
   ```

4. **Faster Container Scans**
   - Use Trivy cache
   - Scan only changed layers

---

## ✨ What's Automated

### Pre-Merge Checks ✅

- ✅ Code style (black, pylint)
- ✅ Unit tests coverage (pytest)
- ✅ Security scan (Bandit)
- ✅ Docker image build
- ✅ Container scan (Trivy)
- ✅ Frontend linting
- ✅ Results commented on PR

### Post-Merge Automation ✅

- ✅ Docker image build & push
- ✅ Helm chart value updates
- ✅ Commit back to main (GitOps)
- ✅ GitHub Release creation
- ✅ SBOM generation
- ✅ Staging deployment
- ✅ Slack notifications

### Manual & Scheduled ⏰

- ⏰ OWASP ZAP DAST scans (weekly)
- ⏰ Full security reports (downloadable)
- ��️ Manual workflow triggers available

---

## 🎓 Best Practices

1. **Keep Secrets Secure** - Use GitHub Secrets, never log them
2. **Fail Fast** - Run quick checks before slow ones
3. **Caching** - Cache Docker layers and pip packages
4. **Clear Logs** - Use descriptive output for debugging
5. **Documentation** - Document expected failures vs real issues
6. **Testing** - Run workflows locally with act (GitHub Actions emulator)
7. **Notifications** - Alert on failures so devs know immediately
8. **Versioning** - Lock action versions to avoid breaking changes
9. **Review** - Always require human code review before merge
10. **Monitor** - Track workflow performance metrics over time

---

## 🔄 Integration Points

### With Version Control

- ✅ Push triggers → Release workflow
- ✅ PR opened → Checks workflow
- ✅ Merge approved → Auto-deployment ready
- ✅ Tag created → Release notes generated

### With Container Registry

- ✅ Build → Push to Docker Hub
- ✅ Tag with version + latest + SHA
- ✅ SBOM generated for supply chain

### With Kubernetes

- ✅ Helm values auto-updated
- ✅ Images pulled from registry
- ✅ Rollout verified before moving on

### With Slack

- ✅ Release notifications
- ✅ Failure alerts
- ✅ Security scan results

---

## 📚 Next Steps

### Phase 6: HA & Autoscaling (Already configured in Helm)

The heavy lifting is done:
- ✅ HPA (Horizontal Pod Autoscaler) templates ready
- ✅ PDB (Pod Disruption Budgets) configured
- ✅ Resource requests/limits set
- ✅ Anti-affinity rules in place

Just enable in Helm values:
```bash
helm install classybites ./helm/classybites-chart \
  -f values-prod.yaml \
  --set menuService.hpa.enabled=true \
  --set orderService.hpa.enabled=true \
  --set gateway.hpa.enabled=true
```

---

### Phase 7: AWS Migration (Phase 8)

Will require:
- ✅ ECR registry setup (instead of Docker Hub)
- ✅ RDS database (instead of self-managed Postgres)
- ✅ ALB Ingress Controller (instead of NGINX)
- ✅ IRSA (IAM Roles for Service Accounts)
- ✅ AWS Secrets Manager integration

---

### Phase 9: ArgoCD GitOps (Integration with Phase 5)

Will leverage:
- ✅ Helm chart already templated
- ✅ Values auto-updated by release workflow
- ✅ Git commits trigger deployments
- ✅ Full GitOps workflow enabled

---

## 📋 Phase 5 Complete Checklist

- ✅ PR Checks workflow (6 jobs, 15+ steps)
- ✅ Release workflow (5 jobs, build/push/update/notify)
- ✅ DAST workflow (6 jobs, scan/report/cleanup)
- ✅ GitHub Actions configuration
- ✅ Docker registry integration
- ✅ Kubernetes deployment integration
- ✅ Slack notifications
- ✅ Security scanning (Bandit, Trivy, OWASP ZAP)
- ✅ GitOps-ready commits
- ✅ Comprehensive documentation

---

## 🎯 Summary

**Phase 5 delivers fully automated CI/CD:**

✅ **Continuous Integration** - Every PR checked automatically  
✅ **Code Quality** - Linting, formatting, testing enforced  
✅ **Security** - SAST, container scans, DAST testing  
✅ **Continuous Deployment** - Auto-push on merge  
✅ **GitOps Ready** - Commits back to repo automatically  
✅ **Observability** - Slack alerts + GitHub integration  
✅ **Compliance** - SBOM generation for supply chain  

**Pipeline is now fully automated front-to-back:**

Developer commits code → Tests run → Security checks → Image pushed → Helm updated → Ready to deploy

**Ready to proceed to Phase 6 - HA & Autoscaling?** 🚀

Or skip ahead to Phase 8 - AWS Migration? 🌩️

