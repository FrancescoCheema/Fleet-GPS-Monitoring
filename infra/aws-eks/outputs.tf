output "cluster_name" {
  description = "EKS cluster name"
  value       = aws_eks_cluster.this.name
}

output "aws_region" {
  description = "Region the cluster runs in"
  value       = var.aws_region
}

output "vpc_id" {
  description = "VPC used by the cluster"
  value       = aws_vpc.this.id
}
