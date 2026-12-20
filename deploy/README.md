# deploy

One folder per app: `deploy/<app>/` holds that app's deployment assets (Terraform, Kubernetes/Helm, state machines, local compose).
Code and the Dockerfiles that package it stay in `apps/<app>/`.

Shared, cross-app assets (reference layout from claude-code-training) go in `deploy/terraform/modules`, `deploy/charts`,
`deploy/argocd`, `deploy/local` and `deploy/<env>/` once a second app needs them.

No app has deployment assets yet; each `deploy/<app>/` holds a placeholder README.
