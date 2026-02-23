# ClassyBites - Phase 3: Kubernetes Deployment Guide

## Quick Start

### 1. Prerequisites

```bash
# Install kubectl
# https://kubernetes.io/docs/tasks/tools/

# Install a Kubernetes cluster (choose one):
# - Local: Minikube, Docker Desktop, Kind
# - Cloud: EKS, GKE, AKS
# - Managed: Linode, DigitalOcean, etc.

# Verify cluster access
kubectl cluster-info
kubectl get nodes
```

### 2. Deployment Steps

```bash
# 1. Create namespace
kubectl apply -f k8s/namespace.yaml

# 2. Create secrets and configmaps
kubectl apply -f k8s/configmaps/
kubectl apply -f k8s/secrets/

# 3. Create service account (RBAC)
kubectl apply -f k8s/serviceaccount.yaml

# 4. Create PostgreSQL
kubectl apply -f k8s/postgres/

# 5. Wait for PostgreSQL to be ready (can take 30-60 seconds)
kubectl wait --for=condition=ready pod \
  -l app=postgres -n classybites --timeout=300s

# 6. Create backend services
kubectl apply -f k8s/menu-service/
kubectl apply -f k8s/order-service/

# 7. Create API gateway
kubectl apply -f k8s/gateway/

# 8. Create Ingress
kubectl apply -f k8s/ingress.yaml

# 9. Optional: Apply network policies
kubectl apply -f k8s/network-policy.yaml

# 10. Optional: Apply autoscaling
kubectl apply -f k8s/menu-service/hpa.yaml
kubectl apply -f k8s/order-service/hpa.yaml
kubectl apply -f k8s/gateway/hpa.yaml

# 11. Optional: Apply disruption budgets
kubectl apply -f k8s/menu-service/pdb.yaml
kubectl apply -f k8s/order-service/pdb.yaml
kubectl apply -f k8s/gateway/pdb.yaml
```

### 3. Verification

```bash
# Check all resources in namespace
kubectl get all -n classybites

# Check specific resources
kubectl get deployments -n classybites
kubectl get statefulsets -n classybites
kubectl get services -n classybites
kubectl get ingress -n classybites
kubectl get configmap -n classybites
kubectl get secret -n classybites

# Check pod status
kubectl get pods -n classybites
kubectl get pods -n classybites -o wide

# Check specific pod
kubectl describe pod <pod-name> -n classybites

# View logs
kubectl logs -n classybites -l app=menu-service
kubectl logs -n classybites -l app=order-service
kubectl logs -n classybites -l app=gateway
kubectl logs -n classybites -l app=postgres
```

### 4. Testing

#### Local Port Forward

```bash
# Forward gateway to local port
kubectl port-forward -n classybites svc/gateway 8080:80

# In another terminal, test the API
curl http://localhost:8080/api/menu
curl -X POST http://localhost:8080/api/orders \
  -H "Content-Type: application/json" \
  -d '{"items": [{"menu_item_id": 1, "quantity": 2}], "customer_name": "Test"}'
```

#### Direct Pod Access

```bash
# Execute command in pod
kubectl exec -it -n classybites <pod-name> -- /bin/sh

# Test menu service from order service pod
kubectl exec -it -n classybites \
  $(kubectl get pod -n classybites -l app=order-service -o jsonpath='{.items[0].metadata.name}') \
  -- curl http://menu-service:8080/health
```

#### Database Access

```bash
# Connect to PostgreSQL
kubectl exec -it -n classybites postgres-0 -- psql -U classybites_app -d classybites_db

# Sample queries
SELECT COUNT(*) FROM menu_items;
SELECT COUNT(*) FROM orders;
```

---

## Kubernetes Resources Explained

### Namespace
- Isolates all ClassyBites resources
- Useful for multi-tenant or multi-environment clusters
- Delete namespace removes all resources

```bash
kubectl delete namespace classybites
```

### Deployments (Stateless)
- **menu-service**: 3 replicas, auto-restart on failure
- **order-service**: 3 replicas, waits for menu-service
- **gateway**: 3 replicas, NGINX reverse proxy

Features:
- RollingUpdate strategy (no downtime)
- Liveness probe (restart if unhealthy)
- Readiness probe (remove from load balancer if not ready)
- Anti-affinity (spread across nodes)

### StatefulSet (Stateful)
- **postgres**: 1 replica with persistent storage
- Uses headless Service for DNS
- VolumeClaimTemplate creates PVC automatically
- Stable pod name: `postgres-0`

### Services
- **ClusterIP** (default): Internal service discovery
- **Headless** (postgres): DNS for StatefulSet
- Load balancing across pod replicas

DNS: `<service>.<namespace>.svc.cluster.local`

### ConfigMaps
- Store non-sensitive configuration
- Mounted as environment variables
- Update without redeploying containers (restart pods for changes)

### Secrets
- Store sensitive data (base64-encoded)
- Use Sealed Secrets or Vault in production
- Mounted as environment variables

### Ingress
- External traffic routing
- TLS termination
- Host-based and path-based routing

### Network Policies
- Zero-trust networking model
- Restrict pod-to-pod communication
- Default: deny all, then allow specific paths

### HorizontalPodAutoscaler (HPA)
- Automatically scale deployments
- Based on CPU/memory usage or custom metrics
- Requires metrics-server
- Min/max replicas configured

### PodDisruptionBudget (PDB)
- Ensures availability during cluster maintenance
- Prevents eviction of too many pod replicas
- minAvailable: 2 (keep at least 2 pods running)

