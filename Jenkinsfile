pipeline {
    agent any

    environment {
        KUBECONFIG = 'C:\\Users\\Mariomachine\\.kube\\config'
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Backend Image') {
            steps {
                bat 'docker build -t gps-backend:latest -f backend/Dockerfile backend'
            }
        }

        stage('Build Frontend Image') {
            steps {
                bat 'docker build -t gps-frontend:latest -f frontend/Dockerfile frontend'
            }
        }

        stage('Create Cluster') {
            steps {
                bat 'kind get clusters | findstr gpsfleet || kind create cluster --name gpsfleet --config kind-config.yaml'
            }
        }

        stage('Load Images into kind') {
            steps {
                bat 'kind load docker-image gps-backend:latest --name gpsfleet'
                bat 'kind load docker-image gps-frontend:latest --name gpsfleet'
            }
        }

        stage('Create Kubernetes Secrets') {
            steps {
                withCredentials([string(credentialsId: 'maptiler-key', variable: 'MAPTILER_KEY')]) {
                    bat '''
                    kubectl delete secret maptiler-secret --ignore-not-found
                    kubectl create secret generic maptiler-secret --from-literal=MAPTILER_KEY=%MAPTILER_KEY%
                    kubectl get secret maptiler-secret
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                bat 'kubectl apply -f deploy/k8s/'
                bat 'kubectl rollout restart deployment/gps-backend'
                bat 'kubectl rollout restart deployment/gps-frontend'
            }
        }

        stage('Verify Deployment') {
            steps {
                bat 'kubectl get pods'
                bat 'kubectl get svc'
            }
        }
    }
}