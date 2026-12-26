# EKS and Argo CD

A second way to run the platform on AWS: a managed Kubernetes cluster on Amazon EKS, with Argo CD deploying everything from this repository. The original K3s and Jenkins deployment still works and is unchanged.

```text
push to main
   |
   v
GitHub Actions: build, Trivy gate, push to ECR (short-lived OIDC credentials)
   |
   v
commits the new image tag to deploy/gitops/overlays/eks
   |
   v
Argo CD, inside the cluster, pulls the commit and applies it
```

CI has no access to the cluster. Git is the only way in, so `git log` is the deployment history and `git revert` is the rollback.

## Layout

| Path | Purpose | Lifetime |
| --- | --- | --- |
| `infra/aws-foundation` | Budget alert, ECR repositories, GitHub OIDC role | Permanent, close to free |
| `infra/aws-eks` | VPC, EKS cluster, nodes, add-ons | Created for a demo, then destroyed |
| `deploy/gitops/apps` | Argo CD Applications (app of apps) | |
| `deploy/gitops/base`, `overlays` | Application manifests, with EKS and Kind variants | |
| `scripts/eks-demo.sh` | `up`, `status`, `ui`, `down` | |

The budget lives in its own stack so that it keeps watching the account after the cluster is destroyed.

## Cost

Rough list prices for `ca-central-1`. Check current AWS pricing before relying on them.

| Item | Per hour (USD) |
| --- | --- |
| EKS control plane | 0.10 |
| 2 x t3.medium | 0.09 |
| Network Load Balancer | 0.03 |
| Public IPv4 addresses and disks | 0.03 |
| **Total** | **about 0.25, or 6 per day** |

A two-hour demo is under a dollar. A forgotten cluster is about 180 a month.

The budget emails at 50, 80 and 100 percent of the limit, and when the forecast passes 100 percent. AWS billing data can lag by a day, so the alert is a safety net. Running `down` is the actual control.

## First-time setup

Needs Terraform, the AWS CLI, kubectl and Helm. On Windows, run the scripts from Git Bash or WSL.

```bash
cd infra/aws-foundation
terraform init
terraform apply -var budget_email=you@example.com
terraform output github_role_arn
```

If the account already has a GitHub OIDC provider, add `-var create_github_oidc_provider=false`.

Then, in the GitHub repository:

1. Under **Settings > Secrets and variables > Actions > Variables**, add `AWS_ROLE_ARN` with the role ARN from the output.
2. Run the **Publish images** workflow. It pushes both images and commits their tag.
3. Pull that commit locally.

## Demo

```bash
export MAPTILER_KEY=... API_KEY=...
scripts/eks-demo.sh up
```

`up` checks that the images exist, applies Terraform, installs Argo CD and waits until every application is synced and healthy. The Kubernetes API only accepts connections from your current public IP address.

Things to show:

- **Drift repair:** `kubectl -n gpsfleet scale deployment gps-frontend --replicas=5`. Argo CD puts it back to 2 within seconds.
- **Deploy by commit:** change something in `frontend/`, push, and watch the new tag roll out.
- **Rollback:** `git revert` the tag commit and push.
- **UI:** `scripts/eks-demo.sh ui`, then open http://localhost:8443.

Argo CD polls Git about every three minutes. Press **Refresh** in the UI to skip the wait.

```bash
scripts/eks-demo.sh down
```

`down` deletes the applications before the cluster. Kubernetes creates the load balancer and the EBS disk, so Terraform does not know they exist. Destroying the cluster first would leave the disk billing, and the load balancer would block the VPC from being deleted.

## Trying it without AWS

The same bootstrap runs on Kind. Argo CD reads from `main` on GitHub.

```bash
kind create cluster --name gitops
docker build -t gps-backend:local-1 backend
docker build -t gps-frontend:local-1 frontend
kind load docker-image gps-backend:local-1 gps-frontend:local-1 --name gitops
MAPTILER_KEY=... API_KEY=... scripts/gitops-bootstrap.sh kind
```

## Design decisions

**Public subnets, no NAT gateway.** A NAT gateway costs about as much per hour as a worker node. Nodes have public addresses, but their security group accepts no inbound internet traffic except through the load balancer. Production should use private subnets.

**All nodes in one availability zone.** SQLite sits on an EBS disk, and EBS cannot move between zones. If the replacement node came up in another zone, the pod could never start. The real fix is PostgreSQL on RDS, which would also allow more than one backend replica.

**`Recreate` instead of a rolling update for the backend.** The old pod has to release the disk before the new one can mount it.

**Immutable image tags.** If a tag could be overwritten, reverting a commit would not reliably bring back the old image.

**Standard support only.** The cluster is set to upgrade rather than move into extended support, where the control plane costs six times as much.

**Secrets are created by the bootstrap script, not stored in Git.** A longer-lived cluster should use External Secrets with AWS Secrets Manager.

## Problem found while testing

Grafana restarted over and over, and its application never settled on `Synced`. The Grafana chart generates a random admin password and uses a Helm `lookup` to keep it stable between upgrades. Argo CD renders charts without cluster access, so `lookup` returns nothing and every render produced a new password. The bootstrap script now creates the password once, and the chart reads it from that Secret.

## Test status

| Check | Result |
| --- | --- |
| Terraform `validate` and mocked `terraform test`, both stacks | Passed |
| Manifests validated against Kubernetes 1.36 schemas | Passed |
| Bootstrap, drift repair, deploy by commit, rollback, data kept across a pod restart, application teardown | Passed on Kind 1.34 |
| Terraform apply, load balancer, EBS volume and teardown on a real EKS cluster | Not run yet |
