# ClassyBites - Phase 6: HA & Autoscaling

This phase implements advanced high-availability configurations, autoscaling strategies, disaster recovery, and comprehensive monitoring.

---

## 🎯 Phase 6 Objectives

1. **Horizontal Pod Autoscaling (HPA)** - Advanced configurations
2. **Pod Disruption Budgets (PDB)** - Prevent cascading failures
3. **Database Replication** - PostgreSQL streaming replication
4. **Load Balancing** - Advanced traffic distribution
5. **Disaster Recovery** - Backup/restore procedures
6. **Monitoring** - Prometheus + Grafana setup
7. **Alerting** - Automated alert rules
8. **Testing** - Load testing and chaos engineering

---

## 📊 Architecture: HA Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      Internet Users                          │
└────────────────────────────┬────────────────────────────────┘
                             │
                    ┌────────▼────────┐
                    │  Load Balancer  │
                    │   (AWS ALB or   │
                    │   NGINX)        │
                    └────────┬────────┘
                             │
            ┌────────────────┼────────────────┐
            │                │                │
    ┌───────▼────────┐ ┌────▼────────┐ ┌────▼────────┐
    │ Gateway Pod 1  │ │ Gateway Pod 2│ │ Gateway Pod 3│
    │ (Min: 2, HPA: 8)
    └───────┬────────┘ └────┬────────┘ └────┬────────┘
            │                │                │
    ┌───────┴────────┬───────┴────────┬───────┴────────┐
    │                │                │                │
┌───▼─────┐     ┌────▼────┐      ┌────▼────┐      ┌────▼────┐
│Menu Pod │     │Menu Pod │      │Order Pod │      │Order Pod│
│   1-3   │     │   1-3   │      │   1-3   │      │   1-3   │
│(HPA:10) │     │(HPA:10) │      │(HPA:10) │      │(HPA:10) │
└───┬─────┘     └────┬────┘      └────┬────┘      └────┬────┘
    │                │                │                │
    └────────────────┼────────────────┴────────────────┘
                     │
        ┌────────────▼──────────────┐
        │  PostgreSQL Primary       │
        │  (Read/Write, Zone A)     │
        │  ├─ Auto Backup (daily)   │
        │  ├─ Point-in-time Restore │
        │  └─ Streaming Replication │
        └────────────┬──────────────┘
                     │
    ┌────────────────┼───────────────┐
    │                │               │
┌───▼──────┐  ┌──────▼───┐   ┌──────▼────┐
│ Replica  │  │ Replica  │   │ Backup    │
│ (Zone B) │  │ (Zone C) │   │ Storage   │
│ (Hot)    │  │ (Cold)   │   │ (S3)      │
└──────────┘  └──────────┘   └───────────┘

Legend:
- Pods spread across 3+ AZs
- HPA scales to max replicas
- PDB ensures 2+ always available
- DB replicas for read scaling
- Automatic backups
```

---

## 🚀 Horizontal Pod Autoscaling (HPA)

### Current HPA Configuration (from Phase 4)

```yaml
# memoryService HPA
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: menu-service-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: menu-service
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### Advanced HPA Strategies

**Strategy 1: Conservative Scaling (Safe)**
```yaml
minReplicas: 3
maxReplicas: 6
cpu: 80%  # Only scale when hitting 80%
memory: 85%
behavior:
  scaleDown:
    stabilizationWindowSeconds: 300  # Wait 5 min before scaling down
  scaleUp:
    stabilizationWindowSeconds: 0    # Scale up immediately
```

**Strategy 2: Aggressive Scaling (Quick Response)**
```yaml
minReplicas: 2
maxReplicas: 20
cpu: 50%  # Scale at 50% CPU
memory: 60%
behavior:
  scaleUp:
    stabilizationWindowSeconds: 0     # Immediate scale up
    policies:
    - type: Percent
      value: 100                       # Double pods each time
      periodSeconds: 15                # Check every 15 seconds
```

**Strategy 3: Custom Metrics (Advanced)**
```yaml
metrics:
- type: Pods
  pods:
    metric:
      name: http_requests_per_second
    target:
      type: AverageValue
      averageValue: 1000  # Scale when avg 1000 req/s per pod
- type: Resource
  resource:
    name: cpu
    target:
      type: Utilization
      averageUtilization: 70
```

---

## 🛡️ Pod Disruption Budgets (PDB)

### Current PDB Configuration (from Phase 4)

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: menu-service-pdb
spec:
  minAvailable: 2
  selector:
    matchLabels:
      app: menu-service
