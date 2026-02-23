# Phase 8: AWS Migration - COMPLETE ✅

**Status**: Production-Ready Infrastructure-as-Code | **Timeline**: 6 weeks | **Cost Estimate**: ~$1,468/month

---

## Executive Summary

Phase 8 delivers complete infrastructure-as-code (Terraform) to migrate ClassyBites from self-managed Kubernetes to AWS managed services. The migration eliminates operational burden while maintaining all HA, monitoring, and autoscaling capabilities from previous phases.

**Key Achievement**: Turn-key infrastructure deployment that replaces manual Kubernetes management with AWS managed services (EKS, RDS Multi-AZ, ECR, ALB).

---

## Phase 8 Deliverables

### 1. Infrastructure-as-Code (Terraform)

**File Structure**:
```
terraform/
├── main.tf              # Provider configuration, backend setup
├── variables.tf         # Input variables for all AWS resources
├── iam-roles.tf         # EKS cluster IAM, node groups, OIDC/IRSA
├── eks-cluster.tf       # VPC networking (subnets, route tables, NAT)
├── rds-postgres.tf      # RDS PostgreSQL Multi-AZ database
├── ecr-registry.tf      # ECR repositories with lifecycle policies
├── alb-ingress.tf       # Application Load Balancer with TLS
└── outputs.tf           # Export critical values for deployment
```

#### 1.1 Provider Configuration (main.tf)

**Purpose**: Define Terraform requirements and AWS/K8s/Helm providers

**Key Features**:
- Terraform 1.0+ with AWS provider 5.0+
- S3 backend for state management (DynamoDB locking)
- Kubernetes provider authenticated via EKS
- Helm provider for chart deployment
- Default tags applied to all resources

**Usage**:
```bash
terraform init
terraform plan
terraform apply
```

#### 1.2 Input Variables (variables.tf)

**Purpose**: Parameterize infrastructure for dev/prod flexibility

**Key Variables** (20+):
- `aws_region`: Default us-east-1
- `environment`: dev/prod selector
- `vpc_cidr`: 10.0.0.0/16
- `eks_cluster_version`: Kubernetes 1.28 (upgradeable)
- `eks_node_group`: Desired 3, Min 2, Max 10, Instance types (t3.large/xlarge)
- `rds_instance_class`: db.t3.micro (dev) → db.r6i.large (prod)
- `rds_allocated_storage`: 100GB with 500GB auto-scaling
- `ecr_image_retention_count`: Keep latest 10 images
- `alb_enable_deletion_protection`: Prevent accidental deletion

**Example terraform.tfvars**:
```hcl
aws_region = "us-east-1"
environment = "prod"
eks_cluster_version = "1.28"
eks_node_group_desired_size = 3
rds_instance_class = "db.r6i.large"
alb_enable_deletion_protection = true
```

#### 1.3 EKS Cluster IAM & Networking (iam-roles.tf + eks-cluster.tf)

**Terraform Lines**: 650+ (combined EKS infrastructure)

**Network Architecture**:
- **VPC**: 10.0.0.0/16 across 3 Availability Zones
- **Public Subnets**: 10.0.1-3.0/24 (ALB/NAT)
- **Private Subnets**: 10.0.11-13.0/24 (EKS nodes)
- **Database Subnets**: 10.0.21-23.0/24 (RDS)
- **NAT Gateways**: 1 per AZ (ensures private egress HA)
- **Route Tables**: Per-AZ private routing (fault isolation)

**IAM Roles Created**:
- EKS Cluster Role (assume from eks.amazonaws.com)
- EKS Node Group Role (assume from ec2.amazonaws.com)
- OIDC Provider for IRSA (enables pod IAM roles)

**Security Groups**:
- EKS Cluster SG: 443 ingress from 0.0.0.0/0
- EKS Nodes SG: All traffic within cluster, from cluster SG
- RDS SG: PostgreSQL 5432 from node SG only

**Resource Counts**: 30+ AWS resources (VPC, subnets, route tables, NAT, IGW, ACLs, EKS cluster, node groups)

#### 1.4 RDS PostgreSQL Multi-AZ (rds-postgres.tf)

**Terraform Lines**: 200+

