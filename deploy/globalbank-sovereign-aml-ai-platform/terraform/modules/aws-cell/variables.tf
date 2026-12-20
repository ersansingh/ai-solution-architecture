variable "cell" {
  description = "Sovereign cell this infrastructure serves (jurisdiction, not cloud region). PRC is deliberately not allowed (Q-5)."
  type        = string
  validation {
    condition     = contains(["na", "eu", "apac"], var.cell)
    error_message = "cell must be one of na, eu, apac."
  }
}

variable "environment" {
  description = "Deployment environment."
  type        = string
  validation {
    condition     = contains(["dev", "staging", "prod", "dr"], var.environment)
    error_message = "environment must be one of dev, staging, prod, dr."
  }
}

variable "region" {
  description = "AWS region. Allow-list from plan constraint C-1 (AWS part)."
  type        = string
  validation {
    condition     = contains(["us-east-1", "us-west-2", "ap-southeast-1"], var.region)
    error_message = "region must be one of us-east-1, us-west-2, ap-southeast-1 (C-1). No PRC region."
  }
}

variable "vpc_cidr" {
  description = "VPC CIDR. Must not overlap other cells (plan page 3)."
  type        = string
  default     = "10.10.0.0/16"
}

variable "availability_zones" {
  description = "Three AZs for the cell (NFR-07 99.99% target needs multi-AZ)."
  type        = list(string)
  validation {
    condition     = length(var.availability_zones) == 3
    error_message = "Exactly three availability zones are required."
  }
}

variable "egress_allowed_domains" {
  description = "FQDN allow-list for the egress firewall (FR-SOV-05). Everything else is dropped. Start empty (fails closed) and add attested model endpoints only."
  type        = list(string)
  default     = []
}

variable "eks_version" {
  description = "Kubernetes version of the cluster."
  type        = string
  default     = "1.33"
}

variable "tags" {
  description = "Extra tags."
  type        = map(string)
  default     = {}
}
