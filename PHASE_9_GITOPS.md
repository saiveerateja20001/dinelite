# Phase 9: GitOps with ArgoCD - Design & Architecture

## Overview

Phase 9 implements GitOps principles using ArgoCD to manage continuous deployment of ClassyBites applications across multiple environments (dev, staging, production). GitOps makes Git the single source of truth for infrastructure and application state.

**Key Principle**: Everything deployable in Kubernetes is defined in Git. ArgoCD automatically syncs Git state to cluster state.

---

## Architecture

### Traditional Deployment (Pre-GitOps)
```
Developer → Git → CI/CD Pipeline → Manual kubectl apply → Kubernetes Cluster
```

### GitOps Deployment (Phase 9)
```
Developer → Git → CI/CD Pipeline → Update Image Tag in Git → ArgoCD → Kubernetes Cluster

                                                      ↓
                                        (Git is source of truth)
                                        (ArgoCD syncs automatically)
```

---

## Directory Structure

### Git Repository Organization

```
dinelite/
├── gitops/                          # ArgoCD watches these directories
│   ├── dev/
│   │   ├── kustomization.yaml       # Base + overlays
│   │   ├── menu-service/
│   │   │   ├── kustomization.yaml
│   │   │   ├── deployment.yaml
│   │   │   └── patches/
│   │   ├── order-service/
│   │   ├── gateway/
│   │   ├── postgres/
│   │   └── configmap-dev.yaml       # Dev-specific config
│   │
│   ├── staging/
│   │   ├── kustomization.yaml
│   │   ├── menu-service/
│   │   ├── order-service/
│   │   ├── gateway/
│   │   ├── postgres/
│   │   └── configmap-staging.yaml
│   │
│   └── prod/
│       ├── kustomization.yaml
│       ├── menu-service/
│       ├── order-service/
│       ├── gateway/
│       ├── postgres/
│       ├── configmap-prod.yaml
│       └── secrets/                 # Sealed/External secrets
│
├── argocd/                          # ArgoCD installation & config
│   ├── README.md
│   ├── argocd-appproject.yaml       # RBAC & project definition
│   ├── applications.yaml            # Application CRDs
│   └── sealed-secrets.yaml          # Secret encryption
│
├── .github/
│   └── workflows/
│       ├── pr-checks.yml            # Phase 5 (unchanged)
│       ├── release.yml              # UPDATED: Commits image tag to Git
│       └── gitops-sync.yml          # NEW: Manual sync trigger
│
└── [other files from previous phases]
```

---

## Core Concepts

### 1. Application CRD (Custom Resource Definition)

An ArgoCD Application defines how to deploy one microservice.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: menu-service-prod
spec:
  project: classybites          # AppProject for RBAC
  source:
    repoURL: https://github.com/saiveerateja20001/dinelite
    path: gitops/prod/menu-service  # Path to Kubernetes manifests
    targetRevision: main
  destination:
    server: https://kubernetes.default.svc
    namespace: prod
  syncPolicy:
    automated:                  # Auto-sync when Git changes
      prune: true
      selfHeal: true
```

### 2. AppProject (RBAC & Isolation)

Defines which repositories and clusters teams can access.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: AppProject
metadata:
  name: classybites
spec:
  sourceRepos:        # Allowed Git repos
  - 'https://github.com/saiveerateja20001/dinelite'
  
  destinations:       # Allowed clusters & namespaces
  - server: 'https://kubernetes.default.svc'
    namespace: 'prod'
  
  roles:              # Team permissions
  - name: developers
    policies:
    - p, proj:classybites:developers, applications, view, classybites/*, allow
```

### 3. Sync Strategies

#### Automatic Sync (Dev Only)
```yaml
syncPolicy:
  automated:
    prune: true      # Delete removed resources
    selfHeal: true   # Auto-sync if cluster drifts
```

