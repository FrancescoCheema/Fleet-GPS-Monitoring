variable "aws_region" {
  description = "AWS region for the cluster"
  type        = string
  default     = "ca-central-1"
}

variable "cluster_name" {
  description = "EKS cluster name"
  type        = string
  default     = "gpsfleet"
}

variable "kubernetes_version" {
  description = "Kubernetes version. Keep it inside EKS standard support: extended support costs six times as much per hour"
  type        = string
  default     = "1.36"
}

variable "admin_cidr" {
  description = "Only this CIDR can reach the Kubernetes API from the internet, such as 203.0.113.10/32"
  type        = string

  validation {
    condition     = can(cidrhost(var.admin_cidr, 0)) && !endswith(var.admin_cidr, "/0")
    error_message = "admin_cidr must be a valid CIDR and must not be open to the whole internet."
  }
}

variable "instance_type" {
  description = "Worker node instance type"
  type        = string
  default     = "t3.medium"
}

variable "node_count" {
  description = "Number of worker nodes"
  type        = number
  default     = 2

  validation {
    condition     = var.node_count >= 1 && var.node_count <= 3
    error_message = "node_count must be between 1 and 3 to keep demo costs bounded."
  }
}
