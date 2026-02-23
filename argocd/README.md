# ArgoCD Installation and Configuration

This directory contains everything needed to deploy and configure ArgoCD for GitOps-based continuous deployment.

## Quick Start

```bash
# 1. Create argocd namespace
kubectl create namespace argocd

# 2. Install ArgoCD using kubectl
kubectl apply -n argocd -f argocd-installation.yaml

# 3. Get initial admin password
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d

# 4. Port-forward to access ArgoCD UI
kubectl port-forward svc/argocd-server -n argocd 8080:443

# 5. Access at https://localhost:8080
# Username: admin
# Password: <from step 3>

# 6. Deploy applications
kubectl apply -f argocd-appproject.yaml -n argocd
kubectl apply -f applications/ -n argocd
```

## Files in This Directory

- `argocd-installation.yaml`: Official ArgoCD release manifests
- `argocd-values.yaml`: Helm values for ArgoCD configuration
- `argocd-appproject.yaml`: AppProject for RBAC and environment isolation
- `applications/`: Directory containing ArgoCD Application CRDs
  - `menu-service.yaml`: ArgoCD app for menu-service
  - `order-service.yaml`: ArgoCD app for order-service
  - `gateway.yaml`: ArgoCD app for gateway
  - `frontend.yaml`: ArgoCD app for frontend
  - `postgres.yaml`: ArgoCD app for database

## Architecture

```
Git Repository (Source of Truth)
    │
    │ (ArgoCD watches these paths)
    │
    ├─ gitops/dev/
    │   ├─ kustomization.yaml
    │   ├─ menu-service/
    │   ├─ order-service/
    │   └─ gateway/
    │
    ├─ gitops/staging/
    │   ├─ kustomization.yaml
    │   └─ [services with staging configs]
    │
    └─ gitops/prod/
        ├─ kustomization.yaml
        └─ [services with prod configs]

        ↓ (ArgoCD syncs to cluster)

Kubernetes Cluster (EKS/on-prem)
    │
    ├─ Namespace: argocd
    │   └─ ArgoCD controller + server
    │
    ├─ Namespace: default (or classybites)
    │   ├─ menu-service deployment
    │   ├─ order-service deployment
    │   ├─ gateway deployment
    │   └─ frontend deployment
    │
    └─ Namespace: monitoring
        ├─ Prometheus
        ├─ Grafana
        └─ AlertManager
```

## Key Features

### Multi-Environment Support
- **Dev**: Rapid deployment, automatic sync
- **Staging**: Manual sync approval, mirrors prod config
- **Prod**: Auto-pruning disabled, requires explicit approval for destructive changes

### Automated Sync
- Watches Git for changes
- Automatically syncs cluster to match Git state
- Rollback via Git revert

### Health Monitoring
- ArgoCD monitors deployment health
- Custom health assessments for complex resources
- Integration with Prometheus for metrics

### RBAC and Isolation
- AppProject restricts teams to specific namespaces/clusters
- Read-only vs read-write permissions per team
- LDAP/OIDC integration available

## Workflow

### 1. Deploy New Release
```bash
# 1. Update image tag in gitops/prod/menu-service/kustomization.yaml
# 2. Commit and push to main branch
git add gitops/prod/menu-service/
git commit -m "Update menu-service to v1.1.0"
git push origin main

# 3. ArgoCD detects change (within 3 minutes by default)
# 4. Review changes in ArgoCD UI
# 5. Click "Sync" to deploy (or wait for auto-sync if enabled)

# OR enable auto-sync for non-prod environments:
# kubectl patch app menu-service-dev -p '{"spec":{"syncPolicy":{"automated":{"prune":true,"selfHeal":true}}}}' --type merge
```

### 2. Rollback to Previous Version
```bash
# Via Git (preferred):
git revert <commit-hash>
git push origin main

# Or via ArgoCD:
kubectl patch app menu-service-prod --type merge -p '{"spec":{"source":{"targetRevision":"v1.0.0"}}}'
```

