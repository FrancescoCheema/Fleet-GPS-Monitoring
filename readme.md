
# Fleet GPS Monitoring Platform

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-black.svg)](https://flask.palletsprojects.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Kind-326CE5.svg)](https://kind.sigs.k8s.io/)
[![Jenkins](https://img.shields.io/badge/Jenkins-CI/CD-D24939.svg)](https://www.jenkins.io/)
[![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C.svg)](https://prometheus.io/)
[![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800.svg)](https://grafana.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A cloud-native Fleet GPS Monitoring platform demonstrating containerization, Kubernetes orchestration, CI/CD automation, observability, and production-inspired deployment workflows.

---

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
- Project Structure
- Screenshots
- CI/CD Pipeline
- Kubernetes Components
- Challenges & Solutions
- Lessons Learned
- Future Roadmap
- Getting Started
- License
- Author


# Demo

This project currently runs on a local Kubernetes (Kind) cluster. The repository includes screenshots of the deployed application, Jenkins pipeline, Prometheus monitoring, Grafana dashboards, and Kubernetes resources. A future milestone is deployment to AWS using Terraform.

---

# Overview

Fleet GPS Monitoring Platform simulates real-time vehicle tracking while showcasing modern DevOps practices. The project was built to gain hands-on experience with Docker, Kubernetes, Jenkins, Helm, Prometheus, Grafana, and infrastructure automation.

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

---

# Future Improvements

Infrastructure

- Deploy to AWS
- Provision infrastructure using Terraform
- Replace SQLite with PostgreSQL
- Implement Kubernetes Ingress
- Configure TLS certificates
- Implement Horizontal Pod Autoscaler
- Store images in Amazon ECR

Monitoring

Prometheus scrapes the `/metrics` endpoint using a ServiceMonitor. Grafana queries Prometheus to visualize GPS requests, vehicle activity, and application health.

- Alertmanager integration
- Centralized logging

Application

- Authentication
- User management
- Fleet management
- Historical trip playback
- AI anomaly detection
- Predictive maintenance
- Route optimization

---

# Kubernetes Components

- Deployments
- Services
- Secrets
- PersistentVolumeClaims
- ConfigMaps
- ServiceMonitor
- Liveness Probes
- Readiness Probes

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
- Replace SQLite with PostgreSQL
- Store images in Amazon ECR
- Configure Ingress and TLS

## Monitoring

- Alertmanager
- Loki
- Email notifications

## Application

- Authentication
- Multi-tenant fleet support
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

LinkedIn: https://www.linkedin.com/in/francesco-cheema-18959b227/

GitHub: https://github.com/FrancescoCheema


