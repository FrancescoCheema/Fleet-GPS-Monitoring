#!/usr/bin/env bash
#
# Bring the EKS demo up, and take it down again.
#
#   MAPTILER_KEY=... API_KEY=... scripts/eks-demo.sh up
#   scripts/eks-demo.sh status
#   scripts/eks-demo.sh ui
#   scripts/eks-demo.sh down
#
# "up" starts AWS charges. "down" stops them.

set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TF_DIR="$ROOT_DIR/infra/aws-eks"
OVERLAY="$ROOT_DIR/deploy/gitops/overlays/eks/kustomization.yaml"
REGION="ca-central-1"

require() {
  local tool
  for tool in "$@"; do
    command -v "$tool" >/dev/null || { echo "Missing required tool: $tool" >&2; exit 1; }
  done
}

set_admin_cidr() {
  if [[ -z "${TF_VAR_admin_cidr:-}" ]]; then
    TF_VAR_admin_cidr="$(curl --fail --silent --show-error --max-time 10 https://checkip.amazonaws.com | tr -d '[:space:]')/32"
  fi
  export TF_VAR_admin_cidr
}

use_cluster() {
  local name
  name="$(terraform -chdir="$TF_DIR" output -raw cluster_name)"
  aws eks update-kubeconfig --region "$REGION" --name "$name" --alias "$name" >/dev/null
  # Later commands must act on this cluster, whatever context was selected before.
  kubectl config use-context "$name" >/dev/null
}

check_images() {
  local component tag
  for component in backend frontend; do
    tag="$(sed -n "/gpsfleet\/$component\$/{n;s/.*newTag: *//p;}" "$OVERLAY" | tr -d "\"'\r")"
    if ! aws ecr describe-images --region "$REGION" \
      --repository-name "gpsfleet/$component" \
      --image-ids "imageTag=$tag" >/dev/null 2>&1; then
      echo "Image gpsfleet/$component:$tag is not in ECR." >&2
      echo "Run the \"Publish images\" workflow, then git pull and try again." >&2
      exit 1
    fi
  done
}

up() {
  require aws terraform kubectl helm curl
  : "${MAPTILER_KEY:?Set MAPTILER_KEY}"
  : "${API_KEY:?Set API_KEY}"

  # Fail before anything starts billing.
  check_images
  set_admin_cidr

  terraform -chdir="$TF_DIR" init -input=false
  terraform -chdir="$TF_DIR" apply

  use_cluster
  "$ROOT_DIR/scripts/gitops-bootstrap.sh" eks
  status

  echo
  echo "The cluster is billing by the hour. Run '$0 down' when the demo is over."
}

status() {
  require aws terraform kubectl
  use_cluster
  kubectl get nodes
  kubectl get applications --namespace argocd
  kubectl get pods,pvc --namespace gpsfleet

  local host
  host="$(kubectl get service gps-frontend --namespace gpsfleet \
    --output jsonpath='{.status.loadBalancer.ingress[0].hostname}')"
  echo "Map: http://${host:-(load balancer is still being created)}"
}

ui() {
  require aws terraform kubectl
  use_cluster
  echo "Argo CD: http://localhost:8443 (user: admin)"
  echo "Password: kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath='{.data.password}' | base64 -d"
  kubectl port-forward --namespace argocd service/argocd-server 8443:80
}

down() {
  require aws terraform kubectl curl
  set_admin_cidr
  terraform -chdir="$TF_DIR" init -input=false

  # Kubernetes created the load balancer and the EBS disk, so Terraform does not
  # know about them. Delete them through Argo CD first, or the disk keeps billing
  # and the load balancer blocks the VPC from being deleted.
  if terraform -chdir="$TF_DIR" output -raw cluster_name >/dev/null 2>&1; then
    use_cluster
    if kubectl get crd applications.argoproj.io >/dev/null 2>&1; then
      kubectl delete application root --namespace argocd \
        --ignore-not-found --wait --timeout=10m
    fi
    # The namespace holds the volume claim; the disk is deleted with it.
    kubectl delete namespace gpsfleet --ignore-not-found --wait --timeout=5m

    for _ in {1..60}; do
      [[ -z "$(kubectl get persistentvolumes --output name)" ]] && break
      sleep 5
    done
    if [[ -n "$(kubectl get persistentvolumes --output name)" ]]; then
      echo "Volumes are still attached. Not destroying the cluster yet:" >&2
      kubectl get persistentvolumes >&2
      exit 1
    fi
  fi

  terraform -chdir="$TF_DIR" destroy

  echo "Checking for anything left behind"
  local volumes clusters
  volumes="$(aws ec2 describe-volumes --region "$REGION" \
    --filters Name=tag:kubernetes.io/created-for/pvc/namespace,Values=gpsfleet \
    --query 'Volumes[].VolumeId' --output text)"
  clusters="$(aws eks list-clusters --region "$REGION" \
    --query "clusters[?@=='gpsfleet']" --output text)"
  if [[ -n "$volumes$clusters" ]]; then
    echo "Still present, delete by hand: $volumes $clusters" >&2
    exit 1
  fi
  echo "Nothing left. The budget alert and the ECR images are kept on purpose."
}

case "${1:-}" in
  up | status | ui | down) "$1" ;;
  *)
    echo "Usage: $0 <up|status|ui|down>" >&2
    exit 2
    ;;
esac
