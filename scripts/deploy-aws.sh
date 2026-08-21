#!/usr/bin/env bash

set -euo pipefail

BUILD_NUMBER="${1:?Jenkins build number is required}"
ENABLE_MONITORING="${2:-true}"

AWS_REGION="ca-central-1"

AWS_ACCOUNT_ID="$(
  aws sts get-caller-identity \
    --query Account \
    --output text
)"

ECR_REGISTRY="${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"

BACKEND_IMAGE="${ECR_REGISTRY}/gpsfleet-backend-dev:${BUILD_NUMBER}"
FRONTEND_IMAGE="${ECR_REGISTRY}/gpsfleet-frontend-dev:${BUILD_NUMBER}"

echo "Deploying GPS Fleet build ${BUILD_NUMBER}"

ECR_PASSWORD="$(
  aws ecr get-login-password \
    --region "${AWS_REGION}"
)"

kubectl create secret docker-registry ecr-secret \
  --docker-server="${ECR_REGISTRY}" \
  --docker-username=AWS \
  --docker-password="${ECR_PASSWORD}" \
  --dry-run=client \
  -o yaml |
kubectl apply -f -

sed -i \
  "s|BACKEND_IMAGE|${BACKEND_IMAGE}|g" \
  /home/ubuntu/gpsfleet-k3s/backend.yaml

sed -i \
  "s|FRONTEND_IMAGE|${FRONTEND_IMAGE}|g" \
  /home/ubuntu/gpsfleet-k3s/frontend.yaml

kubectl apply \
  -f /home/ubuntu/gpsfleet-k3s/pvc.yaml

kubectl apply \
  -f /home/ubuntu/gpsfleet-k3s/backend.yaml

kubectl apply \
  -f /home/ubuntu/gpsfleet-k3s/frontend.yaml

kubectl rollout status \
  deployment/gps-backend \
  --timeout=180s

kubectl rollout status \
  deployment/gps-frontend \
  --timeout=180s

if [ "${ENABLE_MONITORING}" = "true" ]; then

  helm repo add prometheus-community \
    https://prometheus-community.github.io/helm-charts \
    --force-update

  helm repo update

  kubectl create namespace monitoring \
    --dry-run=client \
    -o yaml |
  kubectl apply -f -

  helm upgrade --install monitoring \
    prometheus-community/kube-prometheus-stack \
    --namespace monitoring \
    --values /home/ubuntu/gpsfleet-monitoring/values.yaml \
    --wait \
    --timeout 5m

  kubectl apply \
    -f /home/ubuntu/gpsfleet-monitoring/servicemonitor-backend.yaml

  kubectl create configmap gps-grafana-dashboard \
    --namespace monitoring \
    --from-file=gps-dashboard.json=/home/ubuntu/gpsfleet-monitoring/dashboards/gps-dashboard.json \
    --dry-run=client \
    -o yaml |
  kubectl apply -f -

  kubectl label configmap gps-grafana-dashboard \
    grafana_dashboard=1 \
    --namespace monitoring \
    --overwrite

fi

kubectl get pods
kubectl get svc
kubectl get pvc

if [ "${ENABLE_MONITORING}" = "true" ]; then
  kubectl get pods -n monitoring
  kubectl get servicemonitor -n monitoring
fi

echo "GPS Fleet deployment completed."