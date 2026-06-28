# Project Sphinx - Kubernetes Deployment
# =====================================

## Overview

All Kubernetes manifests live under the `k8s/` directory. They define a dedicated `sphinx-bot` namespace and deploy the bot as a single replica `Deployment` with resource limits, liveness/readiness probes, and an optional `HorizontalPodAutoscaler`.

---

## Prerequisites

- A running Kubernetes cluster (Minikube, K3s, EKS, GKE, AKS, DigitalOcean, etc.)
- `kubectl` configured with cluster context (`kubectl config current-context`)
- A container registry with a pushed image of the bot (GHCR, Docker Hub, GCR, ECR, etc.)
- Optional: `helm` if you prefer Helm charts

---

## Quick Start

### 1. Build and push the Docker image

```bash
# Log in to your registry
docker login ghcr.io   # or docker.io, gcr.io, etc.

# Build the image
docker build -t ghcr.io/YOUR_USERNAME/project-sphinx:latest .

# Push to registry
docker push ghcr.io/YOUR_USERNAME/project-sphinx:latest
```

> **Note:** If using GHCR, the image reference format is:
> `ghcr.io/OWNER/REPO/IMAGE_NAME:TAG`

### 2. Fill in credentials

Edit `k8s/secret.yaml` and replace the placeholder values:

```yaml
stringData:
  DISCORD_TOKEN: "MTIz...your-real-bot-token"
  REDDIT_CLIENT_ID: "your-reddit-client-id"
  REDDIT_CLIENT_SECRET: "your-reddit-client-secret"
```

> **Security Note:** In production, use Sealed Secrets, External Secrets Operator, or your cloud provider's secrets manager instead of plain YAML secrets. See the [Security section](#security) below.

### 3. Update the image reference

In `k8s/deployment.yaml`, update the `image` field to match your registry:

```yaml
image: ghcr.io/YOUR_USERNAME/project-sphinx:latest
```

### 4. Apply all manifests

```bash
kubectl apply -f k8s/
```

### 5. Verify the deployment

```bash
# Check namespace and pods
kubectl get all -n sphinx-bot

# Watch pod status
kubectl get pods -n sphinx-bot -w

# View logs
kubectl logs -n sphinx-bot -l app=sphinx -f
```

Expected output:

```
NAME                               READY   STATUS    RESTARTS   AGE
pod/sphinx-bot-7d9f8c6b5-x2m4k    1/1     Running   0          45s

NAME                          TYPE        CLUSTER-IP    EXTERNAL-IP  PORT(S)   AGE
service/sphinx-bot-service    ClusterIP   10.96.5.123   <none>       8080/TCP  45s
```

### 6. Tear down

```bash
kubectl delete -f k8s/
```

---

## Manifests Reference

### `namespace.yaml`
Creates the dedicated `sphinx-bot` namespace. All other resources belong here to isolate the bot from other workloads.

### `configmap.yaml`
Stores non-sensitive configuration injected into the container as environment variables:

| Key | Default | Description |
|-----|---------|-------------|
| `BOT_PREFIX` | `;` | Bot command prefix |
| `STATUS_INTERVAL` | `300` | Rotating presence interval in seconds |

To change any value without rebuilding the image, edit the ConfigMap and restart the pod:

```bash
kubectl patch configmap sphinx-config -n sphinx-bot -p '{"data":{"BOT_PREFIX":"!"}}'
kubectl rollout restart deployment/sphinx-bot -n sphinx-bot
```

### `secret.yaml`
Stores credentials as Kubernetes Secrets (base64-encoded `stringData`). **Never commit the real values to version control.**

Create from literal values instead of editing the file directly:

```bash
kubectl create secret generic sphinx-secrets \
  --namespace=sphinx-bot \
  --from-literal=DISCORD_TOKEN="your-token" \
  --from-literal=REDDIT_CLIENT_ID="your-client-id" \
  --from-literal=REDDIT_CLIENT_SECRET="your-client-secret" \
  --dry-run=client -o yaml > k8s/secret.yaml
```

