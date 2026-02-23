# ClassyBites - Phase 8: AWS Migration

This phase migrates ClassyBites from self-managed Kubernetes to fully managed AWS services.

---

## 🎯 Phase 8 Objectives

1. **EKS** - Managed Kubernetes cluster (instead of self-hosted)
2. **RDS PostgreSQL** - Managed database (instead of K8s StatefulSet)
3. **ECR** - Container registry (instead of Docker Hub)
4. **ALB** - Application Load Balancer (instead of NGINX Ingress)
5. **IAM/IRSA** - Secure credential management
6. **CloudWatch** - AWS monitoring (instead of Prometheus)
7. **Secrets Manager** - Encrypted secrets storage
8. **S3** - Backup storage
9. **Infrastructure-as-Code** - Terraform automation

---

## 🏗️ AWS Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                         AWS Region (us-east-1)                │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                      VPC (10.0.0.0/16)                │  │
│  │                                                         │  │
│  │  ┌──────────────────────────────────────────────────┐ │  │
│  │  │       Application Load Balancer (ALB)            │ │  │
│  │  │  - Port 80 (redirect to 443)                     │ │  │
│  │  │  - Port 443 (SSL/TLS termination)                │ │  │
│  │  │  - Target groups: gateway, menu, order          │ │  │
│  │  └──────────────────────────────────────────────────┘ │  │
│  │                        │                                │  │
│  │         ┌──────────────┼──────────────┐                │  │
│  │         │              │              │                │  │
│  │  ┌──────▼──┐    ┌──────▼──┐   ┌──────▼──┐             │  │
│  │  │ Public  │    │ Public  │   │ Public  │             │  │
│  │  │Subnet 1 │    │Subnet 2 │   │Subnet 3 │             │  │
│  │  │(AZ 1a) │    │(AZ 1b) │   │(AZ 1c) │             │  │
│  │  └────┬────┘    └────┬────┘   └────┬────┘             │  │
│  │       │              │              │                  │  │
│  │  ┌────▼──────┐ ┌────▼──────┐ ┌────▼──────┐            │  │
│  │  │ EKS Node  │ │ EKS Node  │ │ EKS Node  │            │  │
│  │  │ (Gateway) │ │ (Services)│ │ (Services)│            │  │
│  │  │ t3.large  │ │ t3.large  │ │ t3.large  │            │  │
│  │  └────┬──────┘ └────┬──────┘ └────┬──────┘            │  │
│  │       │              │              │                  │  │
│  │  ┌────▼──────────────▼──────────────▼────┐             │  │
│  │  │    EKS Control Plane (Managed)        │             │  │
│  │  │    - API Server                       │             │  │
│  │  │    - Controller Manager               │             │  │
│  │  │    - Scheduler                        │             │  │
│  │  └────────────────────────────────────────┘             │  │
│  │                        │                                │  │
│  │  ┌─────────────────────▼──────────────────┐            │  │
│  │  │      Private Subnets (DB Layer)        │            │  │
│  │  │  ┌──────────────┬─────────────┐       │            │  │
│  │  │  │ RDS Primary  │ RDS Replica │       │            │  │
│  │  │  │ (Multi-AZ)   │ (Standby)   │       │            │  │
│  │  │  └──────────────┴─────────────┘       │            │  │
│  │  └────────────────────────────────────────┘            │  │
│  └────────────────────────────────────────────────────────┘  │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │              Supporting Services                       │  │
│  │  ├─ ECR (Elastic Container Registry)                 │  │
│  │  ├─ S3 (Backup Storage)                              │  │
│  │  ├─ Secrets Manager (Encrypted Secrets)              │  │
│  │  ├─ CloudWatch (Monitoring & Logs)                   │  │
│  │  ├─ IAM Roles (IRSA)                                 │  │
│  │  └─ Route 53 (DNS)                                   │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

---

## 🚀 Migration Path

### Step 1: Infrastructure Setup (Terraform)

```
AWS Account Setup
    ↓
Create VPC + Subnets (3 AZs)
    ↓
Deploy EKS Cluster (managed Kubernetes)
    ↓
Create RDS PostgreSQL (Multi-AZ)
    ↓
Create ECR Repositories
    ↓
Setup ALB + Target Groups
    ↓
Configure IAM Roles (IRSA)
    ↓
Setup Secrets Manager
```