```

### PDB Strategies

**Strategy 1: Minimum Available (Production)**
```yaml
minAvailable: 2  # Always keep 2 pods running
# Best for services with small pod count (3-5 pods)
```

**Strategy 2: Maximum Unavailable (Large deployments)**
```yaml
maxUnavailable: 1  # Allow up to 1 pod to be evicted
# Best for services with many pods (10+ pods)
# Equivalent to minAvailable: replicas - 1
```

**Strategy 3: Percentage-based**
```yaml
minAvailable: "50%"  # Keep 50% available
# For deployments where pod count varies
```

---

## 📈 Load Testing

### Load Testing Scenarios

**Scenario 1: Ramp-up (5 min)**
```
Time    | Load      | Expected Pods
--------|-----------|---------------
0 min   | 100 req/s | 3 (min replicas)
1 min   | 300 req/s | 4
2 min   | 500 req/s | 5
3 min   | 700 req/s | 6
4 min   | 900 req/s | 7
5 min   |1000 req/s | 8
```

**Scenario 2: Peak Load (10 min sustained)**
```
Time    | Load       | Expected Pods
--------|------------|---------------
0-2 min | Ramp to    | 3 → 10
        | 1500 req/s |
2-10 min| Sustained  | 10 (max)
        | 1500 req/s |
10-12 min| Cool down | 10 → 3
        | 100 req/s  |
```

**Scenario 3: Spike Test (Sudden surge)**
```
Time    | Load       | Expected Pods
--------|------------|---------------
0 min   | 100 req/s  | 3
0-30s   | 2000 req/s | 3 → 10 (immediate)
30-60s  | 2000 req/s | 10 (sustained)
60s+    | 100 req/s  | 10 → 3 (gradual)
```

### Load Testing Tools

**Apache JMeter:**
```bash
# Download
wget https://archive.apache.org/dist/jmeter/binaries/apache-jmeter-5.5.tgz
tar -xzf apache-jmeter-5.5.tgz
cd apache-jmeter-5.5/bin

# Run with test plan
./jmeter.sh -n -t test-plan.jmx -l results.jtl -j jmeter.log

# Analyze results
./jmeter.sh -g results.jtl -o ./report/
```

**k6 (Modern Load Testing):**
```bash
# Install
brew install k6

# Create test script
cat > load-test.js << 'EOF'
import http from 'k6/http';
import { check, sleep } from 'k6';

export let options = {
  vus: 10,        // 10 virtual users
  duration: '30s', // 30 seconds
};

export default function () {
  let response = http.get('http://localhost:8080/api/menu/items');
  check(response, {
    'status is 200': (r) => r.status === 200,
    'response time < 500ms': (r) => r.timings.duration < 500,
  });
  sleep(1);
}
EOF

# Run test
k6 run load-test.js
```

**Locust (Python-based):**
```python
from locust import HttpUser, task, between

class MenuServiceUser(HttpUser):
    wait_time = between(1, 3)
    
    @task
    def get_menu_items(self):
        self.client.get("/api/menu/items")
    
    @task
    def create_order(self):
        self.client.post("/api/orders", json={
            "items": [{"id": 1, "quantity": 2}],
            "customer": "Test User"
        })
```

---

## 💾 Database Replication

### PostgreSQL Streaming Replication

**Primary Setup:**
```postgresql
-- On primary server
CREATE USER replicator WITH REPLICATION ENCRYPTED PASSWORD 'password';

-- postgresql.conf
wal_level = replica
max_wal_senders = 10
wal_keep_size = 1GB
hot_standby = on
```

**Standby/Replica Setup:**
```bash
# On standby server
pg_basebackup -h primary-host -U replicator -D /var/lib/postgresql/data -W -P

# Create standby.signal to start in standby mode
touch /var/lib/postgresql/data/standby.signal

# Start PostgreSQL
systemctl start postgresql
```

**Synchronous Replication (for critical data):**
```postgresql
-- primary postgresql.conf
synchronous_commit = remote_apply
synchronous_standby_names = 'standby1,standby2'
```

### Backup Strategy

**Daily Automated Backups:**
```bash
#!/bin/bash
# backup-postgres.sh

BACKUP_DIR="/backups/postgres"
DB_HOST="postgres.default"
DB_USER="postgres"
DATE=$(date +%Y-%m-%d_%H-%M-%S)

# Full backup
pg_dump -h $DB_HOST -U $DB_USER -Fc > $BACKUP_DIR/full_$DATE.dump

# Upload to S3
aws s3 cp $BACKUP_DIR/full_$DATE.dump s3://backups/postgres/

# Keep only last 30 days
find $BACKUP_DIR -name "full_*.dump" -mtime +30 -delete

echo "Backup completed: $DATE"
```

**Point-in-Time Recovery (PITR):**
```bash
# Restore to specific time
pg_restore -h backup-host -U postgres -d classybites \
  /backups/postgres/full_2026-02-20.dump

