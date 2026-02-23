# ClassyBites - Phase 3: Kubernetes Deployment

This phase covers production-ready Kubernetes manifests for running ClassyBites on a Kubernetes cluster.

---

## Overview

### Architecture

```
Internet
    ↓
Ingress (ALB/NGINX, handles TLS)
    ↓
Service: gateway (ClusterIP, port 80)
    ↓
Deployment: gateway (NGINX, 3 replicas)
    ├──→ Service: menu-service (ClusterIP, port 8080)
    │        ↓
    │    Deployment: menu-service (FastAPI, 3 replicas)
    │        ↓
    │    PostgreSQL Service (ClusterIP, port 5432)
    │
    └──→ Service: order-service (ClusterIP, port 8080)
             ↓
         Deployment: order-service (FastAPI, 3 replicas)
             ↓
         PostgreSQL Service (ClusterIP, port 5432)
                ↓
            StatefulSet: postgres (1 replica)
                ↓
            PersistentVolumeClaim
```

### Namespace
All resources deployed in: `classybites` namespace

### ConfigMaps
- `menu-service-config` - Menu service configuration
- `order-service-config` - Order service configuration
- `postgres-init` - Database initialization script

### Secrets
- `db-credentials` - PostgreSQL user/password
- `menu-service-secret` - Service-specific secrets (if needed)

---

## Kubernetes Resources

### 1. Namespace
**File:** `k8s/namespace.yaml`

Isolates all ClassyBites resources in dedicated namespace.

### 2. PostgreSQL StatefulSet
**File:** `k8s/postgres/statefulset.yaml`

- Single replica (can scale up for HA)
- PersistentVolumeClaim for data persistence
- Service for DNS discovery
- Init container for schema setup
- Resource limits to prevent node OOM

### 3. ConfigMaps
**Files:** `k8s/configmaps/*.yaml`

Store non-sensitive configuration:
```yaml
menu-service-config:
  APP_ENV: production
  SERVICE_NAME: menu-service
  DB_HOST: postgres
  LOG_LEVEL: INFO
  
order-service-config:
  APP_ENV: production
  SERVICE_NAME: order-service
  DB_HOST: postgres
  MENU_SERVICE_URL: http://menu-service:8080
  ENABLE_RECOMMENDATIONS: "false"
```

### 4. Secrets
**File:** `k8s/secrets/db-secret.yaml`

Store sensitive data (encrypted at rest):
```yaml
db-credentials:
  DB_USER: classybites_app
  DB_PASSWORD: <base64-encoded-strong-password>
```

**Production Note:** Use Sealed Secrets or HashiCorp Vault instead of plain base64.

### 5. Deployments (Menu & Order Services)

**Files:**
- `k8s/menu-service/deployment.yaml`
- `k8s/order-service/deployment.yaml`

Features:
- 3 replicas for high availability
- Resource requests/limits (CPU, memory)
- Liveness probe (restarts if unhealthy)
- Readiness probe (removes from load balancer if not ready)
- ConfigMap for configuration
- Secret for credentials
- Pod security standards
- Anti-affinity rules (spread across nodes)

### 6. Deployment: Gateway (NGINX)

**File:** `k8s/gateway/deployment.yaml`

- 3 replicas
- Routes traffic to backend services via DNS
- ConfigMap for NGINX configuration
- No inter-service calls, only receives traffic

### 7. Services (ClusterIP)

**Files:**
- `k8s/menu-service/service.yaml`
- `k8s/order-service/service.yaml`
- `k8s/gateway/service.yaml`
- `k8s/postgres/service.yaml`

Service discovery via DNS:
```
menu-service.classybites.svc.cluster.local:8080
order-service.classybites.svc.cluster.local:8080
postgres.classybites.svc.cluster.local:5432
```

### 8. Ingress

**File:** `k8s/ingress.yaml`

Exposes gateway to external traffic:
```
External → Ingress (classybites.example.com) → gateway Service
```

Supports:
- HTTPS/TLS termination
- Host-based routing
- Path-based routing (if needed)

### 9. HorizontalPodAutoscaler (HPA)

**Files:**
- `k8s/menu-service/hpa.yaml`
- `k8s/order-service/hpa.yaml`
- `k8s/gateway/hpa.yaml`

Scales based on CPU usage:
```
Min replicas: 2
Max replicas: 5
Target CPU: 70%
```

### 10. PodDisruptionBudget (PDB)