#### Manual Sync (Staging/Prod)
```yaml
syncPolicy:
  # No automated section
  # Requires explicit approval before sync
```

---

## Workflow: Deploy New Feature

### Step 1: Local Development (Day 1)
```bash
# Developer works on feature
git checkout -b feature/menu-item-pagination
# ... code changes ...
git commit -m "Add pagination to menu items"
git push origin feature/menu-item-pagination

# Open pull request
# Phase 5 CI/CD runs: lint, test, build
```

### Step 2: Build and Push to Dev (Day 2)
```bash
# After PR approval:
git checkout main
git merge feature/menu-item-pagination
git push origin main

# GitHub Actions (Phase 5 release.yml):
# 1. Build Docker image (menu-service:v1.2.0)
# 2. Push to ECR
# 3. UPDATE GIT (NEW step for Phase 9): Commit image tag to gitops/dev/

git add gitops/dev/menu-service/kustomization.yaml
git commit -m "Deploy menu-service:v1.2.0 to dev"
git push origin main
```

### Step 3: ArgoCD Auto-Syncs Dev (Automatic)
```bash
# ArgoCD detects Git change (within 3 minutes or via webhook)
# Automatically syncs gitops/dev/menu-service to dev namespace
# Deployment rolls out new image
# HPA and monitoring start tracking new pods
```

### Step 4: Test in Dev (Day 3)
```bash
# QA tests in dev environment
# Load testing (Phase 6) simulates production traffic
# Monitoring (Phase 6) validates no alerts
```

### Step 5: Promote to Staging (Day 4)
```bash
# Developer manually promotes via Git
git add gitops/staging/menu-service/kustomization.yaml
git commit -m "Deploy menu-service:v1.2.0 to staging"
git push origin main

# ArgoCD detects change but requires manual sync
# (Manual sync = requires UI click or ArgoCD CLI approval)
```

### Step 6: Promote to Production (Day 5+)
```bash
# After staging validation:
git add gitops/prod/menu-service/kustomization.yaml
git commit -m "Deploy menu-service:v1.2.0 to production"
git push origin main

# ArgoCD shows OutOfSync status
# DevOps team reviews diff
# Approves sync via ArgoCD UI or CLI
# Background: Pods gradually roll out (readiness probes ensure health)
```

### Step 7: Rollback (If Issues Occur)
```bash
# Immediately revert to previous version via Git (preferred)
git revert <commit-hash>
git push origin main

# OR: Directly via ArgoCD
argocd app sync menu-service-prod --revision v1.1.0

# Within 30 seconds, previous version is running
```

---

## Phase 9 Deliverables

### 1. ArgoCD Installation Files

**File**: `argocd/README.md`
- Quick start guide
- Architecture overview
- Deployment workflow
- Troubleshooting guide

**File**: `argocd/argocd-appproject.yaml`
- AppProject for RBAC
- Repository access configuration
- Cluster/namespace restrictions
- Role-based policies (developers, devops, admins)
- Slack notifications for sync events

**File**: `argocd/applications.yaml`
- Application CRDs for all services (menu, order, gateway, postgres)
- Separate CRDs for dev/staging/prod
- Auto-sync for dev, manual sync for prod
- Health checks and retry logic

### 2. Git Structure for Applications

Create directories (conceptual, shown in documentation):
```
gitops/
├── dev/
│   ├── menu-service/
│   │   ├── kustomization.yaml
│   │   ├── deployment.yaml
│   │   └── service.yaml
│   ├── order-service/
│   ├── gateway/
│   └── postgres/
├── staging/
│   └── [same structure as dev]
└── prod/
    └── [same structure as dev]
```

### 3. Updated CI/CD Pipeline (Phase 5 Integration)