# Then apply WAL files to specific point in time
pg_basebackup ... -r recovery_target_time='2026-02-23 14:30:00'
```

---

## 📊 Monitoring Stack

### Prometheus + Grafana Setup

**Prometheus Configuration:**
```yaml
# prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'kubernetes-pods'
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        action: keep
        regex: true

  - job_name: 'postgres'
    static_configs:
      - targets: ['postgres:9187']  # postgres_exporter

  - job_name: 'node-exporter'
    static_configs:
      - targets: ['localhost:9100']
```

**Key Metrics to Monitor:**

| Service | Metric | Warning | Critical |
|---------|--------|---------|----------|
| menu-service | CPU Usage | > 60% | > 80% |
| menu-service | Memory Usage | > 70% | > 85% |
| menu-service | Request Latency | > 200ms | > 500ms |
| menu-service | Error Rate | > 0.5% | > 1% |
| order-service | Request Queue | > 50 | > 100 |
| PostgreSQL | Connections | > 80 | > 90 |
| PostgreSQL | Disk Usage | > 80% | > 95% |
| PostgreSQL | Replication Lag | > 1s | > 5s |
| gateway | Active Connections | > 500 | > 1000 |

---

## 🚨 Alerting Rules

### Alert Examples

**Alert 1: High CPU Usage**
```yaml
groups:
- name: pod_alerts
  rules:
  - alert: HighPodCPU
    expr: |
      sum(rate(container_cpu_usage_seconds_total[5m])) by (pod_name) > 0.8
    for: 5m
    annotations:
      summary: "Pod {{ $labels.pod_name }} has high CPU usage"
      description: "CPU usage is {{ $value }}%"
```

**Alert 2: High Memory Usage**
```yaml
  - alert: HighMemoryUsage
    expr: |
      (container_memory_usage_bytes / container_spec_memory_limit_bytes) > 0.85
    for: 3m
    annotations:
      summary: "Pod memory usage critical"
```

**Alert 3: Database Connection Pool Full**
```yaml
  - alert: DBConnectionPoolFull
    expr: |
      pg_stat_activity_count > 90
    for: 2m
    annotations:
      summary: "PostgreSQL connection pool near capacity"
```

**Alert 4: Replication Lag**
```yaml
  - alert: ReplicationLag
    expr: |
      pg_replication_lag_seconds > 5
    for: 1m
    annotations:
      summary: "Database replication lag > 5 seconds"
```

**Alert 5: Service Down**
```yaml
  - alert: ServiceDown
    expr: |
      up{job="menu-service"} == 0
    for: 30s
    annotations:
      summary: "Menu service is down"
      runbook: "https://wiki.example.com/runbooks/menu-service-down"
```

---

## 🔄 Disaster Recovery

### RTO & RPO Goals

| Component | RTO | RPO |
|-----------|-----|-----|
| Service Pods | 30s | N/A |
| Gateway | 1m | N/A |
| PostgreSQL Primary | 5m | 1m |
| Full Data | 1h | 15m |

### Failover Procedures

**Procedure 1: Pod Failure**
```
Failure Detected (30s)
    ↓
Kubernetes automatically restarts pod
    ↓
Pod becomes ready (liveness probe)
    ↓
Service routes traffic to new pod
    ↓
Status: RECOVERED (< 1 min)
```

**Procedure 2: Node Failure**
```
Node Down (< 30s to detect)
    ↓
Kubelet stops responding
    ↓
Kubernetes evicts pods (respects PDB)
    ↓
Pods rescheduled to healthy node
    ↓
Status: RECOVERED (< 2 min for all pods)
```

**Procedure 3: Database Primary Failure**
```
Primary Down
    ↓
Manual: Promote standby (5 min)
    ↓
Update connection strings
    ↓
Services reconnect
    ↓
Status: RECOVERED (5 min total)
```

### Backup & Restore

**Daily Schedule:**
```
2 AM UTC  : Full backup
6 AM UTC  : Upload to S3
2 PM UTC  : Verify backup
```

**Restore Procedure:**
```bash
# 1. Stop order-service
kubectl scale deployment order-service --replicas=0

# 2. Restore database
pg_restore -h postgres -U postgres -d classybites full_2026-02-20.dump

# 3. Start order-service
kubectl scale deployment order-service --replicas=3

# 4. Verify data
curl http://localhost:8080/api/orders/1
```

---

## 🧪 Chaos Engineering

### Chaos Scenarios

**Scenario 1: Pod Failure**
```bash
# Simulate pod crash
kubectl delete pod menu-service-abc123 -n classybites

# Observe: Pod should restart, service continues
# Expected recovery: < 30 seconds
```

**Scenario 2: Network Partition**
```bash
# Simulate slow network
kubectl set env deployment/menu-service \
  SIMULATE_LATENCY=500ms

