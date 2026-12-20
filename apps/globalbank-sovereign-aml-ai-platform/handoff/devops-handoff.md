# DevOps hand-off (nothing applied, nothing deployed)

| Item | Status |
| :-- | :-- |
| `terraform fmt -check`, `terraform validate` on `envs/na/dev` | RAN, pass (TF 1.17.3, aws ~> 6.0 resolved to 6.75.0) |
| `.terraform.lock.hcl` | Includes linux_amd64, windows_amd64, darwin_arm64 hashes; CI uses `-lockfile=readonly` |
| `terraform plan` | NOT RUN: no credentials, no state bucket |
| Trivy config scan, checkov, tflint | NOT RUN (tools missing); Trivy runs in `aml-terraform.yml` |
| `aml-ci.yml`, `aml-terraform.yml` | READ only; never executed. `actionlint` not run. Action SHAs reused from the churn workflows; OPA pinned to 1.23.3 with checksum |
| Docker image | NOT BUILT (no docker) |

## What a human must do before a plan or apply
1. Create the S3 state bucket (Object Lock, KMS) in the NA account; decide the account and the OIDC role for plan/apply.
2. Confirm CIDR 10.10.0.0/16 against the network team's plan.
3. Decide how CI reaches a private EKS API (VPC runner); decide the egress allow-list owner.
4. `terraform plan`, review, then an approval-gated apply job (not yet written, deliberately).

## Cost note
NAT is not used; Network Firewall (3 endpoints), interface endpoints (7 x 3 AZ) and the EKS control plane bill hourly once applied. The cost has not been estimated or compared with the strategy model (M0-10).

## Residual risks
Interface endpoint `bedrock-runtime` exists but no model is approved; traffic to it is private, but the attestation gate in the gateway is what prevents use. IAM roles for workloads are not created.
