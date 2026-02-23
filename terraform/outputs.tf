output "aws_region" {
  value = var.aws_region
}

output "aws_account_id" {
  value = data.aws_caller_identity.current.account_id
}

output "vpc_cidr" {
  value = aws_vpc.main.cidr_block
}

output "eks_cluster_name" {
  value = aws_eks_cluster.main.name
}

output "eks_cluster_endpoint" {
  value = aws_eks_cluster.main.endpoint
}

output "eks_cluster_ca_certificate" {
  value     = aws_eks_cluster.main.certificate_authority[0].data
  sensitive = true
}

output "alb_dns_name" {
  value = aws_lb.main.dns_name
  description = "DNS name of the ALB - use this as your application URL"
}

output "rds_endpoint" {
  value = aws_db_instance.main.endpoint
}

output "rds_address" {
  value = aws_db_instance.main.address
}

output "rds_database_name" {
  value = aws_db_instance.main.db_name
}

output "rds_secret_arn" {
  value = aws_secretsmanager_secret.rds_password.arn
}

output "ecr_menu_service_url" {
  value = aws_ecr_repository.menu_service.repository_url
}

output "ecr_order_service_url" {
  value = aws_ecr_repository.order_service.repository_url
}

output "ecr_gateway_url" {
  value = aws_ecr_repository.gateway.repository_url
}

output "ecr_frontend_url" {
  value = aws_ecr_repository.frontend.repository_url
}

output "oidc_provider_arn" {
  value = aws_iam_openid_connect_provider.eks.arn
}

output "kubectl_config_command" {
  value = "aws eks update-kubeconfig --region ${var.aws_region} --name ${aws_eks_cluster.main.name}"
  description = "Run this command to configure kubectl"
}

output "configure_kubectl" {
  value = "aws eks update-kubeconfig --region ${var.aws_region} --name ${aws_eks_cluster.main.name} && kubectl cluster-info"
  description = "Command to configure kubectl and verify connection"
}
