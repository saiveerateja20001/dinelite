# ClassyBites - Phase 5: CI/CD Pipelines

This phase implements automated testing, security scanning, building, and deployment using GitHub Actions.

---

## 🎯 Overview

**CI/CD Pipeline Goals:**

1. **Continuous Integration (CI)** - Automated testing on every pull request
2. **Code Quality** - Linting and static analysis
3. **Security** - Container scanning, SAST, DAST
4. **Continuous Deployment (CD)** - Automated builds and registry pushes
5. **GitOps Ready** - Updates committed back to repository

---

## 📊 Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                  Pull Request Opened                         │
└────────────────────────────┬────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  PR Checks (1)  │  - Lint (pylint, black)
                    │                 │  - Test (pytest)
                    │  SAST (2)       │  - Bandit (security)
                    │                 │  - Build Docker images
                    │  Image Scan (3) │  - Trivy (CRITICAL fail)
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │ All Checks Pass?│
                    └────────┬────────┘
                             │
              ┌──────────────┴──────────────┐
           YES│                             │NO
              │                    Close PR with status
              │
         ┌────▼─────────────────────┐
         │ Code Review & Approval   │
         └────┬─────────────────────┘
              │
         ┌────▼──────────────────────────────┐
         │  Merge to Main / Push Release Tag │
         └────┬──────────────────────────────┘
              │
         ┌────▼──────────────────────────────────────────┐
         │         Release Workflow (CD)                 │
         │                                               │
         │  - Build & Push Images to Registry            │
         │  - Update Helm Chart Image Tags               │
         │  - Commit Changes (GitOps)                    │
         │  - Create Release Notes                       │
         └────┬──────────────────────────────────────────┘
              │
         ┌────▼────────────────────────┐
         │  Deploy to Production        │  Optional:
         │  (Manual or via ArgoCD)      │  - Run DAST tests
         │                              │  - Smoke tests
         └────────────────────────────┘
```

---

## 🔄 CI/CD Workflows

### Workflow 1: PR Checks (`.github/workflows/pr-checks.yml`)

**Trigger:** Pull requests and manual dispatch

**Jobs:**

#### 1A. Lint & Test
```yaml
- Checkout code
- Set up Python 3.11
- Install dependencies
- Run pylint (Python linting)
- Run black --check (code formatting)
- Run pytest (unit tests)
```

#### 1B. SAST Scanning
```yaml
- Run Bandit (security code scan)
- Fail on HIGH/CRITICAL issues
```

#### 1C. Build & Scan Images
```yaml
- Build Docker images (menu-service, order-service, frontend, gateway)
- Scan with Trivy
- Fail on CRITICAL vulnerabilities
- Report results as GitHub annotations
```

**Result:** ✅ or ❌ status visible on PR

---

### Workflow 2: Release (`.github/workflows/release.yml`)

**Trigger:** Push to main branch or release tags

**Jobs:**

#### 2A. Build & Push
```yaml
- Build Docker images
- Push to registry (Docker Hub / private registry)
- Tag images: latest, version tag
```

#### 2B. Update Helm Chart
```yaml
- Clone repository
- Update image tags in values.yaml
- Commit changes with signature
- Push back to main (GitOps)
```

#### 2C. Create Release
```yaml
- Generate release notes
- Attach artifacts
- Create GitHub Release
```

**Result:** Production deployment ready

---

### Workflow 3: DAST (`.github/workflows/dast.yml`)

**Trigger:** Manual dispatch (after deployment to staging)

**Jobs:**

#### 3A. Deploy to Staging
```yaml
- Deploy using Helm to staging namespace
- Wait for all pods ready
```

#### 3B. Run OWASP ZAP
```yaml
- Baseline scan of running application
- Report vulnerabilities
- Fail if HIGH/CRITICAL found
```

#### 3C. Cleanup
```yaml
- Delete staging deployment
```

**Result:** Security report

---

## 🛠️ Tools & Configurations

### Linting & Testing

**pylint** - Python code quality
```bash
pylint --fail-under=8.0 backend/
```

**black** - Python code formatting
```bash
black --check backend/
```

**pytest** - Unit testing
```bash
pytest backend/ --cov=app --cov-fail-under=80
```

### Security Scanning

**Bandit** - SAST (Static Application Security Testing)
```bash
bandit -r backend/ -ll  # Only report LOW and above
```

**Trivy** - Container vulnerability scanning
```bash
trivy image --severity CRITICAL,HIGH classybites/menu-service:latest
```

**OWASP ZAP** - DAST (Dynamic Application Security Testing)
```bash
zaproxy -cmd -quickurl http://staging.classybites:80 \
        -quickout report.html
