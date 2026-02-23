# AWS Migration Guide for ClassyBites

## Overview

This guide provides step-by-step instructions to migrate ClassyBites from a self-managed Kubernetes cluster to AWS using Amazon EKS, RDS, ECR, and ALB.

**Timeline**: 5-6 weeks (1 week preparation, 1 week infrastructure setup, 1 week application deployment, 1 week testing, 1 day cutover, 1 week stabilization)

**Estimated Cost**: ~$1,468/month for production environment

---

## Phase 1: Pre-Migration (Week 1)

### 1.1 AWS Account Setup

```bash
# Create AWS account or use existing one
# Create IAM user for Terraform automation
aws iam create-user --user-name classybites-terraform

# Attach policies needed for Terraform
aws iam attach-user-policy --user-name classybites-terraform \
  --policy-arn arn:aws:iam::aws:policy/AdministratorAccess

# Create access keys
aws iam create-access-key --user-name classybites-terraform

# Export credentials
export AWS_ACCESS_KEY_ID=AKIA...
export AWS_SECRET_ACCESS_KEY=...
export AWS_REGION=us-east-1
```

### 1.2 S3 Backend Setup

```bash
# Create S3 bucket for Terraform state
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
aws s3api create-bucket \
  --bucket classybites-terraform-state-${ACCOUNT_ID} \
  --region us-east-1

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket classybites-terraform-state-${ACCOUNT_ID} \
  --versioning-configuration Status=Enabled

# Enable encryption
aws s3api put-bucket-encryption \
  --bucket classybites-terraform-state-${ACCOUNT_ID} \
  --server-side-encryption-configuration '{
    "Rules": [{
      "ApplyServerSideEncryptionByDefault": {
        "SSEAlgorithm": "AES256"
      }
    }]
  }'

# Create DynamoDB table for state locking
aws dynamodb create-table \
  --table-name terraform-locks \
  --attribute-definitions AttributeName=LockID,AttributeType=S \
  --key-schema AttributeName=LockID,KeyType=HASH \
  --billing-mode PAY_PER_REQUEST
```

### 1.3 Application Readiness Check

```bash
# Verify current application health
kubectl cluster-info
kubectl get nodes
kubectl get pods --all-namespaces

# Verify database connectivity
kubectl exec -it menu-service-POD -- curl http://localhost:8080/health
kubectl exec -it order-service-POD -- curl http://localhost:8080/health

# Dump current database schema
pg_dump -h <current-db-host> -U postgres -d classybites > classybites_schema.sql
pg_dump -h <current-db-host> -U postgres -d classybites --data-only > classybites_data.sql

# Verify application version tags
docker images | grep classybites
```

### 1.4 Domain and DNS Planning

```bash
# Prepare domain configuration
# Option 1: Use Route 53
aws route53 create-hosted-zone --name api.classybites.example.com

# Option 2: Use existing domain registrar
# Get ALB endpoint and create CNAME record after infrastructure deployment
```

---

## Phase 2: Infrastructure Deployment (Week 2)

### 2.1 Terraform Setup

```bash
# Clone or navigate to terraform directory
cd terraform/

# Update terraform/main.tf backend configuration
cat > terraform/main.tf << 'EOF'
terraform {
  backend "s3" {
    bucket         = "classybites-terraform-state-<ACCOUNT_ID>"
    key            = "prod/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "terraform-locks"
    encrypt        = true
  }
}
EOF

# Initialize Terraform
terraform init

# Update variables
cat > terraform.tfvars << 'EOF'
aws_region = "us-east-1"
environment = "prod"
project_name = "classybites"
vpc_cidr = "10.0.0.0/16"
availability_zones_count = 3

eks_cluster_version = "1.28"
eks_node_group_desired_size = 3
eks_node_group_min_size = 2
eks_node_group_max_size = 10
eks_node_instance_types = ["t3.large", "t3.xlarge"]

rds_instance_class = "db.r6i.large"
rds_allocated_storage = 100
rds_max_allocated_storage = 500
rds_backup_retention_days = 7
rds_multi_az = true
rds_monitoring_interval = 60

ecr_image_retention_count = 10
ecr_image_scan_on_push = true

alb_enable_deletion_protection = true
alb_enable_logging = true

tags = {
  Project    = "ClassyBites"
  Environment = "Production"
  ManagedBy   = "Terraform"
}
EOF
```

### 2.2 Review and Deploy Infrastructure