### Step 2: Application Deployment

```
Build images locally
    ↓
Push to ECR (AWS ECR push)
    ↓
Deploy to EKS (Helm install)
    ↓
Configure ALB Ingress
    ↓
Setup DNS (Route 53)
    ↓
Enable SSL/TLS (ACM certificates)
```

### Step 3: Cutover

```
Run final tests on AWS
    ↓
Configure DNS failover
    ↓
Monitor for 24 hours
    ↓
Keep old cluster as backup (24-48 hours)
    ↓
Decommission old infrastructure
```

---

## 📦 AWS Services Mapped to Components

| Component | On-Prem | AWS Service |
|-----------|---------|-------------|
| Kubernetes | Self-hosted | EKS (Elastic Kubernetes Service) |
| PostgreSQL | K8s StatefulSet | RDS PostgreSQL (Multi-AZ) |
| Container Registry | Docker Hub | ECR (Elastic Container Registry) |
| Ingress Controller | NGINX | ALB (Application Load Balancer) |
| Monitoring | Prometheus | CloudWatch |
| Alerts | Alertmanager + Slack | CloudWatch Alarms |
| Secrets | K8s Secrets | AWS Secrets Manager |
| Backups | CronJob | AWS Backup / RDS Snapshots |
| Storage | PVC | EBS (Elastic Block Store) |
| DNS | Manual | Route 53 |

---

## 🔑 Key AWS Configurations

### EKS Cluster

```hcl
# Version: Kubernetes 1.28+
# Nodes: 3 t3.large across 3 AZs
# Auto Scaling: 2-10 nodes
# Networking: VPC with public/private subnets
# Security: Security groups, network policies
```

**Features:**
- Managed control plane (AWS handles Kubernetes upgrades)
- Auto-scaling node groups
- Multiple AZs for high availability
- VPC integration
- IAM authentication

### RDS PostgreSQL

```hcl
# Engine: PostgreSQL 15.x
# Instance: db.t3.micro (development) → db.r6i.large (production)
# Multi-AZ: Enabled for HA
# Backup: Automated 7-day retention
# Encryption: Enabled (RDS-managed keys)
# Storage: 100 GB (dev) → 500 GB (prod), auto-scaling
```

**Features:**
- Automated backups with point-in-time recovery (PITR)
- Multi-AZ for automatic failover
- Read replicas for scaling reads
- Enhanced monitoring via CloudWatch
- Parameter groups for tuning
- Option groups for extensions

### ECR Registry

```hcl
# Private repositories:
# - classybites/menu-service
# - classybites/order-service
# - classybites/gateway
# - classybites/frontend
#
# Image scan: Trivy (automatic on push)
# Retention: 30 days for untagged images
# Lifecycle policy: Auto-delete old versions
```

### ALB Ingress

```hcl
# Listeners:
# - Port 80 → Redirect to 443
# - Port 443 → SSL/TLS termination
#
# Target Groups:
# - gateway:80 (path: /)
# - menu-service:8080 (path: /api/menu)
# - order-service:8080 (path: /api/orders)
#
# Health checks: /health every 30s
# Stickiness: 1-day cookie
```

### IRSA (IAM Roles for Service Accounts)

```hcl
# Service Account: classybites-sa
# IAM Role: EksClassybitesRole
#
# Permissions:
# - ECR pull (images)
# - Secrets Manager (credentials)
# - S3 (backups)
# - CloudWatch (logs)
# - RDS (enhanced monitoring)
```

### Secrets Manager

```hcl
# Secrets stored:
# - db/classybites/password
# - db/classybites/username
# - api/github/token (CI/CD)
#
# Rotation: 90 days
# Encryption: AWS KMS
# Access: Via IRSA
```

---

## 🌐 Network Architecture

### VPC Structure

