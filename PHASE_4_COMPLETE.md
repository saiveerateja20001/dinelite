# ClassyBites - Phase 4: Helm Chart - COMPLETE

This phase creates a production-ready Helm chart for managing application deployments.

---

## ✅ Phase 4 Deliverables

### Helm Chart Files

**Chart Metadata**
- ✅ `helm/classybites-chart/Chart.yaml` - Chart metadata and versioning
- ✅ `helm/classybites-chart/README.md` - Comprehensive chart documentation
- ✅ `helm/classybites-chart/NOTES.txt` - Post-installation notes

**Values Files**
- ✅ `helm/classybites-chart/values.yaml` - Base values (defaults)
- ✅ `helm/classybites-chart/values-dev.yaml` - Development environment (1 replica, minimal resources)
- ✅ `helm/classybites-chart/values-prod.yaml` - Production environment (3+ replicas, HA, monitoring)

**Core Templates**
- ✅ `helm/classybites-chart/templates/_helpers.tpl` - Template helper functions
- ✅ `helm/classybites-chart/templates/namespace.yaml` - Namespace creation
- ✅ `helm/classybites-chart/templates/serviceaccount.yaml` - ServiceAccount & RBAC
- ✅ `helm/classybites-chart/templates/configmap-menu.yaml` - Menu service config
- ✅ `helm/classybites-chart/templates/configmap-order.yaml` - Order service config
- ✅ `helm/classybites-chart/templates/configmap-postgres-init.yaml` - DB initialization
- ✅ `helm/classybites-chart/templates/secret-db.yaml` - Database credentials

**Service Templates**
- ✅ `helm/classybites-chart/templates/menu-service/deployment.yaml` - Menu service deployment
- ✅ `helm/classybites-chart/templates/menu-service/service.yaml` - Menu service networking
- ✅ `helm/classybites-chart/templates/menu-service/hpa.yaml` - Menu service autoscaling
- ✅ `helm/classybites-chart/templates/menu-service/pdb.yaml` - Menu service disruption budget

- ✅ `helm/classybites-chart/templates/order-service/deployment.yaml` - Order service deployment
- ✅ `helm/classybites-chart/templates/order-service/service.yaml` - Order service networking
- ✅ `helm/classybites-chart/templates/order-service/hpa.yaml` - Order service autoscaling
- ✅ `helm/classybites-chart/templates/order-service/pdb.yaml` - Order service disruption budget

- ✅ `helm/classybites-chart/templates/gateway/deployment.yaml` - Gateway deployment
- ✅ `helm/classybites-chart/templates/gateway/service.yaml` - Gateway networking
- ✅ `helm/classybites-chart/templates/gateway/hpa.yaml` - Gateway autoscaling
- ✅ `helm/classybites-chart/templates/gateway/pdb.yaml` - Gateway disruption budget

**Database Templates**
- ✅ `helm/classybites-chart/templates/postgres/statefulset.yaml` - PostgreSQL StatefulSet
- ✅ `helm/classybites-chart/templates/postgres/service.yaml` - PostgreSQL service
- ✅ `helm/classybites-chart/templates/postgres/pvc.yaml` - PostgreSQL storage

**Networking & Security**
- ✅ `helm/classybites-chart/templates/ingress.yaml` - External traffic routing
- ✅ `helm/classybites-chart/templates/network-policy.yaml` - Zero-trust networking

---

## 🎯 Key Features

### 1. Parameterized Deployments
- All hardcoded values replaced with template variables
- Reusable across dev/staging/prod environments
- Override at install time without modifying chart

### 2. Environment-Specific Values
- **values.yaml** - Defaults (reasonable for most setups)
- **values-dev.yaml** - 1 replica, minimal resources, debugging enabled
- **values-prod.yaml** - 3+ replicas, HA, monitoring, strict limits

### 3. Template Helpers
- Consistent naming across all resources
- DRY principle - common functions in `_helpers.tpl`
- Easy to maintain and update

### 4. Conditional Resources
- Deploy/skip resources based on values
- Example: `{{ if .Values.ingress.enabled }}`
- Useful for optional features (monitoring, network policies)

### 5. ConfigMap & Secret Management
- Externalized configuration from code
- Easy to update without rebuilding images
- Secrets marked differently from configs

### 6. Progressive Deployment Strategy
- Rolling updates enabled (maxSurge, maxUnavailable)
- Health checks (liveness/readiness)
- Zero-downtime deployments

---

## 📊 Deployment Scenarios

### Scenario 1: Local Development

