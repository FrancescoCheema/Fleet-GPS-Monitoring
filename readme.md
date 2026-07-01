# Fleet GPS Monitoring Platform

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-black.svg)](https://flask.palletsprojects.com/)
[![Docker](https://img.shields.io/badge/Docker-Containerized-2496ED.svg)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Kind-326CE5.svg)](https://kind.sigs.k8s.io/)
[![Jenkins](https://img.shields.io/badge/Jenkins-CI/CD-D24939.svg)](https://www.jenkins.io/)
[![Prometheus](https://img.shields.io/badge/Prometheus-Monitoring-E6522C.svg)](https://prometheus.io/)
[![Grafana](https://img.shields.io/badge/Grafana-Dashboards-F46800.svg)](https://grafana.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

A cloud-native Fleet GPS Monitoring platform built to demonstrate modern DevOps practices including containerization, Kubernetes orchestration, CI/CD automation, observability, and production-inspired deployment workflows.

---

# Project Status

**Status:** Active Development

### Completed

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

### Planned

- Deploy to AWS
- Provision infrastructure using Terraform
- PostgreSQL migration
- Alertmanager integration
- AI-powered fleet analytics

---

# Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Project Structure](#project-structure)
- [Screenshots](#screenshots)
- [CI/CD Pipeline](#cicd-pipeline)
- [Monitoring](#monitoring)
- [Kubernetes Components](#kubernetes-components)
- [Challenges & Solutions](#challenges--solutions)
- [Lessons Learned](#lessons-learned)
- [Future Roadmap](#future-roadmap)
- [Getting Started](#getting-started)
- [License](#license)
- [Author](#author)

---

# Overview

Fleet GPS Monitoring Platform is a cloud-native application designed to simulate real-time vehicle tracking while demonstrating modern DevOps and cloud engineering practices.

The project was built to gain hands-on experience designing, deploying, automating, and monitoring containerized applications using Kubernetes and CI/CD pipelines.

Although the application tracks GPS locations, the primary objective of the project is to showcase infrastructure automation, container orchestration, observability, CI/CD, and production-style deployment workflows.

---

# Features

- Real-time GPS vehicle tracking
- Interactive web-based fleet map
- REST API for GPS ingestion
- SQLite database persistence
- Docker containerization
- Kubernetes deployment
- Jenkins CI/CD automation
- Prometheus monitoring
- Grafana dashboards
- Helm-based monitoring deployment
- Kubernetes Secrets
- Persistent Volumes
- Health probes
- Automated deployments

---

# Architecture

![Architecture](docs/architecture.png)

---

# Technology Stack

| Category | Technology |
|----------|------------|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Leaflet |
| Database | SQLite |
| Containers | Docker |
| Container Orchestration | Kubernetes (Kind) |
| CI/CD | Jenkins |
| Monitoring | Prometheus, Grafana |
| Package Management | Helm |
| Metrics | Prometheus Client |
| Version Control | Git, GitHub |

---

# Project Architecture

1. GPS devices send location updates to the Flask backend.
2. The backend validates and stores data in SQLite.
3. The frontend retrieves vehicle locations using REST APIs.
4. Kubernetes manages application deployment and networking.
5. Jenkins automates builds and deployments.
6. Prometheus scrapes application metrics.
7. Grafana visualizes application health and performance.

---

# Project Structure

```text
Fleet-GPS-Monitoring/
│
├── backend/
├── frontend/
├── kubernetes/
├── jenkins/
├── docs/
│   ├── architecture.png
│   ├── map.png
│   ├── grafana-dashboard.png
│   ├── prometheus-targets.png
│   ├── kubernetes-pods.png
│   └── jenkins-pipeline.png
│
├── Dockerfile
├── Jenkinsfile
├── requirements.txt
└── README.md
```

---

# Screenshots

## Architecture Diagram

![Architecture](docs/architecture.png)

---

## Fleet Map

![Fleet Map](docs/map.PNG)

---

## Grafana Dashboard

![Grafana Dashboard](docs/grafana-dashboard.PNG)

---

## Prometheus Targets

![Prometheus Targets](docs/prometheus-targets.PNG)

---

## Running Kubernetes Pods

![Kubernetes Pods](docs/kubernetes-pods.PNG)

---

## Jenkins Pipeline

![Jenkins Pipeline](docs/jenkins-pipeline.PNG)

---

# CI/CD Pipeline

The Jenkins pipeline performs the following tasks:

- Checkout source code
- Build Docker images
- Create Kubernetes cluster (Kind)
- Load Docker images into the cluster
- Create Kubernetes Secrets
- Deploy Kubernetes manifests
- Restart deployments
- Verify successful rollout

---

# Monitoring

The application exposes custom Prometheus metrics including:

- GPS requests
- Vehicle activity
- Health endpoint status

Prometheus automatically discovers the backend using a ServiceMonitor, while Grafana visualizes system health and application metrics through custom dashboards.

---

# Kubernetes Components

The application utilizes the following Kubernetes resources:

- Deployments
- Services
- Secrets
- ConfigMaps
- PersistentVolumeClaims
- Liveness Probes
- Readiness Probes
- ServiceMonitor

---

# Challenges & Solutions

## Prometheus Metrics Discovery

### Challenge

Prometheus was initially unable to discover the backend metrics endpoint.

### Solution

Configured a Kubernetes ServiceMonitor with the correct labels and verified successful metric scraping through the Prometheus Targets page.

---

## Persistent Storage

### Challenge

The SQLite database was recreated when backend pods restarted.

### Solution

Implemented a PersistentVolumeClaim to persist database data across pod recreations.

---

## Jenkins Deployment

### Challenge

Jenkins initially failed to deploy Kubernetes resources due to configuration and secret management issues.

### Solution

Configured Jenkins credentials, automated Kubernetes Secret creation, and updated the deployment pipeline to use repeatable `kubectl apply` deployments.

---

## Backend Service Communication

### Challenge

The frontend could not communicate with the backend because of incorrect Kubernetes networking.

### Solution

Configured a ClusterIP service for the backend and updated the frontend to communicate using Kubernetes DNS instead of localhost.

---

## Monitoring Integration

### Challenge

Application metrics were not appearing inside Grafana.

### Solution

Integrated the Prometheus Python client library, exposed the `/metrics` endpoint, and configured ServiceMonitor resources for automatic discovery.

---

# Lessons Learned

This project provided practical experience with:

- Docker containerization
- Kubernetes deployments
- Helm package management
- Jenkins CI/CD automation
- Prometheus monitoring
- Grafana dashboards
- Kubernetes networking
- Persistent storage
- Kubernetes Secrets
- Production-style deployment workflows
- Infrastructure troubleshooting
- Observability best practices

---

# Future Roadmap

- Deploy to AWS
- Provision cloud infrastructure using Terraform
- Replace SQLite with PostgreSQL
- Package the application using custom Helm charts
- Implement Alertmanager notifications
- Add authentication and authorization
- Implement AI-powered anomaly detection
- Predictive maintenance analytics
- Route optimization
- Multi-tenant fleet management

---

# Getting Started

## Prerequisites

- Docker Desktop
- Kind
- kubectl
- Helm
- Jenkins
- Python 3.11+

---

## Clone Repository

```bash
git clone https://github.com/yourusername/Fleet-GPS-Monitoring.git
cd Fleet-GPS-Monitoring
```

---

## Deploy

Deploy using Kubernetes manifests:

```bash
kubectl apply -f kubernetes/
```

Or trigger the Jenkins pipeline to automatically build and deploy the application.

---

## Verify Deployment

```bash
kubectl get pods

kubectl get svc
```

Open the frontend using the NodePort service.

---

# Author

**Francesco Cheema**

Bachelor of Software Engineering

### Certifications

- AWS Solutions Architect – Associate
- Certified Kubernetes Administrator (CKA)
- Azure Administrator Associate (AZ-104)
- Red Hat Certified System Administrator (RHCSA)
- Terraform Associate

LinkedIn: https://www.linkedin.com/in/francesco-cheema-18959b227/

GitHub: https://github.com/FrancescoCheema