Rotate secrets by patching:

```bash
kubectl patch secret sphinx-secrets -n sphinx-bot \
  -p '{"stringData":{"DISCORD_TOKEN":"new-token"}}'
kubectl rollout restart deployment/sphinx-bot -n sphinx-bot
```

### `deployment.yaml`
The main workload definition:

- **Replicas:** 1 (bot instances should generally not be scaled horizontally — Discord rate limits apply per token)
- **Non-root security context** matching the Docker `sphinx` user
- **Resource requests/limits:** 100m–500m CPU, 256Mi–512Mi RAM
- **Liveness probe:** checks every 60s after a 30s initial delay
- **Readiness probe:** checks every 30s after a 10s initial delay
- **HPA:** optional autoscaler (disabled by default, set `minReplicas: 1`)

### `service.yaml`
A `ClusterIP` service that:
- Enables internal service discovery (useful if other pods need to talk to the bot)
- Exposes port `8080` for Prometheus metrics scraping (if you add a `/metrics` endpoint)

Also includes a `PodDisruptionBudget` ensuring at least 1 pod is available during voluntary disruptions (drain, rollout).

### `ingress.yaml` (optional)
Exposes the metrics/status HTTP port externally. Uncomment and configure the ingress class for your cluster (nginx, traefik, contour, etc.).

---

## Helm Chart (Alternative)

If you prefer Helm, a chart can be generated from the manifests:

```bash
# Install the chart from the local directory
helm install sphinx-bot ./k8s \
  --namespace sphinx-bot \
  --create-namespace \
  --set discord.token="YOUR_TOKEN" \
  --set reddit.clientId="YOUR_CLIENT_ID" \
  --set reddit.clientSecret="YOUR_CLIENT_SECRET"

# Upgrade after changes
helm upgrade sphinx-bot ./k8s --namespace sphinx-bot

# Uninstall
helm uninstall sphinx-bot -n sphinx-bot
```

To generate a proper Helm chart from scratch:

```bash
helm create sphinx-bot
# Copy manifests into sphinx-bot/templates/
# Update Chart.yaml with your metadata
```

---

## Platform-Specific Notes

### Minikube

```bash
# Start cluster
minikube start --cpus=2 --memory=2g

# Enable registry addon (optional)
minikube addons enable registry

# Point Docker daemon to Minikube
eval $(minikube docker-env)

# Build image directly in Minikube
docker build -t project-sphinx:latest .

# Load image into cluster
minikube image load project-sphinx:latest

# Apply manifests
kubectl apply -f k8s/deployment.yaml

# Access the bot logs
minikube kubectl -- logs -n sphinx-bot -l app=sphinx -f
```

### K3s (lightweight, great for Raspberry Pi / home lab)

```bash
# K3s already includes Traefik ingress controller
# Apply manifests
kubectl apply -f k8s/

# Check pod
kubectl get pods -n sphinx-bot
```

### Amazon EKS

1. Create the cluster with `eksctl`:
   ```bash
   eksctl create cluster --name sphinx-bot --region us-east-1 --nodegroup-name bot-workers
   ```

2. Store credentials in AWS Secrets Manager:
   ```bash
   aws secretsmanager create-secret \
     --name sphinx-discord-token \
     --secret-string "your-discord-token"
   ```

3. Use the AWS Secrets Store CSI Driver to inject secrets into the pod (instead of `secret.yaml`):
   ```yaml
   # In deployment.yaml, replace secretKeyRef with:
   csi:
     driver: secrets-store.csi.k8s.aws
     readOnly: true
     volumeAttributes:
       secretProviderClass: "sphinx-secrets"
   ```

4. Apply manifests:
   ```bash
   kubectl apply -f k8s/
   ```