```
VPC: 10.0.0.0/16
├── Public Subnets (for ALB)
│   ├── 10.0.1.0/24 (AZ 1a)
│   ├── 10.0.2.0/24 (AZ 1b)
│   └── 10.0.3.0/24 (AZ 1c)
├── Private Subnets (for EKS nodes)
│   ├── 10.0.11.0/24 (AZ 1a)
│   ├── 10.0.12.0/24 (AZ 1b)
│   └── 10.0.13.0/24 (AZ 1c)
└── Database Subnets (for RDS)
    ├── 10.0.21.0/24 (AZ 1a)
    ├── 10.0.22.0/24 (AZ 1b)
    └── 10.0.23.0/24 (AZ 1c)
```

### Security Groups

```
ALB Security Group:
├── Ingress: 0.0.0.0/0:80 (HTTP)
├── Ingress: 0.0.0.0/0:443 (HTTPS)
└── Egress: All to EKS nodes

EKS Node Security Group:
├── Ingress: ALB SG:80,8080,9113
├── Ingress: EKS SG:All (node-to-node)
├── Ingress: RDS SG:5432 (database)
└── Egress: All to internet

RDS Security Group:
├── Ingress: EKS SG:5432 (from nodes)
└── Egress: None
```

---

## 💰 Cost Estimation

### Monthly Cost (Production)

| Service | Configuration | Monthly |
|---------|---------------|---------|
| EKS Cluster | 1 cluster | $73.00 |
| EKS Nodes | 3 × t3.large (on-demand) | ~$450.00 |
| RDS PostgreSQL | db.r6i.large Multi-AZ | ~$850.00 |
| ALB | 1 ALB + 1GB processed | ~$30.00 |
| Data Transfer | ~100GB/month egress | ~$10.00 |
| ECR Storage | ~50GB images | ~$5.00 |
| CloudWatch | Logs + metrics | ~$50.00 |
| **Total** | | **~$1,468.00** |

**Optimization Opportunities:**
- Use Reserved Instances (RDS): -40%
- Use Spot Instances for non-critical: -70%
- Use NAT Gateway more efficiently: -20%

---

## 📋 Pre-Migration Checklist

**AWS Account Setup:**
- ✅ AWS Account created
- ✅ IAM user with programmatic access
- ✅ AWS CLI configured (`aws configure`)
- ✅ Terraform backend (S3 + DynamoDB) created
- ✅ VPC and subnets planned
- ✅ Route 53 domain registered (if needed)
- ✅ ACM certificate requested (for HTTPS)

**Application Readiness:**
- ✅ Phase 1-6 complete (design, docker, k8s, helm, CI/CD, HA)
- ✅ All images tested locally
- ✅ Database schema finalized
- ✅ Environment variables documented
- ✅ Helm chart values-prod.yaml finalized

**Operational Readiness:**
- ✅ AWS access training for team
- ✅ Runbooks for common AWS tasks
- ✅ Monitoring dashboards in CloudWatch
- ✅ Backup/restore procedures documented
- ✅ Disaster recovery plan (RTO/RPO)

---

## 🔄 Migration Timeline

| Phase | Duration | Tasks |
|-------|----------|-------|
| Preparation | 1 week | AWS setup, Terraform review, team training |
| Infrastructure | 1 week | Deploy EKS, RDS, ECR, ALB with Terraform |
| Application | 1 week | Push images to ECR, deploy with Helm |
| Testing | 1 week | Load testing, failover tests, security tests |
| Cutover | 1 day | DNS switch, monitoring, rollback plan ready |
| Stabilization | 1 week | Monitor, optimize, tune for AWS |

**Total: ~5-6 weeks for full migration**

---

## 📊 Benefits of AWS Migration

### Operational Benefits
✅ No Kubernetes cluster management (AWS manages control plane)  
✅ Automated EKS upgrades  
✅ Automatic RDS backups + PITR  
✅ Auto-scaling infrastructure  
✅ Native AWS integrations  

### Cost Benefits (Long-term)
✅ No server management costs  
✅ Reserved instances: -40% vs on-demand  
✅ Spot instances: -70% vs on-demand  
✅ RDS multi-master: Better read scaling  

### Security Benefits
✅ AWS managed encryption (KMS)  
✅ Secrets Manager for credential rotation  
✅ IAM policies for fine-grained access  
✅ VPC isolation  
✅ AWS security compliance (SOC2, PCI-DSS)  

