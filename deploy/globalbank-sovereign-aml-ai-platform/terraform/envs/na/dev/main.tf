# Implements: M0-09, OD-8, ADR-10
# Pilot cell: North America (us-east-1, DR in us-west-2 is a later root `envs/na/dr`), dev environment.
# No `apply` without approval: see .github/workflows/aml-terraform.yml.

terraform {
  required_version = ">= 1.9"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 6.0"
    }
  }
  # State lives in a per-cell S3 bucket with Object Lock and a KMS key, created by the bootstrap step (M0-09
  # follow-up, needs a human with account access). `-backend=false` is used for validation; plan/apply pass
  # `-backend-config` for bucket, key and region. No credentials are stored here.
  backend "s3" {}
}

provider "aws" {
  region = "us-east-1"
  default_tags {
    tags = {
      system = "globalbank-sovereign-aml-ai-platform"
    }
  }
}

module "cell" {
  source             = "../../../modules/aws-cell"
  cell               = "na"
  environment        = "dev"
  region             = "us-east-1"
  availability_zones = ["us-east-1a", "us-east-1b", "us-east-1c"]
  vpc_cidr           = "10.10.0.0/16"
  # Empty: the egress firewall drops everything until attested model endpoints are approved (OD-6).
  egress_allowed_domains = []
}

output "eks_cluster_name" {
  value = module.cell.eks_cluster_name
}

output "vpc_id" {
  value = module.cell.vpc_id
}
