terraform {
  backend "s3" {
    bucket       = "gpsfleet-tfstate-397296977343"
    key          = "gpsfleet/eks/terraform.tfstate"
    region       = "ca-central-1"
    encrypt      = true
    use_lockfile = true
  }
}
