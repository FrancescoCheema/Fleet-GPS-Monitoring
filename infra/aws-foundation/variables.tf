variable "aws_region" {
  description = "AWS region for the image repositories"
  type        = string
  default     = "ca-central-1"
}

variable "budget_email" {
  description = "Address that receives budget alerts"
  type        = string

  validation {
    condition     = can(regex("^[^@\\s]+@[^@\\s]+\\.[^@\\s]+$", var.budget_email))
    error_message = "budget_email must be an email address."
  }
}

variable "monthly_budget_usd" {
  description = "Monthly spend limit for the whole AWS account, in USD"
  type        = number
  default     = 25

  validation {
    condition     = var.monthly_budget_usd > 0
    error_message = "monthly_budget_usd must be greater than zero."
  }
}

variable "github_repository" {
  description = "GitHub repository allowed to push images, as owner/name (case-sensitive)"
  type        = string
  default     = "FrancescoCheema/Fleet-GPS-Monitoring"
}

variable "create_github_oidc_provider" {
  description = "Set to false if the account already has the GitHub OIDC provider (only one can exist)"
  type        = bool
  default     = true
}