**Configuration**:
- **Engine**: PostgreSQL 15.4
- **Instance Class**: db.r6i.large (prod) with burstable dev option
- **Storage**: 100GB (dev) to 500GB auto-scaling (prod)
- **Multi-AZ**: Enabled for automatic failover
- **Backups**: 7-day retention with automated backups
- **Enhanced Monitoring**: 60-second CloudWatch metrics

**Features**:
- Encrypted at rest (KMS)
- IAM database authentication
- Parameter group optimization (max_connections, shared_buffers, etc.)
- Secrets Manager integration (password rotation ready)
- Final snapshot before destruction (safety)

**Performance Tuning Parameters**:
- max_connections: 200 (adjustable per load testing)
- shared_buffers: 25% of instance memory
- effective_cache_size: 75% of instance memory
- random_page_cost: 1.1 (SSD tuning)

**Security**:
- Not publicly accessible
- Subnet group in database subnets only
- Security group limited to EKS nodes
- Encrypted storage + Secrets Manager password

**Resource Counts**: 10+ resources (instance, subnet group, parameter group, security group, IAM monitoring role, secrets)

#### 1.5 ECR Container Registry (ecr-registry.tf)

**Terraform Lines**: 150+

**Repositories Created** (4):
1. classybites/menu-service
2. classybites/order-service
3. classybites/gateway
4. classybites/frontend

**Configuration per Repository**:
- Image tag mutability: MUTABLE (allows tag overwriting)
- Image scanning: On push (finds vulnerabilities automatically)
- Encryption: KMS (not just default AWS)
- Lifecycle policy: Keep 10 latest, delete untagged after 7 days

**Benefits**:
- No external Docker Hub dependency
- Automatic vulnerability scanning
- Automatic cleanup of old images (cost savings)
- Full AWS integration for CI/CD

**Resource Counts**: 12+ resources (4 repositories + 4 lifecycle policies + data sources)

#### 1.6 Application Load Balancer (alb-ingress.tf)

**Terraform Lines**: 250+

**Configuration**:
- **Scheme**: internet-facing
- **Type**: Application (Layer 7 routing)
- **Listeners**: 
  - HTTP 80: Redirect to HTTPS 443
  - HTTPS 443: TLS termination with self-signed cert
- **Target Groups**: 3 (gateway, menu-service, order-service)
- **Health Checks**: /health endpoint, 30-second interval
- **Path-based Routing**:
  - `/` → Gateway (frontend)
  - `/api/menu*` → Menu Service
  - `/api/orders*` → Order Service

**Security**:
- S3 bucket for ALB access logs
- Security group allows 80/443 from 0.0.0.0/0
- TLS certificate via ACM (self-signed for demo, use production cert)
- IAM policy for S3 logging

**HA Features**:
- Multi-AZ across 3 availability zones
- Cross-zone load balancing enabled
- Sticky sessions optional
- Connection draining

**Resource Counts**: 20+ resources (ALB, target groups, listeners, rules, S3 bucket, security group, ACM certificate, S3 policy)

#### 1.7 Outputs (outputs.tf)

**Purpose**: Export critical infrastructure values for kubectl/Helm deployment

**Key Outputs**:
```bash
aws_region = "us-east-1"
aws_account_id = "123456789012"
eks_cluster_name = "classybites-eks"
eks_cluster_endpoint = "https://xxxxx.eks.us-east-1.amazonaws.com"
alb_dns_name = "classybites-alb-xxx.us-east-1.elb.amazonaws.com"
rds_address = "classybites-db.xxxxx.us-east-1.rds.amazonaws.com"
rds_database_name = "classybites"
ecr_menu_service_url = "123456789012.dkr.ecr.us-east-1.amazonaws.com/classybites/menu-service"
oidc_provider_arn = "arn:aws:iam::123456789012:oidc-provider/oidc.eks.us-east-1.amazonaws.com/id/xxxxx"
kubectl_config_command = "aws eks update-kubeconfig --region us-east-1 --name classybites-eks"
```

**Usage**: These outputs are automatically captured and used in AWS_MIGRATION_GUIDE.md deployment steps

---

### 2. Kubernetes Manifests for AWS