---

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl describe pod <pod-name> -n classybites

# Common causes:
# - ImagePullBackOff: image not found in registry
# - CrashLoopBackOff: application crashed
# - Pending: waiting for resources or node

# View logs
kubectl logs <pod-name> -n classybites
kubectl logs <pod-name> -n classybites --previous  # Previous crashed pod
```

### Service Not Accessible

```bash
# Check service and endpoints
kubectl get svc -n classybites
kubectl get endpoints -n classybites

# Test DNS from a pod
kubectl exec -it <pod> -n classybites -- nslookup menu-service
kubectl exec -it <pod> -n classybites -- curl http://menu-service:8080/health

# Check network policies (if enabled)
kubectl get networkpolicy -n classybites
```

### Database Connection Issues

```bash
# Check PostgreSQL pod
kubectl logs postgres-0 -n classybites

# Check database initialization
kubectl describe pod postgres-0 -n classybites

# Verify PVC
kubectl get pvc -n classybites
kubectl describe pvc postgres-data-postgres-0 -n classybites

# Test connection from app pod
kubectl exec -it <app-pod> -n classybites -- \
  psql -h postgres -U classybites_app -d classybites_db -c "SELECT 1"
```

### High Memory/CPU Usage

```bash
# Check resource usage
kubectl top pods -n classybites
kubectl top nodes

# Check resource limits
kubectl describe deployment menu-service -n classybites | grep -A 5 "Limits"

# View HPA status
kubectl get hpa -n classybites
kubectl describe hpa menu-service-hpa -n classybites
```

### Rolling Update/Deployment Issues

```bash
# Check deployment status
kubectl rollout status deployment/menu-service -n classybites

# View rollout history
kubectl rollout history deployment/menu-service -n classybites

# Rollback to previous version
kubectl rollout undo deployment/menu-service -n classybites

# Monitor during deployment
kubectl get pods -n classybites -w  # Watch mode
```

---

## Production Checklist

- [ ] **Secrets encrypted at rest** in etcd (use --encryption-provider-config)
- [ ] **Sealed Secrets** or **Vault** instead of plain base64
- [ ] **TLS/HTTPS** enabled in Ingress with valid certificate
- [ ] **Resource quotas** set for namespace
- [ ] **Network policies** restricting traffic
- [ ] **Pod security policies** enforcing standards
- [ ] **RBAC** with minimal permissions (ServiceAccount)
- [ ] **Log aggregation** (ELK, Datadog, CloudWatch)
- [ ] **Monitoring & alerting** (Prometheus, Grafana)
- [ ] **Backup strategy** for PostgreSQL data
- [ ] **Health checks** properly configured
- [ ] **PodDisruptionBudget** protecting critical pods
- [ ] **Storage class** appropriate for workload (SSD for production)
- [ ] **Resource requests/limits** based on actual usage
- [ ] **Load testing** before production traffic
- [ ] **Disaster recovery** plan and testing

---

## Advanced Topics

### Scaling PostgreSQL for HA

```yaml
# StatefulSet replicas: 3
# Primary: postgres-0
# Replicas: postgres-1, postgres-2
# Requires: Patroni or similar HA solution
```

### Custom Metrics for HPA

```yaml
# Scale based on request rate, latency, etc.
# Requires: Prometheus + custom metrics API
```

### Istio Service Mesh

```yaml
# Advanced traffic management
# Canary deployments
# Circuit breaking
# Mutual TLS
```

### GitOps Workflow (ArgoCD)

```yaml
# Continuous deployment from Git
# Auto-sync configuration changes
# Phase 9 will cover this
```

---

## Files Generated

| File | Purpose |
|------|---------|
| `k8s/namespace.yaml` | Namespace isolation |
| `k8s/configmaps/*.yaml` | Non-sensitive configuration |
| `k8s/secrets/db-credentials.yaml` | Database secrets |
| `k8s/configmaps/postgres-init.yaml` | Database initialization |
| `k8s/menu-service/deployment.yaml` | Menu service deployment |
| `k8s/menu-service/service.yaml` | Service discovery |
| `k8s/menu-service/hpa.yaml` | Auto-scaling |
| `k8s/menu-service/pdb.yaml` | Disruption budget |
| `k8s/order-service/deployment.yaml` | Order service deployment |
| `k8s/order-service/service.yaml` | Service discovery |
| `k8s/order-service/hpa.yaml` | Auto-scaling |
| `k8s/order-service/pdb.yaml` | Disruption budget |
| `k8s/gateway/deployment.yaml` | Gateway deployment |
| `k8s/gateway/service.yaml` | Service discovery |
| `k8s/gateway/hpa.yaml` | Auto-scaling |
| `k8s/gateway/pdb.yaml` | Disruption budget |
| `k8s/postgres/statefulset.yaml` | Database StatefulSet |
| `k8s/postgres/service.yaml` | Database service |
| `k8s/postgres/pvc.yaml` | Persistent storage |
| `k8s/ingress.yaml` | External traffic routing |
| `k8s/network-policy.yaml` | Zero-trust networking |
| `k8s/serviceaccount.yaml` | RBAC configuration |

---

## Next Phase: Helm (Phase 4)

Phase 4 will create Helm charts to:
- Parameterize manifests
- Support dev/staging/prod environments
- Simplify deployments
- Enable version control for infrastructure

Ready to proceed? 🚀
