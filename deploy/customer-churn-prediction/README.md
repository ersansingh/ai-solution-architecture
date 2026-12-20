# customer-churn-prediction - deployment

Deployment assets for `apps/customer-churn-prediction`. Milestone M0 (T-008, T-009) only: the Terraform foundation.
Nothing has been applied to any cloud account.

```text
terraform/
  bootstrap/        one-off, human-applied: locked Storage account for remote state
  modules/          network, observability, key-vault, data-lake, identity
  envs/dev/         dev foundation (staging, prod and dr are added in M3/M4)
```

## Validate (no credentials needed)

```bash
cd deploy/customer-churn-prediction/terraform
terraform fmt -recursive -check
terraform -chdir=envs/dev init -backend=false && terraform -chdir=envs/dev validate
terraform -chdir=bootstrap init -backend=false && terraform -chdir=bootstrap validate
```

## Go live in dev (a human with approval; the agent never does this)

1. `bootstrap/`: `terraform apply -var subscription_id=... -var name_suffix=... -var 'allowed_ip_ranges=["<your egress IP>"]'`.
2. Copy `envs/dev/dev.tfvars.example` to `dev.tfvars` and fill it in.
3. First `envs/dev` apply: the Key Vault CMK is a data-plane object, so run it from inside the VNet, or set
   `key_vault_public_network_access_for_bootstrap = true` for that one apply and revert it (see `modules/key-vault`).
4. Set the repository variables listed at the top of `.github/workflows/churn-terraform.yml` and create the GitHub
   environment `dev` with a required reviewer.

Guardrails enforced here and tested in `qe/itest/customer-churn-prediction`: no public network on data services,
TLS 1.2, CMK, no shared keys, no GPU SKUs, OIDC only (no client secrets), no role touching CRM, billing or campaigns.