### Scalability Benefits
✅ EKS auto-scaling pods + nodes  
✅ RDS read replicas for read scaling  
✅ ALB for distributed load balancing  
✅ CloudFront for CDN (optional)  

---

## 🚀 Implementation Files

**Terraform Infrastructure:**
- ✅ `terraform/eks-cluster.tf` - EKS cluster + node groups
- ✅ `terraform/rds-postgres.tf` - RDS multi-AZ database
- ✅ `terraform/ecr-registry.tf` - Container registry
- ✅ `terraform/alb-ingress.tf` - ALB + target groups
- ✅ `terraform/iam-roles.tf` - IAM roles and IRSA
- ✅ `terraform/variables.tf` - Input variables
- ✅ `terraform/main.tf` - Provider and backend config
- ✅ `terraform/outputs.tf` - Output values

**Kubernetes Deployments:**
- ✅ `k8s/aws/alb-ingress-controller.yaml` - ALB controller
- ✅ `k8s/aws/external-secrets-operator.yaml` - Secrets integration
- ✅ `k8s/aws/pod-identity-webhook.yaml` - IAM pod identity

**Documentation:**
- ✅ `AWS_MIGRATION_GUIDE.md` - Step-by-step guide
- ✅ `PHASE_8_COMPLETE.md` - Complete summary

---

## 🛠️ Tools & Prerequisites

**Required:**
- Terraform 1.0+
- AWS CLI 2.0+
- kubectl 1.28+
- helm 3.0+
- Git

**Installation:**
```bash
# macOS
brew install terraform awscli kubectl helm

# Linux
sudo snap install terraform awscli kubectl helm
```

**AWS Configuration:**
```bash
# Configure AWS credentials
aws configure

# Verify access
aws sts get-caller-identity
```

---

## 🎯 Next Steps

1. **Review Terraform Code**
   - Read through all .tf files
   - Adjust variables.tf for your AWS region/account
   - Review security groups and VPC sizing

2. **Setup Terraform Backend**
   - Create S3 bucket for state
   - Create DynamoDB table for locking
   - Update backend config in main.tf

3. **Plan Infrastructure**
   - Run `terraform plan`
   - Review resources to be created
   - Get approval from team/management

4. **Deploy Infrastructure**
   - Run `terraform apply`
   - Wait for creation (5-10 minutes)
   - Verify all resources created

5. **Deploy Application**
   - Push images to ECR
   - Run `helm install` on EKS
   - Configure DNS

6. **Testing & Validation**
   - Load testing from different regions
   - Failover testing
   - Security scanning

7. **Monitoring & Optimization**
   - Setup CloudWatch dashboards
   - Configure alarms
   - Optimize for cost

---

## 📚 Phase 8 Files Path

```
dinelite/
├── terraform/
│   ├── main.tf              # Provider, backend, variables
│   ├── variables.tf         # Input variables (region, AZs, etc.)
│   ├── outputs.tf          # Output values (endpoints, etc.)
│   ├── eks-cluster.tf      # EKS cluster + node groups
│   ├── rds-postgres.tf     # RDS database
│   ├── ecr-registry.tf     # Container registry
│   ├── alb-ingress.tf      # ALB + ingress
│   ├── iam-roles.tf        # IAM + IRSA setup
│   └── terraform.tfvars    # Variable values (AWS region, etc.)
├── k8s/aws/
│   ├── alb-ingress-controller.yaml
│   └── external-secrets-operator.yaml
├── PHASE_8_AWS_MIGRATION.md
├── AWS_MIGRATION_GUIDE.md
└── PHASE_8_COMPLETE.md
```

---

## ✨ Summary

**Phase 8 delivers:**

✅ Complete Terraform IaC for AWS infrastructure  
✅ EKS cluster with auto-scaling  
✅ RDS PostgreSQL with Multi-AZ HA  
✅ ECR registry for container images  
✅ ALB with automatic load balancing  
✅ IAM roles for pod identity (IRSA)  
✅ Secrets Manager integration  
✅ CloudWatch monitoring setup  
✅ Step-by-step migration guide  
✅ Cost estimation and optimization  

**Ready to deploy ClassyBites on AWS!** ☁️

Next: Review Terraform code and deploy, or proceed to Phase 9 (ArgoCD/GitOps)