```bash
# Validate Terraform configuration
terraform fmt -recursive
terraform validate

# Plan infrastructure deployment
terraform plan -out=tfplan

# Review the plan output and verify:
# - VPC: 10.0.0.0/16 with 3 AZs
# - EKS: 1.28 with 3 nodes
# - RDS: Multi-AZ PostgreSQL 15
# - ECR: 4 repositories
# - ALB: Internet-facing with HTTPS

# Apply infrastructure
# This takes approximately 20-30 minutes
terraform apply tfplan

# Save outputs for next steps
terraform output -json > terraform_outputs.json
```

### 2.3 Verify EKS Cluster

```bash
# Update kubeconfig
aws eks update-kubeconfig --region us-east-1 --name classybites-eks

# Verify cluster connectivity
kubectl cluster-info
kubectl get nodes
kubectl get pods --all-namespaces

# Verify node capacity
kubectl top nodes
kubectl describe nodes
```

### 2.4 Install AWS Load Balancer Controller

```bash
# Add AWS Load Balancer Controller Helm repository
helm repo add eks https://aws.github.io/eks-charts
helm repo update

# Create IRSA for ALB Controller
# This is partially automated by Terraform, manual verification:
kubectl get sa -n kube-system aws-load-balancer-controller

# Install ALB Ingress Controller
helm install aws-load-balancer-controller eks/aws-load-balancer-controller \
  -n kube-system \
  --set clusterName=classybites-eks \
  --set serviceAccount.create=false \
  --set serviceAccount.name=aws-load-balancer-controller

# Verify deployment
kubectl get deployment -n kube-system aws-load-balancer-controller
kubectl logs -n kube-system -l app.kubernetes.io/name=aws-load-balancer-controller
```

---

## Phase 3: Application Deployment (Week 3)

### 3.1 Build and Push Images to ECR

```bash
# Get ECR credentials
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com

# Set image repositories
ECR_REGISTRY="<ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/classybites"
VERSION="1.0.0"

# Build and push Menu Service
docker build -f backend/menu-service/Dockerfile -t ${ECR_REGISTRY}/menu-service:${VERSION} .
docker push ${ECR_REGISTRY}/menu-service:${VERSION}
docker tag ${ECR_REGISTRY}/menu-service:${VERSION} ${ECR_REGISTRY}/menu-service:latest
docker push ${ECR_REGISTRY}/menu-service:latest

# Build and push Order Service
docker build -f backend/order-service/Dockerfile -t ${ECR_REGISTRY}/order-service:${VERSION} .
docker push ${ECR_REGISTRY}/order-service:${VERSION}
docker tag ${ECR_REGISTRY}/order-service:${VERSION} ${ECR_REGISTRY}/order-service:latest
docker push ${ECR_REGISTRY}/order-service:latest

# Build and push Gateway
docker build -f gateway/Dockerfile -t ${ECR_REGISTRY}/gateway:${VERSION} .
docker push ${ECR_REGISTRY}/gateway:${VERSION}
docker tag ${ECR_REGISTRY}/gateway:${VERSION} ${ECR_REGISTRY}/gateway:latest
docker push ${ECR_REGISTRY}/gateway:latest

# Build and push Frontend
docker build -f frontend/Dockerfile -t ${ECR_REGISTRY}/frontend:${VERSION} .
docker push ${ECR_REGISTRY}/frontend:${VERSION}
docker tag ${ECR_REGISTRY}/frontend:${VERSION} ${ECR_REGISTRY}/frontend:latest
docker push ${ECR_REGISTRY}/frontend:latest

# Verify images in ECR
aws ecr describe-images --repository-name classybites/menu-service
```

### 3.2 Database Migration

```bash
# Get RDS endpoint from Terraform outputs
RDS_ENDPOINT=$(jq -r '.rds_address.value' terraform_outputs.json)
RDS_PASSWORD=$(aws secretsmanager get-secret-value --secret-id db/classybites/password --region us-east-1 --query SecretString --output text | jq -r '.password')

# Verify connectivity
psql -h ${RDS_ENDPOINT} -U postgres -d classybites -c "SELECT version();"

# Load schema
psql -h ${RDS_ENDPOINT} -U postgres -d classybites < scripts/init-db.sql

# Verify database setup
psql -h ${RDS_ENDPOINT} -U postgres -d classybites -c "
  SELECT table_name FROM information_schema.tables WHERE table_schema='public';
"
```

### 3.3 Deploy Applications with Helm

