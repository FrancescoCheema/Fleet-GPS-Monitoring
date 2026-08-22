variable "aws_region" {
  description = "AWS region where resources will be deployed"
  type        = string
  default     = "ca-central-1"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "instance_type" {
  description = "EC2 instance type used for the K3s node"
  type        = string
  default     = "t3.medium"
}

variable "ssh_public_key" {
  description = "Public SSH key used to access the EC2 instance"
  type        = string
  sensitive   = true
}

variable "admin_cidr" {
  description = "CIDR block allowed to access the instance over SSH"
  type        = string

  validation {
    condition     = can(cidrhost(var.admin_cidr, 0))
    error_message = "admin_cidr must be a valid CIDR, such as 203.0.113.10/32."
  }
}