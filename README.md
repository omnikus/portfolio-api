# protfolio-api

A small transfers API used as a realistic example from my work project, to demostrate an end-to-end delivery pipeline.

> This is a learning/portfolio project, and take it from my some work customers project. All sensitive data/names is replaced, application logic is intentionally minimal;
> the focus is the delivery pipeline.

> Deployment state lives in a separate repository: [portfolio-gitops](https://github.com/omnikus/portfolio-gitops). This repository builds and publishes artifacts; it never deploys directly to a cluster.

## Flow

```mermaid
flowchart LR
  dev["Pull request"] --> ci["CI: lint, tests, hadolint, Trivy, helm lint"]
  ci --> merge["Merge to main"]
  merge --> cd["CD: build, e2e on kind, push to GHCR, cosign"]
  cd --> pr1["PR: bump staging tag in portfolio-gitops"]
  pr1 --> argoS["ArgoCD syncs staging"]
  argoS --> promote["Manual promote (approval required)"]
  promote --> pr2["PR: bump prod tag"]
  pr2 --> argoP["ArgoCD syncs prod"]
```


Repositories: 
`portfolio-api`(this one) (code, Dockerfile, Helm chartm workflows)
[`portfolio-gitops`](https://github.com/omnikus/portfolio-gitops) (environment state wathed by argocd)
`portfolio-infra` (terrafomr, planned)

## The application
 
A minimal in-memory ledger API built with FastAPI.
 
| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Liveness and version information |
| GET | `/ready` | Readiness |
| POST | `/accounts` | Create an account |
| GET | `/accounts/{id}` | Get an account and its balance |
| POST | `/transfers` | Transfer money between accounts |
| GET | `/transfers/{id}` | Get a transfer |
| GET | `/metrics` | Prometheus metrics |


## Run locally
 
Requires Python 3.13.
 
```bash
python -m venv .venv
source .venv/bin/activate 
pip install -r requirements-dev.txt
python -m pytest
uvicorn app.main:app --reload
```


## Run in Docker and Kubernetes locally
 
Requires Docker, `kind`, `kubectl` and `helm`.
 
```bash
docker build -t ledger-api:local .
kind create cluster --name ledger
kind load docker-image ledger-api:local --name ledger
helm upgrade --install portfolio-ledger-api charts \
  --namespace ledger --create-namespace \
  --set image.repository=ledger-api \
  --set image.tag=local \
  --set image.pullPolicy=IfNotPresent \
  --wait
kubectl -n ledger port-forward svc/portfolio-ledger-api 8080:80
curl http://localhost:8080/health
```
 
## Possible next steps
 
- Terraform for an AWS variant (EKS and ECR) alongside the local `kind` setup.
- Persistent storage instead of the in-memory ledger.
- Dependabot for Python, Docker and Actions updates.
- Prometheus and Grafana dashboards using the `/metrics` endpoint.
