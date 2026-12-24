# protfolio-api

A small transfers API used as a realistic example from my work project, to demostrate an end-to-end delivery pipeline.

> This is a learning/portfolio project, and take it from my some work customers project. All sensitive data/names is replaced, application logic is intentionally minimal;
> the focus is the delivery pipeline.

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


Repositories: `portfolio-api` (code, Dockerfile, Helm chartm workflows)
`portfolio-gitops` (environment state wathed by argocd), `portfolio-infra` (terrafomr, planned)