**Files:**
- `k8s/menu-service/pdb.yaml`
- `k8s/order-service/pdb.yaml`
- `k8s/gateway/pdb.yaml`

Ensures disruption tolerance during node maintenance:
```
Min available: 2 (at least 2 pods running during disruptions)
```

### 11. Network Policies (Optional - Phase 3+)

**File:** `k8s/network-policy.yaml`

Implements zero-trust networking:
- Menu service: Allow from order service, deny all others
- Order service: Allow from gateway and menu service
- Gateway: Allow from Ingress only

---

## Health Checks

### Liveness Probe
```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8080
  initialDelaySeconds: 20
  periodSeconds: 10
  timeoutSeconds: 3
  failureThreshold: 3
```

Purpose: Restart container if service is deadlocked.

### Readiness Probe
```yaml
readinessProbe:
  httpGet:
    path: /readiness
    port: 8080
  initialDelaySeconds: 10
  periodSeconds: 5
  timeoutSeconds: 3
  failureThreshold: 2
```

Purpose: Remove pod from load balancer if not ready to accept traffic.

---

## Resource Management

### Requests (Guaranteed)
```yaml
requests:
  cpu: 100m        # 0.1 CPU cores
  memory: 128Mi     # 128 MiB RAM
```

### Limits (Maximum)
```yaml
limits:
  cpu: 500m        # 0.5 CPU cores (can burst)
  memory: 512Mi     # 512 MiB RAM (OOMKilled if exceeded)
```

These are per pod, multiplied by replicas:
- Menu service: 3 × 500m CPU = 1.5 CPU cores total
- Order service: 3 × 500m CPU = 1.5 CPU cores total
- Gateway: 3 × 250m CPU = 0.75 CPU cores total

---

## Storage

### PostgreSQL Volume
```yaml
kind: PersistentVolumeClaim
spec:
  accessModes:
    - ReadWriteOnce
  resources:
    requests:
      storage: 10Gi
```

Provides:
- 10 GiB persistent storage
- Auto-mounts to StatefulSet pod
- Survives pod restarts
- Can be backed by cloud storage (EBS, PD, etc.)

---

## Deployment Topology

### High Availability
- **3 replicas** per service ensures:
  - At least 1 pod survives node failure
  - Rolling updates with zero downtime
  - Load balancing across nodes

### Pod Affinity
Anti-affinity rules spread pods across nodes:
```yaml
affinity:
  podAntiAffinity:
    preferredDuringSchedulingIgnoredDuringExecution:
      - weight: 100
        podAffinityTerm:
          labelSelector:
            matchExpressions:
              - key: app
                operator: In
                values:
                  - menu-service
          topologyKey: kubernetes.io/hostname
```

---

## Deployment Order

Services must be deployed in this order:

1. **Namespace** - Create isolated namespace
2. **Secrets** - Database credentials (referenced by all services)
3. **ConfigMaps** - Configuration (referenced by all services)
4. **PostgreSQL** - Database (dependencies wait for this)
5. **Menu Service** - No inter-service dependencies
6. **Order Service** - Depends on menu-service
7. **Gateway** - Depends on menu/order services
8. **Ingress** - External traffic routing
9. **HPA** - Autoscaling (optional, can be applied anytime)
10. **PDB** - Disruption budgets (optional, applied after deployments)

---

## Verification Commands

### Check Namespace
```bash
kubectl get namespace
kubectl describe namespace classybites
```

### Check Deployments
```bash
kubectl get deployments -n classybites
kubectl get pods -n classybites
kubectl describe deployment menu-service -n classybites
```

### Check Services
```bash
kubectl get services -n classybites
kubectl get endpoints -n classybites
```

### Check ConfigMaps & Secrets
```bash
kubectl get configmap -n classybites
kubectl get secret -n classybites
```

### View Logs
```bash
kubectl logs -n classybites -l app=menu-service --tail 100
kubectl logs -n classybites -l app=order-service --tail 100
```

### Port Forward for Testing
```bash
# Access menu-service locally
kubectl port-forward -n classybites svc/menu-service 8001:8080

# Access gateway locally
kubectl port-forward -n classybites svc/gateway 8080:80
```

---

## Environment Variable Mapping

### From ConfigMap
```yaml
env:
  - name: APP_ENV
    valueFrom:
      configMapKeyRef:
        name: menu-service-config
        key: APP_ENV
```