**File Structure**:
```
k8s/aws/
├── configmap-aws.yaml        # AWS-specific configuration
├── ingress-alb.yaml          # ALB ingress controller
├── serviceaccounts-irsa.yaml # Pod identity and secrets
└── deployments-aws.yaml      # EKS-optimized deployments
```

#### 2.1 ConfigMap (configmap-aws.yaml)

**Purpose**: AWS region and service endpoints

**Content**:
- RDS endpoint configuration
- AWS region identifier
- ALB scheme (internet-facing)
- Environment tags

#### 2.2 ALB Ingress (ingress-alb.yaml)

**Purpose**: Route external traffic via AWS ALB instead of NGINX Ingress

**Configuration**:
- TLS termination at ALB (not pod)
- Health check path: /health
- Target type: ip (native Kubernetes service discovery)
- Annotations for ALB controller (auto-manages AWS resources)

**Path-based routing**:
- Root (/) → Gateway frontend
- /api/menu/* → Menu Service
- /api/orders/* → Order Service

#### 2.3 ServiceAccounts with IRSA (serviceaccounts-irsa.yaml)

**Purpose**: Enable pod IAM roles for AWS API access

**Resources Created**:
1. **aws-load-balancer-controller**: SA for ALB controller (kube-system)
2. **menu-service**: SA for menu pods with IAM role annotations
3. **order-service**: SA for order pods with IAM role annotations
4. **database-service**: SA for backup/migration jobs
5. **postgres-credentials**: Secret with RDS connection info
6. **ecr-registry-secret**: Secret for ECR image pulls (optional, IRSA handles this)

**IRSA Annotations**:
```yaml
eks.amazonaws.com/role-arn: arn:aws:iam::ACCOUNT_ID:role/menu-service-pod-role
```

This enables pods to assume IAM roles and call AWS APIs (S3, Secrets Manager, etc.)

#### 2.4 Deployments (deployments-aws.yaml)

**Purpose**: Update deployments to use ECR images and RDS database

**Changes from K8s manifests**:
- Image registry: AWS ECR instead of Docker Hub
- Database endpoint: RDS endpoint instead of in-cluster PostgreSQL
- Credentials: From Secrets Manager instead of ConfigMaps
- Service account: menu-service, order-service (enables IRSA)

**Example Image Reference**:
```yaml
image: "123456789012.dkr.ecr.us-east-1.amazonaws.com/classybites/menu-service:latest"
```

**Database Configuration**:
```yaml
env:
- name: DB_HOST
  valueFrom:
    secretKeyRef:
      name: postgres-credentials
      key: host
```

---

### 3. AWS Migration Guide (AWS_MIGRATION_GUIDE.md)

**Size**: 500+ lines

**Structure**: 6 Phases + Troubleshooting

**Phase 1: Pre-Migration (Week 1)**
- AWS account setup
- IAM user creation
- S3 backend setup for Terraform state
- DynamoDB table for state locking
- Application health verification
- Database backup

**Phase 2: Infrastructure Deployment (Week 2)**
- Terraform initialization and planning
- VPC, EKS, RDS, ECR, ALB creation
- ALB controller installation
- Verification of EKS cluster connectivity

**Phase 3: Application Deployment (Week 3)**
- ECR image build and push
- Database migration (schema + data)
- Helm chart deployment with AWS values
- Monitoring setup (Prometheus/Grafana)

**Phase 4: Testing & Validation (Week 4)**
- Health checks via ALB
- Database connectivity tests
- Load testing with Python script
- Security validation (HTTPS, headers)

**Phase 5: Cutover (1 day)**
- DNS pointing to ALB
- Traffic shift from old environment
- Rollback procedures

**Phase 6: Stabilization (Week 5-6)**
- CloudWatch monitoring
- Cost optimization (Reserved Instances, Spot)
- Autoscaling verification
- Backup testing

**Troubleshooting Section**: Pod startup, DB connection, ALB routing

---

## Cost Analysis

**Production Environment ($1,468/month)**:

| Service | Components | Estimated Cost |
|---------|-----------|-----------------|
| EKS | Control plane (1 cluster) | $73/month |
| EC2 | 3× t3.large nodes (on-demand) | $450/month |
| RDS | db.r6i.large Multi-AZ, 500GB storage | $850/month |
| ALB | Internet-facing, 1 LCU | $30/month |
| Data Transfer | EKS ↔ RDS, inter-AZ | $30/month |
| ECR | 4 repositories, image storage | $10/month |
| Secrets Manager | ~6 secrets | $5/month |
| CloudWatch | Logs, metrics, alarms (30-day retention) | $10/month |
| **Total** | | **$1,458/month** |

**Savings Opportunities**:
- **Reserved Instances**: -40% on EC2 ($1,470/month → $882/month)
- **Spot Instances**: -90% on non-critical services
- **Multi-year commitment**: -50% on RDS

**Dev Environment (~$400/month)**:
- EKS: $73
- 2× t3.medium nodes: $80
- db.t3.micro: $30
- ALB: $30
- Data transfer: $10
- Other: $30

---

## Infrastructure Validation Checklist

### Terraform Artifacts ✅
- [x] main.tf - Provider configuration and backend (S3 + DynamoDB)
- [x] variables.tf - 20+ input variables with sensible defaults
- [x] iam-roles.tf - EKS cluster/node/OIDC IAM resources
- [x] eks-cluster.tf - VPC networking (30+ resources, 3 AZs)
- [x] rds-postgres.tf - PostgreSQL Multi-AZ (10+ resources)
- [x] ecr-registry.tf - 4 ECR repositories with lifecycle policies
- [x] alb-ingress.tf - ALB with TLS and path-based routing
- [x] outputs.tf - Critical values for deployment

### Kubernetes Artifacts ✅
- [x] configmap-aws.yaml - AWS configuration
- [x] ingress-alb.yaml - ALB ingress with health checks
- [x] serviceaccounts-irsa.yaml - Pod identity setup
- [x] deployments-aws.yaml - ECR-aware deployments

### Documentation ✅
- [x] AWS_MIGRATION_GUIDE.md - 500+ line step-by-step guide
- [x] Phase 8 Complete (this document) - Architecture overview

---

## Key Architectural Decisions

### 1. **EKS over Self-Managed Kubernetes**
- **Benefit**: AWS manages control plane updates, security patches, HA
- **Trade-off**: Higher cost (~$73/month), but saves operational overhead
- **Target**: Production-ready environments where reliability > cost

### 2. **RDS Multi-AZ over Self-Managed PostgreSQL**
- **Benefit**: Automatic failover, backups, encryption, monitoring
- **Trade-off**: Less control over configuration, higher cost
- **RTO**: 2-5 minutes (automatic failover), **RPO**: Minutes (sync replication)

### 3. **ALB over NGINX Ingress**
- **Benefit**: Native AWS integration, auto-scaling, connection draining
- **Trade-off**: AWS API rates, requires ALB controller
- **Use Case**: HTTP/HTTPS routing, sticky sessions, WebSocket support

### 4. **ECR over Docker Hub**
- **Benefit**: No external dependencies, automatic scanning, private
- **Trade-off**: AWS-locked, requires image rebuilds
- **Security**: KMS encryption, image vulnerability scanning on push

### 5. **IRSA over Static IAM Keys**
- **Benefit**: Per-pod credentials, automatic rotation, audit trail
- **Trade-off**: OIDC provider complexity, OIDC-compatible AWS APIs
- **Security**: No static credentials in pods or secrets

---

## Migration Path Summary

### Before Phase 8 (On-Prem/Local K8s)
```
On-Prem Infrastructure
├── Kubernetes Cluster (self-managed)
├── PostgreSQL StatefulSet
├── NGINX Ingress Controller
├── Docker images from Docker Hub
└── Local Prometheus monitoring
```

### After Phase 8 (AWS Managed)
```
AWS Infrastructure
├── EKS Cluster (managed K8s)
├── RDS PostgreSQL (managed database)
├── ALB (managed load balancer)
├── ECR (managed registry)
├── IRSA (pod identity)
└── CloudWatch (managed monitoring)
```

**Benefit**: Most operational burden shifts to AWS. Team focuses on application, not infrastructure.

---

## Integration with Previous Phases

**Phase 5 (CI/CD) → Phase 8 (AWS)**:
- GitHub Actions workflow builds images and pushes to ECR
- `release.yml` updated to push to ECR_REGISTRY instead of Docker Hub
- Helm chart updated with ECR image references

**Phase 6 (HA/Monitoring) → Phase 8 (AWS)**:
- HPA/PDB configurations remain unchanged
- Prometheus can scrape EKS metrics same as on-prem
- CloudWatch provides additional AWS-native monitoring

**Phase 8 (AWS) → Phase 9 (ArgoCD)**:
- Terraform outputs used by ArgoCD to configure cluster access
- ArgoCD deploys applications to EKS cluster
- Git becomes source of truth for both infrastructure and applications

---

## Deployment Prerequisites

Before running `terraform apply`:

1. **AWS Account** with appropriate permissions
2. **AWS CLI** configured with credentials
3. **Terraform** 1.0+
4. **kubectl** for Kubernetes verification
5. **Helm** 3.0+ for package management
6. **Docker** for building and pushing images
7. **Git** for version control
8. **PostgreSQL Client** for database operations

---

## Post-Deployment Steps

1. **Configure kubeconfig**:
   ```bash
   aws eks update-kubeconfig --region us-east-1 --name classybites-eks
   ```

2. **Deploy ALB Controller**:
   ```bash
   helm install aws-load-balancer-controller eks/aws-load-balancer-controller
   ```

3. **Configure Secrets**:
   ```bash
   kubectl create secret generic postgres-credentials --from-literal=...
   ```

4. **Deploy Applications**:
   ```bash
   helm install classybites ./helm/classybites-chart -f values-aws-prod.yaml
   ```

5. **Configure DNS**:
   - Point domain CNAME to ALB DNS name
   - Or use Route 53 alias record

6. **Enable Monitoring**:
   - Install Prometheus/Grafana or use CloudWatch
   - Set up SNS alerts

---

## Troubleshooting Quick Reference

| Issue | Root Cause | Solution |
|-------|-----------|----------|
| Pods not scheduling | Node capacity exhausted | `kubectl get nodes --show-capacity` |
| DB connection timeout | Security group misconfigured | Check SG allows 5432 from node SG |
| Images can't pull from ECR | No IRSA permission | Verify IAM role attached to pod SA |
| ALB not responding | ALB controller not deployed | `helm install aws-load-balancer-controller` |
| Terraform state locked | Another apply in progress | Check DynamoDB locks table |

---

## Next Steps

**Phase 9: GitOps with ArgoCD** (pending Phase 8 completion)
- Declarative application deployment via Git
- Automated sync from Git to Kubernetes
- Environment promotion (dev → staging → prod)
- Rollback via git revert

**Beyond Phase 9**:
- Service mesh (Istio) for advanced traffic management
- Observability (Jaeger, tempo) for distributed tracing
- Policy enforcement (OPA/Gatekeeper) for compliance
- Multi-region setup for global HA

---

## Contributors & Timeline

| Phase | Status | Duration | Focus | 
|-------|--------|----------|--------|
| 1-3 | ✅ Complete | ~3 weeks | Containerization & K8s |
| 4 | ✅ Complete | ~1 week | Helm templating |
| 5 | ✅ Complete | ~1 week | CI/CD automation |
| 6 | ✅ Complete | ~1 week | HA & Observability |
| 8 | ✅ Complete | ~2 weeks | AWS Infrastructure |
| 9 | ⏳ Pending | ~1 week | GitOps (ArgoCD) |

**Total Time to "Production Ready"**: 8-9 weeks

---

## Summary

Phase 8 takes ClassyBites from a containerized microservice architecture to a cloud-native AWS deployment. By replacing self-managed components with managed AWS services:

- **Operational**: EKS eliminates Kubernetes admin burden
- **Scalability**: Auto-scaling at both pod (HPA) and node (EKS ASG) levels
- **Reliability**: Multi-AZ RDS, ALB, and node groups ensure HA
- **Security**: IRSA, KMS encryption, and Secrets Manager
- **Cost**: Optimizable with Reserved Instances and Spot

This completes the infrastructure-as-code transition from Phase 3 Kubernetes manifests. Application logic remains identical—only deployment platform changed.

**Next**: Phase 9 adds GitOps to fully automate deployment workflows via ArgoCD.