```bash
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-dev.yaml \
  --namespace classybites --create-namespace
```

Result:
- 1 Pod per service (resource efficient)
- No HPA (unnecessary for dev)
- No PDB (only 1 pod)
- Network policies disabled (easier debugging)
- Logging at DEBUG level

### Scenario 2: Staging Environment

```bash
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-dev.yaml \
  --set replicaCount=2 \
  --set postgres.storage.size=50Gi \
  --namespace classybites-staging --create-namespace
```

Result:
- 2 Pods per service (basic HA)
- Larger database storage
- More aggressive resource limits

### Scenario 3: Production Deployment

```bash
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-prod.yaml \
  --namespace classybites --create-namespace
```

Result:
- 3 Pods per service (HA)
- HPA enabled (auto-scale to 10)
- Network policies enforced (zero-trust)
- PDB ensures 2 pods always available
- Monitoring enabled (Prometheus)

### Scenario 4: Custom Deployment

```bash
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-prod.yaml \
  -f custom-overrides.yaml \
  --set ingress.hosts[0].host=api.mycompany.com \
  --set postgres.storage.size=200Gi \
  --namespace classybites --create-namespace
```

Result:
- Start with prod defaults
- Override with custom file
- Override specific values from CLI
- Flexible configuration

---

## 🚀 Installation & Usage

### Prerequisites

```bash
# Install Helm
brew install helm  # macOS
# or follow: https://helm.sh/docs/intro/install/

# Verify installation
helm version
```

### Install

```bash
# Navigate to chart directory
cd helm/classybites-chart

# Validate chart
helm lint .

# Preview what will be deployed
helm template classybites . -f values-dev.yaml

# Install
helm install classybites . \
  -f values-dev.yaml \
  --namespace classybites \
  --create-namespace
```

### Verify Installation

```bash
# Check release status
helm status classybites -n classybites

# View deployed resources
kubectl get all -n classybites

# Check pod status
kubectl get pods -n classybites -o wide

# View recent events
kubectl events -n classybites --sort-by='.lastTimestamp'
```

### Upgrade

```bash
# Upgrade with new values
helm upgrade classybites ./helm/classybites-chart \
  -f values-prod.yaml \
  -n classybites

# Upgrade with specific image tag
helm upgrade classybites ./helm/classybites-chart \
  --set menuService.image.tag=1.2.3 \
  -n classybites

# Check difference (requires plugin)
helm diff upgrade classybites ./helm/classybites-chart -n classybites
```

### Rollback

```bash
# View release history
helm history classybites -n classybites

# Rollback to previous release
helm rollback classybites 1 -n classybites

# Rollback to specific release
helm rollback classybites 3 -n classybites
```

### Uninstall

```bash
# Remove release (keeps namespace)
helm uninstall classybites -n classybites

# Remove namespace
kubectl delete namespace classybites
```

---

## 📝 Configuration Examples

### Example 1: Enable Ingress

```yaml
# custom-ingress.yaml
ingress:
  enabled: true
  className: nginx
  hosts:
    - host: classybites.example.com
      paths:
        - path: /
          pathType: Prefix
  tls:
    enabled: true
    secretName: classybites-tls
```

Install with:
```bash
helm install classybites . -f values-prod.yaml -f custom-ingress.yaml
```

### Example 2: Enable AutoScaling

```yaml
# custom-autoscaling.yaml
menuService:
  hpa:
    enabled: true
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilization: 60

orderService:
  hpa:
    enabled: true
    minReplicas: 3
    maxReplicas: 10
    targetCPUUtilization: 60

gateway:
  hpa:
    enabled: true
    minReplicas: 2
    maxReplicas: 8
    targetCPUUtilization: 75
```

### Example 3: Production Security

```yaml
# custom-security.yaml
networkPolicy:
  enabled: true

menuService:
  pdb:
    enabled: true
    minAvailable: 2

orderService:
  pdb:
    enabled: true
    minAvailable: 2

gateway:
  pdb:
    enabled: true
    minAvailable: 2

ingress:
  tls:
    enabled: true
```

---

## 🔧 Helm Commands Cheatsheet