```

---

## 📋 GitHub Actions Secrets

**Required secrets** (set in GitHub repository settings):

```
DOCKER_REGISTRY_USERNAME  - Docker Hub username (or registry)
DOCKER_REGISTRY_PASSWORD  - Docker Hub token (or registry password)
DOCKER_REGISTRY_URL       - docker.io (or custom registry)
GH_TOKEN                  - GitHub token (auto-provided by GitHub)
```

**Optional secrets** (for advanced deployments):

```
AWS_ACCESS_KEY_ID         - For AWS deployments (Phase 8)
AWS_SECRET_ACCESS_KEY     - For AWS deployments
SLACK_WEBHOOK_URL         - For Slack notifications
```

---

## 🚀 Workflow Execution

### Example 1: Creating a Pull Request

```bash
# On feature branch
git checkout -b feature/add-pagination
# ... make changes ...
git commit -am "Add pagination to menu items"
git push origin feature/add-pagination

# Open pull request on GitHub
# → PR Checks workflow automatically triggers
# → All checks must pass before merge
```

### Example 2: Merging to Main

```bash
# Approve and merge PR on GitHub
# → Release workflow automatically triggers
# → Docker images built and pushed
# → Helm values updated
# → Changes committed back to main
```

### Example 3: Running DAST Manually

```bash
# On GitHub Actions tab
# → Click "Run workflow"
# → Select DAST workflow
# → Click "Run workflow" button
# → Monitor deployment and scanning
```

---

## 📊 Pipeline Status

### Check Status in GitHub

1. **Pull Request View:**
   - Green ✅ = All checks passed
   - Red ❌ = Some checks failed
   - Click details to see logs

2. **Actions Tab:**
   - View all workflow runs
   - Filter by branch, status, or workflow
   - Click run to see full details

3. **Commit History:**
   - Green checkmark = Checks passed
   - Red X = Checks failed

---

## 🔍 Debugging Failed Workflows

### Common Issues

**Issue 1: Docker Build Fails**
```
Error: image build failed
Solution: Check Dockerfile for syntax errors or missing dependencies
```

**Issue 2: Trivy Reports CRITICAL**
```
Error: trivy found CRITICAL severities
Solution: Update dependencies in Dockerfile (use newer base image)
```

**Issue 3: Bandit Reports Issues**
```
Error: bandit found security issues
Solution: Fix code or add # nosec comment with justification
```

**Issue 4: Tests Fail**
```
Error: pytest failed with exit code 1
Solution: Check py test output for specific test failures
```

### Debug Steps

1. **View Full Logs:**
   - Click workflow run → Click failed job → Expand sections

2. **Run Locally:**
   ```bash
   # Run same commands that workflow runs
   pylint backend/
   bandit -r backend/
   docker build -t classybites/menu-service:test backend/menu-service/
   ```

3. **Check Dependencies:**
   ```bash
   # Make sure all required tools installed
   python --version
   docker --version
   trivy --version
   ```

---

## 📈 Metrics & Reporting

### Code Quality Metrics

Track these metrics over time:

- **Test Coverage:** % of code covered by tests (target: 80%+)
- **Linting Score:** pylint score 7.0-10.0 (target: 8.5+)
- **Security Issues:** Count of Bandit findings (target: 0 CRITICAL/HIGH)
- **Image Vulnerabilities:** Count by severity (target: 0 CRITICAL)

### Workflow Performance

- **PR Check Duration:** Typical 5-15 minutes
- **Build Time:** ~2-3 minutes per service
- **Scan Time:** ~1-2 minutes (Trivy)
- **Total PR to Deploy:** ~30-45 minutes start to finish

---

## 🔐 Security Best Practices

### 1. Secrets Management

✅ **DO:**
```yaml
- name: Push to Docker Hub
  env:
    DOCKER_PASSWORD: ${{ secrets.DOCKER_REGISTRY_PASSWORD }}
  run: echo "$DOCKER_PASSWORD" | docker login -u ${{ secrets.DOCKER_REGISTRY_USERNAME }} --password-stdin
