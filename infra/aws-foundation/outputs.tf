output "github_role_arn" {
  description = "Set as the AWS_ROLE_ARN repository variable in GitHub"
  value       = aws_iam_role.github_images.arn
}

output "repository_urls" {
  description = "ECR repository URLs"
  value       = { for name, repo in aws_ecr_repository.app : name => repo.repository_url }
}
