pipeline {
    agent any

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build Docker Images') {
            steps {
                sh 'docker build -t gps-backend:latest -f backend/Dockerfile backend'
                sh 'docker build -t gps-frontend:latest -f frontend/Dockerfile frontend'
            }
        }

        stage('Verify Images') {
            steps {
                sh 'docker images | grep gps'
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                sh 'kubectl apply -f k8s/'
                sh 'kubectl rollout status deployment/gps-backend'
                sh 'kubectl rollout status deployment/gps-frontend'
            }
        }

        stage('Verify Deployment') {
            steps {
                sh 'kubectl get pods'
                sh 'kubectl get svc'
            }
        }
    }
}