```bash
# Update Helm values for AWS
cat > helm/classybites-chart/values-aws-prod.yaml << 'EOF'
awsRegion: us-east-1
awsAccountId: <ACCOUNT_ID>

rds:
  endpoint: <RDS_ENDPOINT_FROM_TERRAFORM>
  database: classybites

ecr:
  registry: <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
  account: <ACCOUNT_ID>
  region: us-east-1

imageTag: latest

menuService:
  replicaCount: 3
  image:
    registry: <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
    repository: classybites/menu-service
    tag: latest

orderService:
  replicaCount: 3
  image:
    registry: <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
    repository: classybites/order-service
    tag: latest

gateway:
  replicaCount: 2
  image:
    registry: <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
    repository: classybites/gateway
    tag: latest

frontend:
  replicaCount: 2
  image:
    registry: <ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
    repository: classybites/frontend
    tag: latest

ingress:
  enabled: true
  className: alb
  annotations:
    alb.ingress.kubernetes.io/scheme: internet-facing
    alb.ingress.kubernetes.io/target-type: ip
    alb.ingress.kubernetes.io/listen-ports: '[{"HTTP": 80}, {"HTTPS": 443}]'
    alb.ingress.kubernetes.io/ssl-redirect: '443'
EOF

# Deploy using Helm
helm install classybites ./helm/classybites-chart \
  -f helm/classybites-chart/values-aws-prod.yaml \
  --namespace default

# Monitor deployment
kubectl rollout status deployment/menu-service
kubectl rollout status deployment/order-service
kubectl rollout status deployment/gateway
kubectl rollout status deployment/frontend

# Verify pods are running
kubectl get pods
kubectl get svc
```

### 3.4 Configure Monitoring

```bash
# Install Prometheus and Grafana (optional, can use CloudWatch)
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo add grafana https://grafana.github.io/helm-charts
helm repo update

# Deploy Prometheus
helm install prometheus prometheus-community/prometheus \
  -f monitoring/prometheus-config.yaml

# Deploy Grafana
helm install grafana grafana/grafana \
  --set adminPassword=changeme \
  --set persistence.enabled=true \
  --set persistence.size=10Gi

# Access Grafana
kubectl port-forward svc/grafana 3000:80
# Open http://localhost:3000 (admin/changeme)
```

---

## Phase 4: Testing and Validation (Week 4)

### 4.1 Health Checks

```bash
# Verify ALB is routing traffic
ALB_DNS=$(jq -r '.alb_dns_name.value' terraform_outputs.json)

# Test gateway endpoint
curl -k https://${ALB_DNS}/health

# Test menu service endpoint
curl -k https://${ALB_DNS}/api/menu/items

# Test order service endpoint
curl -k https://${ALB_DNS}/api/orders

# Check response times
ab -n 100 -c 10 https://${ALB_DNS}/health
```

### 4.2 Database Validation

```bash
# Verify database connectivity from pods
kubectl exec -it (kubectl get pod -l app=menu-service -o jsonpath='{.items[0].metadata.name}') -- \
  psql -h ${RDS_ENDPOINT} -U postgres -d classybites -c "SELECT COUNT(*) FROM menu_items;"

# Verify replication status
kubectl exec -it (kubectl get pod -l app=order-service -o jsonpath='{.items[0].metadata.name}') -- \
  psql -h ${RDS_ENDPOINT} -U postgres -d classybites -c "SHOW wal_level;"
```

### 4.3 Load Testing

```bash
# Run Python load test against AWS environment
python3 scripts/load-test.py \
  --url https://${ALB_DNS} \
  --ramp-up \
  --duration 300 \
  --output load-test-results-aws.json

# Verify autoscaling behavior
kubectl top nodes
kubectl top pods
kubectl get hpa
```

### 4.4 Security Validation

```bash
# Verify HTTPS is enforced
curl -v http://${ALB_DNS}
# Should redirect to https://

# Verify security headers
curl -I https://${ALB_DNS}

# Run OWASP ZAP scan (if using security scanning pipeline)
# This should be automated via CI/CD
```

---

## Phase 5: Cutover (1 day)

### 5.1 DNS Cutover

```bash
# Update DNS to point to ALB
# Option 1: Using Route 53
aws route53 change-resource-record-sets --hosted-zone-id <ZONE_ID> \
  --change-batch '{
    "Changes": [{
      "Action": "CREATE",
      "ResourceRecordSet": {
        "Name": "api.classybites.example.com",
        "Type": "CNAME",
        "TTL": 300,
        "ResourceRecords": [{"Value": "'${ALB_DNS}'"}]
      }
    }]
  }'

# Option 2: Update domain registrar CNAME records

# Verify DNS resolution
nslookup api.classybites.example.com
```

### 5.2 Traffic Cutover

```bash
# Gradually shift traffic from old environment to new
# Monitor old environment for any remaining active connections
kubectl get pods --all-namespaces

# Once confirmed all traffic on AWS:
# Decommission old Kubernetes cluster (if not keeping for backup)
# kubectl delete node <old-node-names>
```

