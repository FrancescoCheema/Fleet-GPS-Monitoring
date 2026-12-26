# Runs offline against a mocked provider: terraform test
mock_provider "aws" {}

variables {
  budget_email = "alerts@example.com"
}

run "budget_alerts_before_and_at_the_limit" {
  command = plan

  assert {
    condition     = aws_budgets_budget.monthly.limit_amount == "25"
    error_message = "The default budget should be 25 USD."
  }

  assert {
    condition = toset([
      for n in aws_budgets_budget.monthly.notification : "${n.notification_type}-${n.threshold}"
    ]) == toset(["ACTUAL-50", "ACTUAL-80", "ACTUAL-100", "FORECASTED-100"])
    error_message = "Expected actual alerts at 50, 80 and 100 percent plus a forecast alert."
  }
}

run "images_cannot_be_overwritten" {
  command = plan

  assert {
    condition     = alltrue([for r in aws_ecr_repository.app : r.image_tag_mutability == "IMMUTABLE"])
    error_message = "Image tags must be immutable, or a Git revert would not restore the old image."
  }
}

run "rejects_a_bad_email" {
  command = plan

  variables {
    budget_email = "not-an-email"
  }

  expect_failures = [var.budget_email]
}
