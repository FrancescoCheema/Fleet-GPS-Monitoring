# Fleet GPS Monitoring Platform

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-black.svg)](https://flask.palletsprojects.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-K3s%20%2B%20Kind-326CE5.svg)](https://kubernetes.io/)
[![Jenkins](https://img.shields.io/badge/Jenkins-CI%2FCD-D24939.svg)](https://www.jenkins.io/)
[![Terraform](https://img.shields.io/badge/Terraform-IaC-844FBA.svg)](https://www.terraform.io/)
[![AWS](https://img.shields.io/badge/AWS-Cloud-232F3E.svg)](https://aws.amazon.com/)
[![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C.svg)](https://prometheus.io/)
[![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800.svg)](https://grafana.com/)

Fleet GPS Monitoring is a DevOps and cloud infrastructure project I built to gain practical experience with containerization, Kubernetes, CI/CD, Infrastructure as Code, AWS, security and observability.

The project started as a small Flask GPS application running locally. Over time, I expanded it as I learned more about Docker, Kubernetes, Jenkins, Terraform, AWS, Prometheus and Grafana.

The current version can run locally with Kind or be deployed to AWS through an automated Jenkins and Terraform workflow. A second AWS path, Amazon EKS with GitOps through Argo CD, is described in [docs/EKS_GITOPS.md](docs/EKS_GITOPS.md).

The goal is not to present this as a production fleet-management product. It is a practical project that demonstrates how I approach deployment automation, infrastructure, monitoring, security and troubleshooting across an application's lifecycle.

## Architecture

The AWS frontend is exposed through Traefik Ingress over port 80. The Kubernetes frontend Service remains internal to the cluster. Prometheus and Grafana run inside K3s and are accessed privately when needed.

![Fleet GPS Monitoring AWS and K3s architecture](docs/architecture.png)

## What this project demonstrates

- Infrastructure as Code with Terraform
- AWS infrastructure provisioning
- Docker containerization
- Amazon ECR image storage with Jenkins build-number tags
- Kubernetes deployments using Kind and K3s
- Jenkins CI/CD
- GitOps with Argo CD: automatic sync, drift repair and rollback by `git revert`
- Terraform for Amazon EKS, with a budget alert and a scripted teardown
- Keyless image publishing from GitHub Actions through OIDC
- Trivy container vulnerability scanning
- Amazon ECR scan-on-push vulnerability scanning
- Deployment-blocking security gates for fixable CRITICAL vulnerabilities
- Kubernetes Secrets and persistent storage
- Traefik Ingress
- Prometheus application metrics
- ServiceMonitor-based metric discovery
- Grafana dashboards
- Helm-based monitoring deployment
- Kubernetes readiness and liveness probes
- IAM-based AWS access
- Terraform remote state in Amazon S3
- Automated infrastructure teardown and recreation
- Deployment verification and failure diagnostics

## Technology stack

| Area | Technology |
| --- | --- |
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Leaflet |
| Database | SQLite |
| Containers | Docker |
| Local Kubernetes | Kind |
| AWS Kubernetes | K3s, Amazon EKS |
| Infrastructure | Terraform |
| Cloud | AWS |
| Container registry | Amazon ECR |
| CI/CD | Jenkins, GitHub Actions |
| GitOps | Argo CD |
| Security scanning | Trivy and Amazon ECR scan-on-push |
| Monitoring | Prometheus |
| Dashboards | Grafana |
| Kubernetes packages | Helm |
| Ingress | Traefik |
| Version control | Git and GitHub |

## Application

The application simulates GPS updates from several vehicles and displays their latest positions on an interactive Leaflet map.

The Flask backend stores GPS positions in SQLite and exposes endpoints used by the frontend and monitoring stack.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/ingest` | Receive GPS position updates |
| `GET` | `/latest` | Retrieve the latest vehicle positions |
| `GET` | `/health` | Kubernetes readiness and liveness health check |
| `GET` | `/metrics` | Prometheus metrics |
| `GET` | `/tiles/...` | Proxy map tiles without exposing the MapTiler key |

The ingest endpoint requires an API key supplied through the `X-API-Key` header.

### Application preview

![Fleet GPS application map](docs/map.PNG)

## AWS infrastructure

The AWS environment is provisioned with Terraform. Terraform manages EC2, IAM, the security group, Amazon ECR repositories, EC2 SSH key registration and encrypted gp3 root storage.

The EC2 instance is bootstrapped automatically through Terraform user data. The bootstrap installs AWS CLI, K3s, kubectl and Helm.

K3s was selected instead of EKS to keep the environment lightweight and cost-conscious while still providing a real AWS-hosted Kubernetes deployment.

### EC2 instance

![Healthy AWS EC2 instance](docs/aws-ec2-instance.PNG)

### Amazon ECR images

Backend and frontend images are tagged with the Jenkins build number, scanned with Trivy before publishing, pushed to private ECR repositories with scan-on-push enabled and pulled by K3s during deployment.

![Backend image in Amazon ECR](docs/aws-ecr-backend-image.PNG)

![Frontend image in Amazon ECR](docs/aws-ecr-frontend-image.PNG)

## Terraform remote state

Terraform state is stored in Amazon S3. The state bucket uses server-side encryption, versioning and S3 Block Public Access.

Keeping the Terraform backend separate allows the AWS environment to be destroyed and recreated without losing state management.

## Public traffic

The AWS application is exposed through Traefik Ingress:

```text
Internet
   |
   v
AWS Security Group :80
   |
   v
Traefik
   |
   v
Kubernetes Ingress
   |
   v
gps-frontend Service
   |
   v
Frontend Pod
```

The frontend Service uses `ClusterIP`. The old public Kubernetes NodePort is not used in the AWS deployment.

Prometheus, Grafana, the backend Service and the Kubernetes API are not intentionally exposed to the public internet.

## CI/CD pipeline

Jenkins supports both local Kind deployments and AWS deployments.

The AWS workflow follows this general sequence:

```text
Checkout
   |
   v
Verify Tooling
   |
   v
Terraform Init / Validate / Plan / Apply
   |
   v
Discover AWS Environment
   |
   v
Wait for EC2 and K3s
   |
   v
Build Backend and Frontend Images
   |
   v
Trivy Security Scan
   |
   v
Push Versioned Images to ECR
   |
   v
Deploy Application to K3s
   |
   v
Deploy Prometheus and Grafana
   |
   v
Verify Deployment
```

AWS Docker images are tagged using the Jenkins build number before being pushed to ECR. The pipeline can also destroy the AWS environment using Terraform.

### Successful AWS deployment

The verification stage confirms the K3s node, application pods, Services, persistent volume, monitoring pods and ServiceMonitors before the deployment is considered successful.

![Successful Jenkins AWS deployment](docs/jenkins-pipeline.PNG)

## Container security scanning

Backend and frontend images are scanned with Trivy during the Jenkins pipeline. Images that pass the pipeline gate are scanned again by Amazon ECR after they are pushed because scan-on-push is enabled on both repositories.

```text
HIGH vulnerabilities              -> reported in Jenkins
CRITICAL vulnerabilities          -> reported in Jenkins
Fixable CRITICAL vulnerabilities  -> fail the pipeline
```

This prevents images with fixable CRITICAL vulnerabilities from continuing through the deployment workflow.

Before public release, the repository's Git history was also scanned with Gitleaks to check for accidentally committed secrets.

## Observability

The Flask backend exposes Prometheus metrics through `/metrics`.

Prometheus discovers the backend using a Kubernetes ServiceMonitor. Grafana is deployed through the `kube-prometheus-stack` Helm chart and loads a custom dashboard automatically.

Application metrics include:

- GPS ingest requests
- GPS positions inserted
- Latest-position requests
- Active vehicles
- Backend health
- Standard Python and process CPU/memory metrics

Alertmanager is disabled in the AWS deployment. External alert routing is documented as a future production enhancement.

### Prometheus target

![Prometheus scraping the GPS backend](docs/prometheus-targets.PNG)

### Grafana dashboard

![GPS backend Grafana dashboard](docs/grafana-dashboard.PNG)

## Security

Security became a larger part of the project as the AWS deployment developed.

Current controls include:

- Application secrets are kept out of Git
- Jenkins Credentials provide deployment secrets at runtime
- Kubernetes Secrets provide the MapTiler and backend API keys
- The ingest endpoint requires an API key
- Backend errors returned to clients avoid exposing internal exception details
- EC2 uses an IAM role for ECR access
- ECR pull permissions are limited to the application repositories where possible
- SSH access is restricted through the EC2 security group
- Public application traffic enters through Traefik on port 80
- The frontend Kubernetes Service is not directly exposed publicly
- Grafana and Prometheus are not publicly exposed
- EC2 root storage is encrypted
- EC2 requires IMDSv2
- K3s kubeconfig permissions are restricted
- Trivy scans container images during CI/CD
- Fixable CRITICAL vulnerabilities block deployment
- Amazon ECR scans images again when they are pushed
- Terraform state is encrypted and versioned in S3
- S3 Block Public Access protects the Terraform state bucket
- Terraform state, tfvars, environment files, private keys and local database files are excluded through `.gitignore`
- Git history was scanned with Gitleaks before public release

No real API keys, AWS credentials or private SSH keys are intended to be stored in this repository.

## Runtime configuration

| Variable | Purpose |
| --- | --- |
| `DB_PATH` | SQLite database location |
| `MAPTILER_KEY` | MapTiler API access |
| `API_KEY` | Authentication for GPS ingest requests |
| `ENABLE_SIMULATOR` | Enables or disables the built-in GPS simulator |

Sensitive values are supplied through Jenkins Credentials and Kubernetes Secrets.

## Cost control

Cost control is part of the AWS design.

The project uses a single K3s EC2 node rather than EKS, limited Prometheus retention, ECR lifecycle policies and Terraform-based destroy and recreate workflows.

```text
Provision
   |
   v
Deploy
   |
   v
Test / Demo
   |
   v
Destroy
```

The S3 Terraform state backend remains in place so the environment can be recreated later.

The complete AWS provision, deployment, verification and destruction workflow was validated twice.

### Successful Terraform teardown

![Successful Terraform destroy through Jenkins](docs/terraform-destroy.PNG)

## Challenges and lessons learned

A large part of this project involved troubleshooting the integration between different tools.

Some of the issues I worked through included:

- Terraform remote state access from Jenkins
- AWS IAM permissions required by Terraform
- ECR authentication
- Secure SSH private-key handling on a Windows Jenkins host
- Kubernetes image-pull authentication
- Kubernetes readiness failures
- Application secret injection
- K3s kubeconfig permissions
- Helm install and upgrade failures
- EC2 memory constraints while running Prometheus and Grafana
- Prometheus ServiceMonitor discovery
- Grafana dashboard provisioning and stale ConfigMap content
- Application metric instrumentation and validation
- Moving public traffic from NodePort to Traefik Ingress
- Making AWS deployments repeatable through Jenkins

Many of these problems were not part of the original plan. They appeared as I automated more of the environment, and troubleshooting them ended up being one of the most useful parts of the project.

## Design decisions

### Why K3s instead of EKS?

EKS would provide a more typical managed Kubernetes environment for a larger production platform, but it would also add infrastructure and ongoing cost.

K3s provides the Kubernetes functionality needed for this project while keeping the AWS environment small enough to create and destroy regularly.

The EKS path was added later to work with managed Kubernetes and GitOps. It is meant for short demos: the cluster is created, shown and destroyed, and a budget alert covers the account. See [docs/EKS_GITOPS.md](docs/EKS_GITOPS.md) for its cost, design and current test status.

### Why SQLite?

SQLite keeps the application lightweight while still allowing the project to demonstrate Kubernetes persistent storage.

For a production fleet platform, I would move the database outside the Kubernetes workload and use a managed relational database such as PostgreSQL on Amazon RDS, including backups, migrations and an appropriate availability design.

I intentionally kept SQLite for this version so the project could be finished and documented rather than continuously adding infrastructure.

### Why no public Grafana endpoint?

Grafana does not need to be exposed publicly for this environment. When needed, it can be accessed using SSH tunneling and Kubernetes port forwarding instead of opening the Grafana service to the internet.

### Why HTTP instead of HTTPS?

The current AWS environment is disposable and uses the EC2 public IP instead of a permanent domain.

A production deployment would use DNS and TLS. For this version, the public endpoint uses HTTP through Traefik Ingress and HTTPS remains a documented production consideration.

## Repository structure

```text
.
├── backend/
├── frontend/
├── deploy/
│   ├── aws/
│   │   ├── k3s/
│   │   └── monitoring/
│   ├── gitops/
│   └── k8s/
├── infra/
│   ├── aws/
│   ├── aws-eks/
│   └── aws-foundation/
├── monitoring/
│   ├── dashboard/
│   └── servicemonitor-backend.yaml
├── scripts/
├── docs/
├── Jenkinsfile
├── LICENSE
├── docker-compose.yaml
├── kind-config.yaml
└── README.md
```

## Running locally

Local development requires Docker, Kind, kubectl and Helm. Jenkins is required if you want to reproduce the CI/CD workflow.

```bash
git clone https://github.com/FrancescoCheema/Fleet-GPS-Monitoring.git
cd Fleet-GPS-Monitoring
```

Real credentials are not included in the repository. Required secrets must be configured separately before deployment.

## AWS requirements

The AWS workflow requires configuration that is intentionally not committed to Git, including AWS credentials available to Jenkins, Jenkins SSH credentials, the EC2 SSH public key, MapTiler API key, GPS backend API key, Terraform administrator CIDR and access to the configured Terraform remote state backend.

Review the Terraform configuration and IAM permissions before deploying the environment into another AWS account. AWS resources may incur charges.

## Production considerations

This project intentionally makes several tradeoffs to remain appropriate for a personal portfolio environment.

A production version would require additional work such as:

- Managed PostgreSQL or another external database
- Database backups and recovery
- TLS and DNS
- High availability
- Multiple Kubernetes nodes or a managed Kubernetes service
- Stronger secrets management
- Kubernetes security contexts and network policies
- Centralized logging
- Alerting and notification integrations
- More complete authentication and authorization
- Dependency pinning
- Stronger software supply-chain controls
- A production WSGI server for Flask
- Disaster recovery planning

These are documented intentionally rather than continuously expanding the scope of the project.

## Project status

The main infrastructure, deployment, security and monitoring goals for this version are complete.

The project has been validated through two complete AWS deployment lifecycles, including infrastructure provisioning, container image scanning, ECR publishing, K3s deployment, application verification, monitoring deployment and Terraform-based teardown.

The repository's Git history was also scanned with Gitleaks before public release.

```text
GitHub
   |
   v
Jenkins
   |
   v
Terraform
   |
   v
AWS / Amazon ECR
   |
   v
K3s
   |
   v
Fleet GPS Application
   |
   v
Prometheus and Grafana
```

Future improvements are documented under Production considerations rather than being part of the scope of this version.

## Author

Francesco Cheema

- GitHub: [github.com/FrancescoCheema](https://github.com/FrancescoCheema)
- LinkedIn: [linkedin.com/in/francesco-cheema-18959b227](https://www.linkedin.com/in/francesco-cheema-18959b227/)