### 5.3 Rollback Plan

```bash
# If issues occur, revert DNS to old environment
aws route53 change-resource-record-sets --hosted-zone-id <ZONE_ID> \
  --change-batch '{
    "Changes": [{
      "Action": "UPSERT",
      "ResourceRecordSet": {
        "Name": "api.classybites.example.com",
        "Type": "CNAME",
        "TTL": 60,
        "ResourceRecords": [{"Value": "<OLD_ELB_ENDPOINT>"}]
      }
    }]
  }'
```

---

## Phase 6: Stabilization and Optimization (Week 5-6)

### 6.1 Monitor Metrics

```bash
# Check CloudWatch metrics
aws cloudwatch get-metric-statistics \
  --namespace AWS/RDS \
  --metric-name CPUUtilization \
  --dimensions Name=DBInstanceIdentifier,Value=classybites-db \
  --start-time $(date -u -d '1 hour ago' +%Y-%m-%dT%H:%M:%S) \
  --end-time $(date -u +%Y-%m-%dT%H:%M:%S) \
  --period 300 \
  --statistics Average

# Check EKS node metrics
kubectl top nodes
kubectl top pods
```

### 6.2 Optimize Costs

```bash
# Purchase Reserved Instances for long-running workloads
# This can save 40% on compute costs
aws ec2 describe-instances --filters "Name=tag:ManagedBy,Values=Terraform"

# Consider Spot instances for non-critical services
# Update Terraform to add spot instance configuration
```

### 6.3 Enable Auto-Scaling

```bash
# Verify HPA is configured
kubectl get hpa
kubectl describe hpa menu-service

# Test autoscaling with load test
python3 scripts/load-test.py --url https://${ALB_DNS} --spike
```

### 6.4 Backup Verification

```bash
# Verify automated backups
aws rds describe-db-instances \
  --db-instance-identifier classybites-db \
  --query 'DBInstances[0].[BackupRetentionPeriod,PreferredBackupWindow]'

# Create test restore
aws rds restore-db-instance-from-db-snapshot \
  --db-instance-identifier classybites-db-restore-test \
  --db-snapshot-identifier <latest-snapshot-id>
```

---

## Troubleshooting

### Pod Not Starting

```bash
# Check pod logs
kubectl logs <pod-name>
kubectl describe pod <pod-name>

# Common issues:
# 1. Database connectivity - verify RDS endpoints and security groups
# 2. Image not found - verify ECR repository and image tags
# 3. Resource limits - check node capacity with `kubectl top nodes`
```

### Database Connection Issues

```bash
# Verify security group allows traffic from EKS
aws ec2 describe-security-groups --group-ids <rds-sg-id>

# Test connectivity from bastion
psql -h ${RDS_ENDPOINT} -U postgres -d classybites

# Check RDS parameter group
aws rds describe-db-parameter-groups
```

### ALB Not Routing Traffic

```bash
# Check target group health
aws elbv2 describe-target-health \
  --target-group-arn <target-group-arn>

# Verify ingress resource
kubectl describe ingress gateway-ingress

# Check ALB controller logs
kubectl logs -n kube-system -l app.kubernetes.io/name=aws-load-balancer-controller
```

---

## Cleanup (If Decommissioning Old Cluster)

```bash
# Backup any data not migrated
kubectl get all --all-namespaces -o yaml > old-cluster-backup.yaml

# Delete resources in order
kubectl delete pvc --all --all-namespaces
kubectl delete statefulset --all --all-namespaces
kubectl delete deployment --all --all-namespaces
kubectl delete nodes <node-names>

# Decommission infrastructure
# If using Terraform for old cluster: terraform destroy
# If using AWS: manually delete VPC and resources
```

---

## Post-Migration

### Monitoring and Alerts

- Set up CloudWatch dashboards for EKS and RDS
- Configure SNS alerts for critical metrics
- Enable AWS Health Dashboard notifications
- Set up cost anomaly detection

### Documentation

- Document any custom configurations
- Update runbooks for AWS-specific procedures
- Create AWS architecture diagram
- Document backup/recovery procedures

### Team Training

- Train ops team on AWS CLI and EKS
- Document RBAC configuration and access control
- Create troubleshooting guides
- Set up access logging and audit trails

---

## Contact and Support

- AWS Support: https://support.aws.amazon.com/
- EKS Documentation: https://docs.aws.amazon.com/eks/
- RDS Documentation: https://docs.aws.amazon.com/rds/
- Terraform AWS Provider: https://registry.terraform.io/providers/hashicorp/aws/
