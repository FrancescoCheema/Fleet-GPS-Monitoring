pipeline {
    agent any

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

        stage('Scan Docker Images') {
            steps {
                bat '''
                trivy image --exit-code 1 --severity HIGH,CRITICAL gps-backend:latest
                trivy image --exit-code 1 --severity HIGH,CRITICAL gps-frontend:latest
                '''
            }
        }


        stage('Create Cluster') {
            steps {
                bat 'kind get clusters | findstr gpsfleet || kind create cluster --name gpsfleet --config kind-config.yaml'
            }
        }

        stage('Load Images into Kind') {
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
                bat 'kubectl rollout status deployment/gps-backend'
                bat 'kubectl rollout status deployment/gps-frontend'
            }
        }

        stage('Deploy Monitoring') {
            steps {
                bat '''
                helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
                helm repo update

                kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -

                helm upgrade --install monitoring prometheus-community/kube-prometheus-stack ^
                --namespace monitoring ^
                --set grafana.sidecar.dashboards.enabled=true ^
                --set grafana.sidecar.dashboards.label=grafana_dashboard

                kubectl apply -f monitoring/servicemonitor-backend.yaml

                kubectl get pods -n monitoring
                kubectl get servicemonitor -n monitoring
                '''
            }
        }

        stage('Deploy Grafana Dashboard') {
            steps {
                bat '''
                kubectl create configmap gps-dashboard ^
                  --from-file=grafana-dashboard.json=monitoring/dashboard/grafana-dashboard.json ^
                  -n monitoring ^
                  --dry-run=client -o yaml | kubectl apply -f -

                kubectl label configmap gps-dashboard ^
                  grafana_dashboard=1 ^
                  -n monitoring ^
                  --overwrite

                kubectl get configmap gps-dashboard -n monitoring --show-labels
                '''
            }
        }


        stage('Verify Deployment') {
            steps {
                bat 'kubectl get pods'
                bat 'kubectl get svc'
                bat 'kubectl get pods -n monitoring'
                bat 'kubectl get servicemonitor -n monitoring'
            }
        }
    }
}