### 3. Promote from Dev → Staging → Prod
```bash
# 1. Commit to dev, test thoroughly
git add gitops/dev/
git commit -m "Test feature X in dev"
git push origin main

# 2. After validation in dev, cherry-pick to staging
git cherry-pick <dev-commit-hash>
git push origin main  # ArgoCD auto-syncs staging

# 3. After staging approval, cherry-pick to prod
git cherry-pick <staging-commit-hash>
git push origin main
```

## Monitoring and Alerts

### ArgoCD Metrics
```bash
# Port-forward to Prometheus
kubectl port-forward -n prometheus svc/prometheus 9090:9090

# Query ArgoCD metrics:
# argocd_app_reconcile_count
# argocd_app_sync_total
# argocd_server_http_request_duration_seconds
```

### Health Status Alerts
- Pod CrashLoopBackOff → Alert
- Deployment replicas mismatch → Alert
- Sync failure → Alert
- OutOfSync > 30min → Alert

## Troubleshooting

### ArgoCD not syncing changes
```bash
# Check ArgoCD controller logs
kubectl logs -n argocd -l app.kubernetes.io/name=argocd-controller-manager

# Check Git repository connectivity
kubectl exec -it -n argocd <argocd-repo-server-pod> -- git ls-remote https://github.com/you/dinelite

# Manually trigger refresh
argocd app get <app-name>
argocd app wait <app-name>
```

### Pod not deploying
```bash
# Check ArgoCD app status
kubectl get application -n argocd
kubectl describe application <app-name> -n argocd

# Check resource conditions
kubectl describe deployment <app-name> -n default
kubectl logs -n default <pod-name>
```

### OutOfSync status
```bash
# Review diff
argocd app diff <app-name>

# Force reconcile
argocd app sync <app-name>

# Or via manual sync in UI
```

## Advanced Configuration

### Using Helm with ArgoCD
```yaml
source:
  repoURL: https://github.com/you/dinelite
  path: helm/classybites-chart
  helm:
    releaseName: classybites
    values: |
      image:
        tag: latest
```

### Using Kustomize with ArgoCD
```yaml
source:
  repoURL: https://github.com/you/dinelite
  path: gitops/prod
  kustomize:
    version: v4.5.4
    patches:
      - target:
          kind: Deployment
        patch: |-
          - op: replace
            path: /spec/replicas
            value: 3
```

### Using Plugins (Helm + Kustomize)
```yaml
source:
  repoURL: https://github.com/you/dinelite
  path: gitops/prod/menu-service
  plugin:
    name: helm-kustomize
```

## Security Best Practices

1. **Use HTTPS for Git repository**
   ```bash
   argocd repo add https://github.com/you/dinelite --username git --password <personal-access-token>
   ```

2. **Enable RBAC**
   ```bash
   kubectl patch configmap argocd-rbac-cm -p '{"data":{"policy.default":"role:readonly"}}' -n argocd
   ```

3. **Restrict SSH access**
   - Use deploy keys for repository access
   - Rotate keys regularly
   - Use OIDC for user access

4. **Encrypt secrets in Git**
   - Use Sealed Secrets or External Secrets
   - Never commit plaintext secrets
   - Example: [Sealed Secrets integration below]

5. **Enable Audit Logging**
   ```bash
   kubectl patch configmap argocd-cmd-params-cm -p '{"data":{"server.audit.log":"true"}}' -n argocd
   ```

## Integration with Previous Phases

### Phase 5 (CI/CD) → Phase 9 (GitOps)
- GitHub Actions builds images and pushes to ECR
- Commits image tag to gitops/ directory
- ArgoCD detects commit and syncs to Kubernetes

### Phase 6 (Monitoring) → Phase 9 (GitOps)
- Prometheus scrapes ArgoCD metrics
- Alert rules trigger on sync failures
- ArgoCD controller logs to ELK/CloudWatch

### Phase 8 (AWS) → Phase 9 (GitOps)
- ArgoCD Application CRDs reference EKS cluster
- GitOps workflow manages Terraform-deployed infrastructure
- Deployment user has IRSA role for AWS API access

## Next Steps

See specific files for:
- Installation: `argocd-installation.yaml`
- Configuration: `argocd-values.yaml`
- RBAC/Isolation: `argocd-appproject.yaml`
- Applications: `applications/` directory