```bash
# Chart operations
helm lint ./chart                           # Validate chart
helm template my-release ./chart            # Render templates (dry-run)
helm package ./chart                        # Package as .tgz

# Installation
helm install my-release ./chart             # Install
helm install my-release ./chart -f values.yaml
helm install my-release ./chart --set key=value

# Updates
helm upgrade my-release ./chart             # Upgrade
helm upgrade my-release ./chart --atomic    # Rollback if fails
helm rollback my-release                    # Rollback one version
helm rollback my-release 3                  # Rollback to release 3

# Information
helm status my-release                      # Check status
helm history my-release                     # View release history
helm get values my-release                  # Show current values
helm get manifest my-release                # Show rendered manifests
helm describe values ./chart                # Show available values

# Debugging
helm template my-release ./chart --debug    # See raw output
helm diff upgrade my-release ./chart        # Show changes (with plugin)
```

---

## 📚 Best Practices

### 1. Version Everything
```yaml
# Chart.yaml
version: 1.2.3          # Chart version
appVersion: "1.2.3"     # App version
```

### 2. Semantic Versioning
- `1.0.0` → `1.1.0` (minor feature) → `2.0.0` (breaking change)

### 3. Document Values
```yaml
# values.yaml

# Replica count for all services
replicaCount: 3

# PostgreSQL storage size (examples: 10Gi, 100Gi, 1Ti)
postgres:
  storage:
    size: 10Gi
```

### 4. Use Defaults
- Always provide sensible defaults in `values.yaml`
- Users only override what they need

### 5. Organize Templates
- One resource per file
- Use descriptive filenames
- Keep related resources together

### 6. Test with Multiple Values Files

```bash
helm template release . -f values-dev.yaml
helm template release . -f values-prod.yaml
helm template release . -f values-prod.yaml -f custom.yaml
```

---

## 🔄 Workflow with Helm

### Development Workflow

```bash
# 1. Make changes to chart
vim helm/classybites-chart/templates/menu-service/deployment.yaml

# 2. Test rendering
helm template classybites ./helm/classybites-chart -f values-dev.yaml

# 3. Verify syntax
helm lint ./helm/classybites-chart

# 4. Upgrade cluster
helm upgrade classybites ./helm/classybites-chart -f values-dev.yaml

# 5. Check results
kubectl get pods -n classybites
kubectl logs -n classybites -l app=menu-service
```

### Release Workflow

```bash
# 1. Update Chart.yaml version
vim Chart.yaml  # Change version: 1.0.0 → 1.1.0

# 2. Package chart
helm package ./helm/classybites-chart

# 3. Push to registry (if using Helm repos)
# helm push classybites-chart-1.1.0.tgz my-repo

# 4. Tag Git commit
git tag helm-v1.1.0
git push origin helm-v1.1.0
```

---

## 📋 Phase 4 Complete Checklist

- ✅ Chart.yaml with metadata
- ✅ values.yaml with sensible defaults
- ✅ values-dev.yaml for development
- ✅ values-prod.yaml for production
- ✅ Template helpers (_helpers.tpl)
- ✅ All Kubernetes resources templated
- ✅ Conditional resource creation
- ✅ Environment-specific overrides
- ✅ Comprehensive README
- ✅ Post-install notes (NOTES.txt)
- ✅ Configuration examples
- ✅ Security templates (network policies)
- ✅ HA templates (HPA, PDB)

---

## 🎓 What's Next?

### Phase 5 - CI/CD
- GitHub Actions workflows
- Automated testing
- Container scanning (Trivy)
- SAST (Bandit)
- Build and push to registry
- Update Helm chart versions

### Phase 6 - HA & Autoscaling
- Enable HPA configuration
- PodDisruptionBudget strategies
- Pod anti-affinity rules
- Database replication options

### Phase 7 - DAST
- OWASP ZAP scanning
- Integration testing
- Security verification

### Phase 8 - AWS Migration
- AWS ECR configuration
- RDS database setup
- ALB Ingress Controller
- IAM Roles for Service Accounts (IRSA)
- AWS Secrets Manager integration

### Phase 9 - ArgoCD Integration
- GitOps repository setup
- ArgoCD Application manifests
- Auto-sync configuration
- Continuous deployment

---

## 🎯 Summary

**Helm Chart Benefits:**

1. **Reusability** - Deploy same app to multiple environments
2. **Versioning** - Track infrastructure changes
3. **Parameterization** - No hardcoded values
4. **Templating** - DRY, maintainable configs
5. **Rollback** - Easy recovery from failed deployments
6. **Community** - Access to public chart repositories

This Helm chart is **production-ready** and can be deployed to:
- Local Kubernetes (Minikube, Docker Desktop)
- Cloud Kubernetes (EKS, GKE, AKS)
- On-premises Kubernetes clusters

Ready to proceed to Phase 5 - CI/CD? 🚀