```

❌ **DON'T:**
```yaml
- run: docker login -u user -p hardcoded_password
```

### 2. Scan Results Analysis

Always review security scan results:
- **CRITICAL/HIGH:** Fix immediately
- **MEDIUM:** Plan fix in next sprint
- **LOW:** Document and consider workarounds

### 3. Container Image Tags

- **PR:** Tag with `pr-<number>`
- **Main:** Tag with `latest` and `sha-<short-commit-hash>`
- **Release:** Tag with semantic version `v1.2.3`

### 4. Artifact Retention

```yaml
# Keep artifacts only 30 days to save storage
retention-days: 30
```

---

## 🔄 Integration with Git

### Branch Protection

Enable in GitHub repository settings:

1. **Require PR Reviews:** Minimum 1 approval
2. **Require Status Checks:** PR Checks must pass
3. **Require Branches Up to Date:** Before merging
4. **Require Signed Commits:** Optional but recommended

### Commit Signing

```bash
# Configure Git to sign commits
git config --global user.signingkey YOUR_GPG_KEY
git config --global commit.gpgsign true

# Now all commits are signed
git commit -am "message"  # Automatically signed
```

---

## 📚 Workflow Examples

### Example: PR with Multiple Reviewers

```
Feature branch → Create PR → Checks run → Fix issues
→ Re-push → Checks re-run → Request review
→ Reviewer adds comments → Address comments
→ Approve → Merge → Release workflow runs → Deployed
```

### Example: Hotfix to Production

```
Main branch → Create hotfix branch
→ Fix critical bug → Create PR
→ Expedite checks → Merge with approval
→ Release workflow immediately deploys → Monitoring
```

### Example: Scheduled Security Scan

```yaml
# Run DAST every Friday at 2 AM UTC
schedule:
  - cron: '0 2 * * 5'
```

---

## 🎯 What's Automated

✅ **Automatically Triggered:**
- Lint (pylint, black)
- Unit tests (pytest)
- SAST (Bandit)
- Build Docker images
- Container scanning (Trivy)
- Push to registry
- Update Helm chart values
- Commit and push changes
- Create releases

⚙️ **Manual Triggers:**
- DAST (OWASP ZAP) scanning
- Staging deployments
- Production deployments (can be manual or auto)

---

## 🚀 Next Steps

### 1. Set GitHub Secrets

In GitHub repository → Settings → Secrets and variables → Actions:

```
DOCKER_REGISTRY_USERNAME = your-docker-username
DOCKER_REGISTRY_PASSWORD = your-docker-token
DOCKER_REGISTRY_URL = docker.io
```

### 2. Push Workflows

```bash
git add .github/workflows/
git commit -m "Add CI/CD workflows (Phase 5)"
git push origin main
```

### 3. Verify Workflows

- Go to GitHub Actions tab
- Verify all workflows appear (pr-checks, release, dast)
- Manual trigger DAST to test

### 4. Enable Branch Protection

- Repository → Settings → Branches
- Add rule for `main` branch
- Require PR Checks to pass

---

## 📊 Pipeline Monitoring

### GitHub Actions Dashboard

```
Repository → Actions tab → Shows:
- All workflow runs
- Status (success/failure)
- Duration
- Logs for debugging
```

### Integration with Development

```
Push code → GitHub Actions builds & tests
→ See results in PR checks
→ Fix issues → Repush → Rerun checks
→ Once passing → Can merge → Auto deploys
```

---

## 🎓 CI/CD Best Practices

1. **Keep Workflows Readable** - Use descriptive step names
2. **Fail Fast** - Run quick checks before slow ones
3. **Cache Dependencies** - Speed up builds
4. **Parallel Jobs** - Run independent checks simultaneously
5. **Clear Logs** - Output should help debug issues
6. **Security First** - Scan before deploy
7. **Test Locally** - Developers run checks before push
8. **Version Lock** - Pin action versions (avoid breaking changes)
9. **Notifications** - Alert on failures (Slack, email)
10. **Documentation** - Document what each workflow does

---

## Summary

**Phase 5 delivers:**

✅ PR Checks workflow (lint, test, SAST, build, scan)
✅ Release workflow (build, push, update Helm, commit)
✅ DAST workflow (OWASP ZAP scanning)
✅ GitHub Actions configuration
✅ Security scanning integration
✅ GitOps-ready commits

The pipeline ensures:
- Code quality (linting, formatting)
- Test coverage (unit tests)
- Security (Bandit, Trivy, OWASP ZAP)
- Reliable deployments (tested before releasing)
- Audit trail (commits, releases, logs)

**Ready to proceed to Phase 6 - HA & Autoscaling?** 🚀