5. Optionally create a Fargate profile for serverless pods:
   ```bash
   eksctl create fargateprofile \
     --cluster sphinx-bot \
     --region us-east-1 \
     --name sphinx-bot \
     --namespace sphinx-bot
   ```

### Google GKE

1. Create the cluster:
   ```bash
   gcloud container clusters create sphinx-bot \
     --zone us-central1-a \
     --num-nodes=1 \
     --machine-type=e2-small
   ```

2. Store secrets in Secret Manager:
   ```bash
   gcloud secrets create discord-token --data-file=<(echo -n "your-token")
   ```

3. Use GKE Secret Manager or mount via Kubernetes Secrets.

4. Apply manifests:
   ```bash
   kubectl apply -f k8s/
   ```

### Azure AKS

1. Create the cluster:
   ```bash
   az aks create \
     --resource-group sphinx-rg \
     --name sphinx-bot \
     --node-count 1 \
     --machine-type Standard_B2s
   ```

2. Use Azure Key Vault for secrets:
   ```bash
   az keyvault secret set \
     --vault-name sphinx-kv \
     --name discord-token \
     --value "your-discord-token"
   ```

3. Use the Azure Key Vault Secrets Provider add-on or CSI driver for pod injection.

---

## GitHub Actions CI/CD

Example workflow at `.github/workflows/deploy-k8s.yml`:

```yaml
name: Build and Deploy to Kubernetes

on:
  push:
    branches: [main]

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v3

      - name: Login to GHCR
        uses: docker/login-action@v3
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}

      - name: Build and push
        uses: docker/build-push-action@v5
        with:
          context: .
          push: true
          tags: ghcr.io/${{ github.repository }}/sphinx:latest

      - name: Set up kubectl
        uses: azure/k8s-set-context@v4
        with:
          kubeconfig: ${{ secrets.KUBE_CONFIG }}

      - name: Update image tag in deployment
        run: |
          kubectl set image deployment/sphinx-bot \
            sphinx-bot=ghcr.io/${{ github.repository }}/sphinx:latest \
            -n sphinx-bot
```

Add `KUBE_CONFIG` as a repository secret (Base64-encode your kubeconfig: `cat ~/.kube/config | base64`).

---

## Security

- **Secrets:** Never commit real credentials to `secret.yaml`. Use `kubectl create secret` or a secrets operator (Sealed Secrets, External Secrets Operator, Vault Agent).
- **Non-root:** The deployment runs as UID 1000 (`sphinx` user) matching the Dockerfile.
- **Read-only root filesystem:** Add `readOnlyRootFilesystem: true` to the container security context for a stricter posture.
- **NetworkPolicy:** Restrict egress to only Discord's gateway and Reddit's API IPs.
- **Pod Security Standards:** The namespace should use the `restricted` PSP/Pod Security Standard (run as non-root, no privileged containers).

```yaml
# Example strict PodSecurityPolicy / Pod Security Standard
# Apply to namespace:
apiVersion: v1
kind: Namespace
metadata:
  name: sphinx-bot
  labels:
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
```

---

## Monitoring

### Prometheus + Grafana

Add a `/metrics` endpoint to `main.py` (e.g. using `prometheus_client`) and scrape with Prometheus:

```python
from prometheus_client import start_http_server, Counter

# Example metric
bot_startups = Counter('sphinx_bot_startups_total', 'Total bot startup attempts')
start_http_server(8080)
```

Then add a `ServiceMonitor` or `PodMonitor` to scrape the `sphinx-bot-service`.

### Kubernetes Events

Watch for restart storms or scheduling issues:

```bash
kubectl get events -n sphinx-bot --sort-by='.lastTimestamp'
```

---

## Resource Tuning

Default limits (256Mi RAM, 500m CPU) are conservative. Adjust in `deployment.yaml`:

```yaml
resources:
  requests:
    cpu: 100m
    memory: 256Mi
  limits:
    cpu: 1000m
    memory: 1Gi
```

If the bot spikes memory (e.g. during welcome card rendering), raise the limit accordingly.
