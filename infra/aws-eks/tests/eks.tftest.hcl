# Runs offline against a mocked provider: terraform test
mock_provider "aws" {
  mock_data "aws_availability_zones" {
    defaults = {
      names = ["ca-central-1b", "ca-central-1a", "ca-central-1d"]
    }
  }
}

variables {
  admin_cidr = "203.0.113.10/32"
}

run "api_is_limited_to_the_admin" {
  command = plan

  assert {
    condition     = tolist(aws_eks_cluster.this.vpc_config[0].public_access_cidrs) == tolist(["203.0.113.10/32"])
    error_message = "The public Kubernetes API must only accept the admin CIDR."
  }
}

run "never_enters_extended_support" {
  command = plan

  assert {
    condition     = aws_eks_cluster.this.upgrade_policy[0].support_type == "STANDARD"
    error_message = "Extended support is billed at a much higher rate."
  }
}

run "control_plane_spans_two_zones" {
  command = plan

  assert {
    condition     = length(distinct(aws_subnet.public[*].availability_zone)) == 2
    error_message = "EKS needs subnets in two availability zones."
  }
}

run "rejects_an_open_api" {
  command = plan

  variables {
    admin_cidr = "0.0.0.0/0"
  }

  expect_failures = [var.admin_cidr]
}

run "rejects_too_many_nodes" {
  command = plan

  variables {
    node_count = 10
  }

  expect_failures = [var.node_count]
}
