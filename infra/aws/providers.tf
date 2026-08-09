provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "gps-fleet-monitoring"
      Environment = var.environment
      ManagedBy   = "terraform"
    }
  }
}