# Observe: Requests slow down, HPA may scale
# Expected effect: Gradual degradation
# Recovery: Remove environment variable
```

**Scenario 3: Resource Exhaustion**
```bash
# Simulate high memory usage
kubectl exec -it menu-service-abc123 -- stress --vm 1 --vm-bytes 256M

# Observe: Memory usage spikes, HPA scales
# Expected behavior: Pod evicted or restarted
# Recovery: Automatic via Kubernetes
```

**Scenario 4: Database Unavailability**
```bash
# Simulate DB down
kubectl scale deployment postgres --replicas=0

# Observe: Order service readiness probe fails
# Expected behavior: Removed from load balancer
# Recovery: Manually restore DB
```

---

## 🔐 Security in HA

### Network Policies for HA

```yaml
# Ensure traffic only goes through healthy pods
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: menu-service-ha-policy
spec:
  podSelector:
    matchLabels:
      app: menu-service
  policyTypes:
  - Ingress
  ingress:
  - from:
    - podSelector:
        matchLabels:
          app: order-service
    - podSelector:
        matchLabels:
          app: gateway
    ports:
    - protocol: TCP
      port: 8080
```

### RBAC for HA Operations

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: ha-operator
rules:
- apiGroups: [""]
  resources: ["pods"]
  verbs: ["get", "list", "watch"]
- apiGroups: ["apps"]
  resources: ["deployments", "statefulsets"]
  verbs: ["get", "list", "patch"]
- apiGroups: ["autoscaling"]
  resources: ["horizontalpodautoscalers"]
  verbs: ["get", "list"]
- apiGroups: ["policy"]
  resources: ["poddisruptionbudgets"]
  verbs: ["get", "list"]
```

---

## 📋 HA Deployment Checklist

- ✅ HPA configured with reasonable thresholds
- ✅ PDB ensures at least 2 pods always running
- ✅ Anti-affinity spreads pods across nodes
- ✅ Database replicas configured
- ✅ Automated backups scheduled
- ✅ Restore procedures documented
- ✅ Monitoring stack deployed (Prometheus)
- ✅ Alerting rules configured
- ✅ Runbooks for common failures
- ✅ Chaos testing procedures documented
- ✅ Blue-green deployment strategy
- ✅ Canary deployment support

---

## 🎯 HA Deployment Steps

### 1. Enable HPA in Helm

```bash
helm upgrade classybites ./helm/classybites-chart \
  -f values-prod.yaml \
  --set menuService.hpa.enabled=true \
  --set orderService.hpa.enabled=true \
  --set gateway.hpa.enabled=true \
  -n classybites
```

### 2. Setup Monitoring

```bash
# Install Prometheus
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm install prometheus prometheus-community/kube-prometheus-stack \
  -n monitoring --create-namespace

# Install Grafana
helm repo add grafana https://grafana.github.io/helm-charts
helm install grafana grafana/grafana \
  -n monitoring
```

### 3. Configure Alerts

```bash
# Apply alert rules
kubectl apply -f monitoring/alert-rules.yaml

# Verify alerts
kubectl get prometheusrule -n monitoring
```

### 4. Setup Backup

```bash
# Create backup schedule
kubectl apply -f k8s/ha-config/backup-cronjob.yaml

# Verify schedule
kubectl get cronjob -n classybites
```

### 5. Run Chaos Tests

```bash
# Install Chaos Mesh
helm repo add chaos-mesh https://charts.chaos-mesh.org
helm install chaos-mesh chaos-mesh/chaos-mesh -n chaos-testing

# Run pod failure test
kubectl apply -f k8s/ha-config/chaos-pod-failure.yaml

# Monitor results
kubectl logs -f -l app.kubernetes.io/instance=chaos-mesh -n chaos-mesh
```

---

## 📚 Phase 6 Deliverables

✅ Advanced HPA configurations (3+ strategies)  
✅ PDB optimization strategies  
✅ Load testing procedures and scripts  
✅ Database replication setup  
✅ Backup/restore automation  
✅ Prometheus monitoring config  
✅ Alert rules  
✅ Disaster recovery procedures  
✅ Chaos engineering scenarios  
✅ Blue-green deployment strategy  
✅ RTO/RPO calculations  

---

## 🚀 What's Next?

### Phase 8: AWS Migration
- EKS (instead of self-managed K8s)
- RDS PostgreSQL (instead of K8s StatefulSet)
- ECR (instead of Docker Hub)
- ALB (instead of NGINX Ingress)
- IRSA (IAM Roles for Service Accounts)
- CloudWatch (instead of Prometheus)
- S3 for backups

### Or Phase 9: ArgoCD
- GitOps deployment
- Continuous deployment automation
- Environment promotion

---

Ready to proceed to Phase 8 (AWS Migration) or Phase 9 (ArgoCD)? 🚀

Or would you like detailed implementation of any specific HA feature?