**File**: `.github/workflows/release.yml` (UPDATED)
```yaml
- name: Update GitOps configuration
  run: |
    # Replace image tag in gitops manifests
    sed -i "s|TAG=.*|TAG=${{ steps.meta.outputs.version }}|" gitops/dev/menu-service/kustomization.yaml
    
    # Commit and push (new step)
    git config user.name "GitHub Actions"
    git commit -am "Deploy menu-service:${{ steps.meta.outputs.version }} to dev"
    git push origin main
```

### 4. GitOps Workflow Guide

**File**: `PHASE_9_GITOPS.md` (450+ lines)
- Multi-environment promotion workflow
- Rollback procedures
- Team collaboration with RBAC
- Monitoring ArgoCD health
- Integrating with monitoring/alerting

---

## Key Features Implemented

### 1. Automated Continuous Deployment
- **Before**: Manual `kubectl apply` or `helm upgrade` commands
- **After**: Git commit → automatic deployment to dev, manual approval for prod

### 2. Environment Parity
- Dev, staging, prod configurations in Git
- Easy to promote changes through environments
- Auditable (every change in Git history)

### 3. Self-Healing Infrastructure
- Cluster drifts from Git state → ArgoCD corrects it automatically
- No manual kubectl edits allowed (ArgoCD would revert them)
- ExternalSecrets for password rotation

### 4. Disaster Recovery
- Entire application stack defined in Git
- Restore from disaster by pointing ArgoCD to Git commit
- Recreate cluster by running: `argocd app sync -l cluster=prod`

### 5. RBAC & Audit Trail
- Developers can only sync dev environment
- DevOps can approve prod syncs
- Every change logged in Git + ArgoCD audit

### 6. Progressive Delivery
- Deploy to dev first (auto-sync)
- Test thoroughly
- Manually promote to staging
- DevOps approves production sync
- Gradual rollout with health checks

---

## Integration with Previous Phases

### Phase 5 (CI/CD) → Phase 9
- **Before**: release.yml pushed image to registry
- **After**: release.yml ALSO commits image tag to gitops/dev/

```yaml
# New step in release.yml
- name: Commit image tag to GitOps
  run: |
    git clone https://github.com/saiveerateja20001/dinelite tmp-repo
    cd tmp-repo
    sed -i "s|image: .*|image: $ECR_REGISTRY/menu-service:$VERSION|" gitops/dev/menu-service/kustomization.yaml
    git add gitops/
    git commit -m "Deploy menu-service:$VERSION"
    git push origin main
```

### Phase 6 (Monitoring) → Phase 9
- ArgoCD metrics reported to Prometheus
- OutOfSync for >30min triggers alert
- Sync failures trigger Slack notification
- HPA/PDB configuration unchanged (still in Deployment manifests)

### Phase 8 (AWS) → Phase 9
- ArgoCD deployed to EKS cluster (same cluster as applications)
- Git repo points to AWS-based manifests (ECR images, RDS endpoints)
- IRSA used for ArgoCD repo server Git access (if using SSH keys)

---

## Sync Policies by Environment

### Dev Environment
```yaml
syncPolicy:
  automated:
    prune: true
    selfHeal: true
  syncOptions:
  - CreateNamespace=true
  retry:
    limit: 5
    backoff:
      duration: 5s
      factor: 2
      maxDuration: 3m
```
- **Auto-sync**: New feature commits deploy automatically
- **Prune**: Deleted resources removed from cluster
- **SelfHeal**: If someone manually edits pod, reverted to Git state
- **Retry**: Handles transient failures (e.g., node not ready)

### Staging Environment
```yaml
syncPolicy:
  syncOptions:
  - CreateNamespace=true
  retry:
    limit: 5
```
- **Manual sync**: Requires UI approval or CLI action
- **No prune**: Prevent accidental deletion of data
- **No selfHeal**: Allow manual testing/debugging without revert

