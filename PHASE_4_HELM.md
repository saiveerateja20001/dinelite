# ClassyBites - Phase 4: Helm Chart

This phase creates a production-ready Helm chart for easy deployment, versioning, and environment-specific configuration.

---

## Overview

Helm is the package manager for Kubernetes. It allows you to:
- **Parameterize** manifests with values
- **Template** common patterns (DRY principle)
- **Version** your infrastructure
- **Rollback** to previous releases
- **Share** charts in repositories
- **Test** deployments safely

---

## Helm Chart Structure

```
helm/
classybites-chart/
├── Chart.yaml                    # Chart metadata
├── values.yaml                   # Default values
├── values-dev.yaml               # Dev environment overrides
├── values-prod.yaml              # Prod environment overrides
├── templates/
│   ├── namespace.yaml
│   ├── configmap-menu.yaml
│   ├── configmap-order.yaml
│   ├── configmap-postgres-init.yaml
│   ├── secret-db.yaml
│   ├── serviceaccount.yaml
│   ├── menu-service/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   └── pdb.yaml
│   ├── order-service/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   └── pdb.yaml
│   ├── gateway/
│   │   ├── deployment.yaml
│   │   ├── service.yaml
│   │   ├── hpa.yaml
│   │   └── pdb.yaml
│   ├── postgres/
│   │   ├── statefulset.yaml
│   │   ├── service.yaml
│   │   └── pvc.yaml
│   ├── ingress.yaml
│   ├── network-policy.yaml
│   └── _helpers.tpl              # Template helpers
│
├── NOTES.txt                     # Post-deployment notes
├── README.md                     # Chart documentation
└── charts/                       # Subcharts (optional)
```

---

## Chart Installation

### Basic Installation

```bash
# Install with default values
helm install classybites ./helm/classybites-chart -n classybites

# Install with specific values
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-prod.yaml \
  -n classybites --create-namespace
```

### Development vs Production

```bash
# Development (minimal resources)
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-dev.yaml \
  -n classybites --create-namespace

# Production (HA, monitoring, etc.)
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-prod.yaml \
  -n classybites --create-namespace
```

### Upgrades & Rollbacks

```bash
# Upgrade to new version
helm upgrade classybites ./helm/classybites-chart

# Upgrade with values
helm upgrade classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-prod.yaml

# Check what will change
helm diff upgrade classybites ./helm/classybites-chart

# Rollback to previous release
helm rollback classybites 1  # Rollback to release 1
```

---

## Values Files Explained

### values.yaml (Base/Defaults)

Contains default values for all services:

```yaml
global:
  namespace: classybites
  imagePullPolicy: IfNotPresent
  
replicaCount: 3
environment: development

# Service-specific overrides
menuService:
  replicaCount: 3
  image: classybites/menu-service:latest
  
orderService:
  replicaCount: 3
  image: classybites/order-service:latest
  
gateway:
  replicaCount: 3
  image: classybites/gateway:latest
  
postgres:
  image: postgres:15-alpine
  storage: 10Gi
  user: classybites_app
```

### values-dev.yaml (Development Overrides)

Minimal resources, fewer replicas:

```yaml
replicaCount: 1  # Single replica

menuService:
  replicaCount: 1
  resources:
    requests:
      cpu: 50m
      memory: 64Mi
    limits:
      cpu: 200m
      memory: 256Mi

orderService:
  replicaCount: 1
  resources:
    requests:
      cpu: 50m
      memory: 64Mi
    limits:
      cpu: 200m
      memory: 256Mi

gateway:
  replicaCount: 1
  resources:
    requests:
      cpu: 25m
      memory: 32Mi
    limits:
      cpu: 100m
      memory: 128Mi

postgres:
  storage: 5Gi  # Smaller storage
```

### values-prod.yaml (Production Overrides)

HA, monitoring, strict resource limits:

```yaml
replicaCount: 3  # HA replicas

menuService:
  replicaCount: 3
  resources:
    requests:
      cpu: 200m
      memory: 256Mi
    limits:
      cpu: 1000m
      memory: 1Gi
  hpa:
    enabled: true
    minReplicas: 3
    maxReplicas: 10
  
database:
  backupEnabled: true
  backupSchedule: "0 2 * * *"  # Daily at 2 AM

monitoring:
  prometheus: true
  grafana: true
```

---

## Templating Features

### Go Templates

Helm uses Go templates with custom functions:

```yaml
# Conditional
{{ if .Values.hpa.enabled }}
# HPA configuration
{{ end }}

# Loops
{{ range .Values.services }}
- name: {{ .name }}
{{ end }}

# Lookups
image: {{ .Values.image.repository }}:{{ .Values.image.tag }}

# Default values
replicas: {{ .Values.replicaCount | default 3 }}

# String formatting
name: {{ include "classybites.fullname" . }}
```

### Helper Templates (_helpers.tpl)

DRY common patterns:

```
{{- define "classybites.fullname" -}}
{{- if .Values.fullnameOverride }}
{{- .Values.fullnameOverride | trunc 63 }}
{{- else }}
{{- .Release.Name }}-classybites
{{- end }}
{{- end }}
```

---

## Variable Override Methods

### 1. Values Files (Recommended)

