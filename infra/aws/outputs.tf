output "instance_id" {
  description = "ID of the GPS Fleet EC2 instance"
  value       = aws_instance.gpsfleet.id
}

output "public_ip" {
  description = "Public IP address of the GPS Fleet EC2 instance"
  value       = aws_instance.gpsfleet.public_ip
}

output "ssh_command" {
  description = "SSH command for connecting to the K3s host"
  value       = "ssh -i ~/.ssh/gpsfleet-aws ubuntu@${aws_instance.gpsfleet.public_ip}"
}

output "frontend_url" {
  description = "URL for accessing the GPS Fleet frontend"
  value       = "http://${aws_instance.gpsfleet.public_ip}:30080"
}

output "backend_repository_url" {
  description = "ECR repository URL for the backend image"
  value       = aws_ecr_repository.backend.repository_url
}

output "frontend_repository_url" {
  description = "ECR repository URL for the frontend image"
  value       = aws_ecr_repository.frontend.repository_url
}