### Production Environment
```yaml
syncPolicy:
  syncOptions:
  - CreateNamespace=true
  - PrunePropagationPolicy=foreground
  retry:
    limit: 5

ignoreDifferences:
- group: apps
  kind: Deployment
  jsonPointers:
  - /spec/replicas  # HPA manages replicas
```
- **Manual sync**: Requires DevOps approval
- **Ignore replicas**: HPA controls pod count, not Git
- **Prune with foreground**: Graceful deletion, allows draining
- **No auto sync**: Stability preferred over quickly deploying changes

---

## Example: Deploy Menu Service v1.2.0

### Git Workflow
```bash
# Step 1: Developer merges PR to main
# (CI runs tests, builds image, pushes to ECR)

# Step 2: release.yml commits image tag
git add gitops/dev/menu-service/kustomization.yaml
# Contents: image: 123456789.dkr.ecr.us-east-1.amazonaws.com/classybites/menu-service:v1.2.0

git commit -m "Deploy menu-service:v1.2.0 to dev"
git push origin main

# Step 3: ArgoCD detects change
# (Within 3 minutes, or immediately via webhook)

# Step 4: Automatic sync to dev
kubectl apply -f gitops/dev/menu-service/

# Step 5: Developer manually promotes to staging
git add gitops/staging/menu-service/kustomization.yaml
git commit -m "Deploy menu-service:v1.2.0 to staging"
git push origin main

# Step 6: ArgoCD shows "OutOfSync" for staging
# (Manual sync required)

# Step 7: DevOps clicks "Sync" in ArgoCD UI
# (or: argocd app sync menu-service-staging)

# Step 8: After staging validation
git add gitops/prod/menu-service/kustomization.yaml
git commit -m "Deploy menu-service:v1.2.0 to prod"
git push origin main

# Step 9: ArgoCD shows "OutOfSync" for prod
# DevOps reviews diff
# argocd app diff menu-service-prod
# Shows image change from v1.1.0 → v1.2.0

# Step 10: DevOps approves and syncs
argocd app sync menu-service-prod

# Step 11: Pods gradually roll out
# - Old pod → terminationGracePeriod (30s draining)
# - New pod → readinessProbe (ensures health)
# - Traffic switches to healthy pods
```

### Rollback if Issues Occur
```bash
# Immediate: Revert Git commit
git revert <commit-hash>
git push origin main

# ArgoCD auto-syncs (or manual sync for prod)
# Within 30 seconds, previous version running

# Detailed debugging
kubectl logs <new-pod-name>
kubectl describe pod <new-pod-name>
```

---

## Success Criteria

✅ **Phase 9 Complete When**:
1. ArgoCD installed and configured in cluster
2. All applications deployable via git commits
3. Dev environment auto-syncs on git changes
4. Staging/prod require manual sync approval
5. Rollbacks work via git revert
6. CI/CD pipeline (Phase 5) integrated with GitOps
7. Monitoring alerts on sync failures
8. Team trained on GitOps workflow

---

## Comparison: Before vs After Phase 9

| Aspect | Before Phase 9 | After Phase 9 |
|--------|||||
| Deployment Trigger | Manual kubectl apply | Git commit |
| Source of Truth | Kubernetes cluster | Git repository |
| Audit Trail | K8s event log (limited) | Git commit history (complete) |
| Rollback | Manual revert deployment | Git revert |
| Multi-Env Deploy | Copy manifests, edit values | Update Git, promote through branches |
| Disaster Recovery | Redeploy from CI/CD cache | Deploy from Git history |
| Team Approval | Outside Kubernetes | ArgoCD UI (built-in RBAC) |
| Cluster Drift | Manual detection & correction | Auto-detected & corrected |

---

## Next Steps After Phase 9

1. **Service Mesh (Istio)**: Advanced traffic management
2. **External Secrets**: Rotate passwords from Vault/Secrets Manager
3. **Test Environments**: Per-PR temporary environments (GitOps-based)
4. **Multi-Cluster GitOps**: Deploy across EKS + on-prem
5. **Canary Deployments**: Gradual rollout with traffic shifting

---