```bash
helm install classybites ./chart \
  -f values-dev.yaml \
  -f values-local.yaml
```

### 2. Command-Line Flags

```bash
helm install classybites ./chart \
  --set replicaCount=5 \
  --set menuService.image.tag=1.2.0 \
  --set postgres.storage=20Gi
```

### 3. Combined

```bash
helm install classybites ./chart \
  -f values-prod.yaml \
  --set menuService.image.tag=1.2.3
```

---

## Helm Commands Cheat Sheet

```bash
# Chart operations
helm create classybites-chart            # Create new chart
helm lint ./classybites-chart           # Validate chart
helm template classybites ./chart       # Render templates (dry-run)
helm package ./classybites-chart        # Package into .tgz

# Installation
helm install classybites ./chart        # Install
helm uninstall classybites              # Uninstall

# Updates
helm upgrade classybites ./chart        # Upgrade
helm rollback classybites 1             # Rollback

# Info
helm status classybites                 # Check status
helm history classybites                # View release history
helm get values classybites             # Show current values
helm get manifest classybites           # Show rendered manifests

# Debugging
helm template classybites ./chart       # See rendered templates
helm diff upgrade classybites ./chart   # Show changes (requires plugin)
helm lint ./chart                       # Validate syntax
```

---

## Deployment Workflow with Helm

### 1. First Deployment (Development)

```bash
# Validate chart
helm template classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-dev.yaml

# Install
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-dev.yaml \
  -n classybites --create-namespace
```

### 2. Upgrade to Production

```bash
# Switch values file
helm upgrade classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-prod.yaml \
  -n classybites
```

### 3. Update Image Tags

```bash
# Update menu-service image
helm upgrade classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-prod.yaml \
  --set menuService.image.tag=1.2.3 \
  -n classybites
```

### 4. Rollback if Issues

```bash
# See history
helm history classybites -n classybites

# Rollback
helm rollback classybites 1 -n classybites
```

---

## Key Helm Features

### 1. Named Releases

Each installation is named, allowing multiple instances:

```bash
helm install classybites-prod ./chart \
  -f values-prod.yaml \
  -n classybites-prod

helm install classybites-staging ./chart \
  -f values-staging.yaml \
  -n classybites-staging
```

### 2. Atomic Upgrades

Roll back automatically if deployment fails:

```bash
helm upgrade classybites ./chart --atomic
```

### 3. Hooks

Run scripts before/after install/upgrade/delete:

```yaml
# templates/pre-upgrade-check.yaml
apiVersion: batch/v1
kind: Job
metadata:
  annotations:
    "helm.sh/hook": pre-upgrade
spec:
  # Database backup job
```

### 4. Subcharts

Create reusable charts for microservices:

```
charts/
├── menu-service-chart/
├── order-service-chart/
└── postgres-chart/
```

---

## Best Practices

### 1. Version Everything

```yaml
apiVersion: v2
name: classybites
version: 1.0.0          # Chart version
appVersion: "1.0.0"     # Application version
```

### 2. Semantic Versioning

- **MAJOR.MINOR.PATCH**
- `1.0.0` → `1.1.0` (minor feature) → `2.0.0` (breaking change)

### 3. Template Organization

- Keep templates small and focused
- Use _helpers.tpl for common functions
- Document complex templates

### 4. Values Structure

Logical hierarchy:

```yaml
global:
  environment: prod
  
services:
  menuService:
    replicas: 3
    image:
      repository: classybites/menu-service
      tag: 1.0.0
```

### 5. Documentation

Include:
- README.md in chart directory
- NOTES.txt displayed after install
- Comments in values.yaml

---

## Integration with GitOps (Phase 9)

Helm charts work seamlessly with ArgoCD:

```yaml
# argocd-application.yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: classybites
spec:
  source:
    repoURL: https://github.com/user/classybites
    path: helm/classybites-chart
    helm:
      values: |
        replicaCount: 3
        environment: production
  destination:
    server: https://kubernetes.default.svc
    namespace: classybites
  syncPolicy:
    automated:
      prune: true
      selfHeal: true
```

---

## Files Generated

Generated files:
- ✅ helm/classybites-chart/Chart.yaml
- ✅ helm/classybites-chart/values.yaml
- ✅ helm/classybites-chart/values-dev.yaml
- ✅ helm/classybites-chart/values-prod.yaml
- ✅ helm/classybites-chart/templates/_helpers.tpl
- ✅ helm/classybites-chart/templates/namespace.yaml
- ✅ helm/classybites-chart/templates/configmap-*.yaml
- ✅ helm/classybites-chart/templates/secret-db.yaml
- ✅ helm/classybites-chart/templates/serviceaccount.yaml
- ✅ helm/classybites-chart/templates/menu-service/*.yaml
- ✅ helm/classybites-chart/templates/order-service/*.yaml
- ✅ helm/classybites-chart/templates/gateway/*.yaml
- ✅ helm/classybites-chart/templates/postgres/*.yaml
- ✅ helm/classybites-chart/templates/ingress.yaml
- ✅ helm/classybites-chart/templates/network-policy.yaml
- ✅ helm/classybites-chart/NOTES.txt
- ✅ helm/classybites-chart/README.md

Ready for Phase 4 implementation? 🚀

