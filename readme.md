
# Fleet GPS Monitoring Platform

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-black.svg)](https://flask.palletsprojects.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Kind-326CE5.svg)](https://kind.sigs.k8s.io/)
[![Jenkins](https://img.shields.io/badge/Jenkins-CI/CD-D24939.svg)](https://www.jenkins.io/)
[![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C.svg)](https://prometheus.io/)
[![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800.svg)](https://grafana.com/)

A cloud-native Fleet GPS Monitoring platform demonstrating containerization, Kubernetes orchestration, CI/CD automation, observability, and production-inspired deployment workflows.

---

# Project Status

**Status:** Active Development

## Completed

- Flask REST API
- Interactive Leaflet web application
- SQLite persistence
- Docker containerization
- Kubernetes deployment using Kind
- Jenkins CI/CD pipeline
- Kubernetes Secrets
- Persistent Volumes
- Prometheus metrics
- Grafana dashboards
- Helm monitoring deployment
- Health checks

## Planned

- Deploy to AWS
- Provision infrastructure using Terraform
- PostgreSQL migration
- Alertmanager integration
- AI-powered fleet analytics

---

# Table of Contents

- Overview
- Features
- Architecture
- Deployment Workflow
- Technology Stack
- Configuration
- Security
- Observability
- Application Components
- CI/CD Pipeline
- Challenges & Solutions
- Lessons Learned
- Future Roadmap
- Getting Started
- Author


# Demo

This project currently runs on a local Kubernetes (Kind) cluster. The repository includes screenshots of the deployed application, Jenkins pipeline, Prometheus monitoring, Grafana dashboards, and Kubernetes resources. A future milestone is deployment to AWS using Terraform.

---

# Overview

Fleet GPS Monitoring Platform is a cloud-native application that simulates real-time vehicle tracking while demonstrating modern DevOps practices including Docker, Kubernetes, Jenkins CI/CD, Prometheus, Grafana, and Helm.

---

# Application Preview

The Fleet GPS web interface displays real-time vehicle positions on an interactive Leaflet map backed by the Flask REST API.

![Fleet Map](docs/map.PNG)

---

# Features

- Real-time GPS tracking
- Interactive Leaflet map
- REST API
- SQLite persistence
- Docker
- Kubernetes (Kind)
- Jenkins CI/CD
- Prometheus & Grafana
- Helm
- Kubernetes Secrets
- Persistent Volumes
- Health probes

---

# Architecture

The following architecture illustrates the interaction between the Flask backend, frontend, Kubernetes, Jenkins, Prometheus, and Grafana.

![Architecture](docs/architecture.png)

---

# Deployment Workflow

1. Push code to GitHub.
2. Jenkins builds Docker images.
3. Images are loaded into the Kind cluster.
4. Jenkins creates or updates Kubernetes Secrets.
5. Kubernetes manifests are deployed.
6. Prometheus discovers the backend.
7. Grafana visualizes metrics.

---

# CI/CD Pipeline

Jenkins automates the entire deployment workflow by building Docker images, loading them into the Kind cluster, updating Kubernetes Secrets, and deploying the latest manifests.

![Jenkins Pipeline](docs/jenkins-pipeline.PNG)

---

# Technology Stack

| Category | Technology |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Leaflet |
| Database | SQLite |
| Containers | Docker |
| Orchestration | Kubernetes (Kind) |
| CI/CD | Jenkins |
| Monitoring | Prometheus, Grafana |
| Package Management | Helm |
| Version Control | Git, GitHub |

---

# Configuration

## Environment Variables

The backend uses environment variables for runtime configuration. Sensitive configuration values are **not** stored in the source code and are injected through Kubernetes Secrets.

| Variable | Description | Required |
|----------|-------------|----------|
| DB_PATH | SQLite database location | Yes |
| MAPTILER_KEY | MapTiler API key used by the frontend map tiles | Yes |

---

## Kubernetes Secrets

The project follows Kubernetes best practices by storing sensitive information in Kubernetes Secrets instead of hardcoding credentials.

Currently the following secret is required:

```text
MAPTILER_KEY
```

This key allows the frontend to retrieve map tiles from the MapTiler API.

Example:

```yaml
apiVersion: v1
kind: Secret
metadata:
  name: gps-secrets
type: Opaque
stringData:
  MAPTILER_KEY: <your-maptiler-api-key>
```

The Jenkins pipeline automatically creates or updates this secret before deploying the application.

The Flask backend reads the value through an environment variable, allowing the application to remain portable across development and production environments.

---

# MapTiler API

The interactive fleet map uses the MapTiler Maps API to display map tiles.

A free developer API key can be obtained from:

https://www.maptiler.com/

After creating an account, create a key and configure it inside the Kubernetes Secret before deployment.

The application will not display map tiles if the key is missing or invalid.

---

# Security

The project implements several Kubernetes security practices.

- Secrets are stored using Kubernetes Secrets.
- Sensitive values are injected through environment variables.
- API keys are excluded from source control.
- Configuration is separated from application code.
- Pods communicate internally through Kubernetes Services.
- Public access is limited to the frontend NodePort service.

---

# Observability

Observability is implemented using Prometheus and Grafana.

The backend exposes a `/metrics` endpoint using the Prometheus Python client.

Metrics include:

- GPS requests processed
- Vehicle activity
- Health endpoint availability

Prometheus automatically discovers the backend using a ServiceMonitor and periodically scrapes the metrics endpoint.

Grafana connects to Prometheus as a data source and visualizes application health through custom dashboards.

---

### Prometheus Targets

Prometheus automatically discovers the backend through a ServiceMonitor and continuously scrapes application metrics.

![Prometheus Targets](docs/prometheus-targets.PNG)

---

### Grafana Dashboard

Grafana visualizes metrics collected by Prometheus, including API requests, application health, and fleet activity.

![Grafana Dashboard](docs/grafana-dashboard.PNG)

---

# Application Components

| Component | Purpose |
|-----------|---------|
| Flask Backend | REST API and business logic |
| Frontend | Interactive Leaflet web application |
| SQLite | Stores GPS positions |
| Docker | Containerization |
| Kubernetes | Container orchestration |
| Jenkins | CI/CD automation |
| Prometheus | Metrics collection |
| Grafana | Dashboard visualization |
| Helm | Monitoring deployment |
| Kubernetes Secrets | Secure configuration |
| Persistent Volume | Database persistence |

---

# Kubernetes Resources

The application deploys the following Kubernetes resources.

- Deployment
- Service (NodePort)
- Service (ClusterIP)
- Secret
- PersistentVolumeClaim
- ConfigMap (optional)
- ServiceMonitor
- Liveness Probe
- Readiness Probe

Running application pods after a successful Jenkins deployment to the Kind Kubernetes cluster.

![Kubernetes Pods](docs/kubernetes-pods.PNG)

---

# Challenges & Solutions

## Prometheus Discovery

Configured a ServiceMonitor with the correct labels after Prometheus failed to discover the metrics endpoint.

## Persistent Storage

Implemented a PersistentVolumeClaim to persist the SQLite database across pod restarts.

## Secret Management

Stored the MapTiler API key in a Kubernetes Secret and injected it as an environment variable. The Jenkins pipeline automatically creates or updates the secret before deployment.

## Backend Networking

Configured a ClusterIP service and Kubernetes DNS for frontend-to-backend communication.

---

# Lessons Learned

- Docker image creation
- Kubernetes deployments
- Jenkins automation
- Helm
- Prometheus & Grafana
- Secret management
- Kubernetes networking
- Persistent storage
- Observability
- Troubleshooting production-style deployments

---

# Future Roadmap

## Infrastructure

- Deploy to AWS
- Provision infrastructure using Terraform
- Potentially replace SQLite
- Store images in Amazon ECR
- Configure Ingress and TLS

## Monitoring

- Alertmanager

## Application

- Authentication
- AI anomaly detection
- Predictive maintenance
- Route optimization

---

# Getting Started

## Prerequisites

- Docker Desktop
- Kind
- kubectl
- Helm
- Jenkins
- Python 3.11+

## Clone

```bash
git clone https://github.com/FrancescoCheema/Fleet-GPS-Monitoring.git
cd Fleet-GPS-Monitoring
```

## Deploy

```bash
kubectl apply -f kubernetes/
```

Or trigger the Jenkins pipeline.

## Verify

```bash
kubectl get pods
kubectl get svc
```
---

# API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ingest` | Accept GPS location updates |
| GET | `/latest` | Return latest vehicle locations |
| GET | `/metrics` | Prometheus metrics endpoint |
| GET | `/health` | Application health check |

---

# Repository Goals

This repository demonstrates practical experience with:

- Building containerized applications
- Deploying workloads to Kubernetes
- Automating deployments with Jenkins
- Implementing observability using Prometheus and Grafana
- Managing application configuration using Kubernetes Secrets
- Designing production-inspired cloud-native workflows

---

# Author

**Francesco Cheema**

Bachelor of Software Engineering

## Certifications

- AWS Solutions Architect – Associate
- Certified Kubernetes Administrator (CKA)
- Azure Administrator Associate (AZ-104)
- Red Hat Certified System Administrator (RHCSA)
- Terraform Associate

- **GitHub:** <https://github.com/FrancescoCheema>
- **LinkedIn:** <https://www.linkedin.com/in/francesco-cheema-18959b227/>

