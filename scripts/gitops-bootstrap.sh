#!/usr/bin/env bash
#
# Install Argo CD on the current kubectl context and hand the cluster over to Git.
#
#   MAPTILER_KEY=... API_KEY=... scripts/gitops-bootstrap.sh <eks|kind>

set -euo pipefail

TARGET="${1:-}"
ARGOCD_CHART_VERSION="10.20.14"

if [[ "$TARGET" != "eks" && "$TARGET" != "kind" ]]; then
  echo "Usage: MAPTILER_KEY=... API_KEY=... $0 <eks|kind>" >&2
  exit 2
fi

: "${MAPTILER_KEY:?Set MAPTILER_KEY}"
: "${API_KEY:?Set API_KEY}"

GITOPS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../deploy/gitops" && pwd)"

echo "Installing Argo CD on context $(kubectl config current-context)"

helm upgrade --install argocd \
  oci://ghcr.io/argoproj/argo-helm/argo-cd \
  --version "$ARGOCD_CHART_VERSION" \
  --namespace argocd \
  --create-namespace \
  --values "$GITOPS_DIR/argocd-values.yaml" \
  --wait \
  --timeout 10m

# Secrets are the one thing that is not in Git.
kubectl create namespace gpsfleet --dry-run=client -o yaml | kubectl apply -f -

apply_secret() {
  # The value goes through stdin so it never shows up in the process list.
  printf '%s' "$3" |
    kubectl create secret generic "$1" \
      --namespace gpsfleet \
      --from-file="$2=/dev/stdin" \
      --dry-run=client \
      -o yaml |
    kubectl apply -f -
}

apply_secret maptiler-secret MAPTILER_KEY "$MAPTILER_KEY"
apply_secret api-secret API_KEY "$API_KEY"

# Created once, then left alone, so re-running this script keeps the password.
kubectl create namespace monitoring --dry-run=client -o yaml | kubectl apply -f -
if ! kubectl get secret grafana-admin --namespace monitoring >/dev/null 2>&1; then
  od -An -N24 -tx1 /dev/urandom | tr -d ' \n' |
    kubectl create secret generic grafana-admin \
      --namespace monitoring \
      --from-literal=admin-user=admin \
      --from-file=admin-password=/dev/stdin
fi

kubectl apply -f "$GITOPS_DIR/root-$TARGET.yaml"

echo "Waiting for Argo CD to deploy everything from Git"

for app in gpsfleet monitoring gps-monitoring; do
  for _ in {1..60}; do
    kubectl get application "$app" --namespace argocd >/dev/null 2>&1 && break
    sleep 2
  done

  kubectl wait "application/$app" --namespace argocd --timeout=10m \
    --for=jsonpath='{.status.sync.status}'=Synced
  kubectl wait "application/$app" --namespace argocd --timeout=10m \
    --for=jsonpath='{.status.health.status}'=Healthy
done

kubectl get applications --namespace argocd