### From Secret
```yaml
env:
  - name: DB_PASSWORD
    valueFrom:
      secretKeyRef:
        name: db-credentials
        key: DB_PASSWORD
```

---

## Resource Quotas (Optional)

Limit namespace resource consumption:

```yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: classybites-quota
  namespace: classybites
spec:
  hard:
    requests.cpu: "10"
    requests.memory: "20Gi"
    limits.cpu: "20"
    limits.memory: "40Gi"
    pods: "50"
```

---

## Next Steps

### Before Deploying to Kubernetes

1. **Install kubectl** - Kubernetes CLI
2. **Configure cluster access** - kubeconfig file
3. **Create Kubernetes cluster** - Local (Minikube, Docker Desktop) or cloud (EKS, GKE, AKS)
4. **Verify cluster health** - `kubectl cluster-info`
5. **Optional: Install metrics-server** - For HPA to work

### Deployment Flow

```bash
# 1. Create namespace
kubectl apply -f k8s/namespace.yaml

# 2. Create secrets & configmaps
kubectl apply -f k8s/configmaps/
kubectl apply -f k8s/secrets/

# 3. Deploy PostgreSQL
kubectl apply -f k8s/postgres/

# 4. Wait for PostgreSQL to be ready
kubectl wait --for=condition=ready pod \
  -l app=postgres -n classybites --timeout=300s

# 5. Deploy services
kubectl apply -f k8s/menu-service/
kubectl apply -f k8s/order-service/
kubectl apply -f k8s/gateway/

# 6. Deploy ingress
kubectl apply -f k8s/ingress.yaml

# 7. Verify all services are healthy
kubectl get pods -n classybites
```

### Accessing the Application

After deployment:

```bash
# Get Ingress IP/hostname
kubectl get ingress -n classybites

# Access via browser
https://classybites.example.com

# Or port-forward for local testing
kubectl port-forward -n classybites svc/gateway 8080:80
# Then access: http://localhost:8080
```

---

## Troubleshooting

### Pod not starting?
```bash
kubectl describe pod <pod-name> -n classybites
kubectl logs <pod-name> -n classybites
```

### Service not accessible?
```bash
kubectl get services -n classybites
kubectl get endpoints -n classybites
kubectl exec -it <pod-name> -n classybites -- curl http://menu-service:8080/health
```

### Database connection issues?
```bash
# Check PostgreSQL pod
kubectl logs -n classybites -l app=postgres

# Test DB connection from a pod
kubectl exec -it <app-pod> -n classybites -- psql -h postgres -U classybites_app -d classybites_db
```

---

## Production Readiness Checklist

- [ ] TLS/HTTPS configured in Ingress
- [ ] Resource requests/limits set
- [ ] Liveness/readiness probes working
- [ ] PodDisruptionBudget protecting critical pods
- [ ] Network Policies enforcing zero-trust
- [ ] Persistent storage backed by production volume provider
- [ ] Regular backups of PostgreSQL data
- [ ] Log aggregation (ELK, Datadog, etc.)
- [ ] Monitoring & alerting (Prometheus, Grafana)
- [ ] Secrets encrypted at rest
- [ ] RBAC policies restricting access
- [ ] Resource quotas per namespace

---

## Phase 3 Deliverables Checklist

Generated files:
- ✅ k8s/namespace.yaml
- ✅ k8s/configmaps/menu-service-config.yaml
- ✅ k8s/configmaps/order-service-config.yaml
- ✅ k8s/secrets/db-credentials.yaml
- ✅ k8s/menu-service/deployment.yaml
- ✅ k8s/menu-service/service.yaml
- ✅ k8s/menu-service/hpa.yaml
- ✅ k8s/menu-service/pdb.yaml
- ✅ k8s/order-service/deployment.yaml
- ✅ k8s/order-service/service.yaml
- ✅ k8s/order-service/hpa.yaml
- ✅ k8s/order-service/pdb.yaml
- ✅ k8s/gateway/deployment.yaml
- ✅ k8s/gateway/service.yaml
- ✅ k8s/gateway/hpa.yaml
- ✅ k8s/gateway/pdb.yaml
- ✅ k8s/postgres/statefulset.yaml
- ✅ k8s/postgres/service.yaml
- ✅ k8s/postgres/pvc.yaml
- ✅ k8s/ingress.yaml
- ✅ k8s/network-policy.yaml (optional)

Ready for Phase 4 - Helm for templating and parameterization? 🚀

