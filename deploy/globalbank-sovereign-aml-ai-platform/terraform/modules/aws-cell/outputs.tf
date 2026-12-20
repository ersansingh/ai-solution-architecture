output "vpc_id" {
  value = aws_vpc.this.id
}

output "private_subnet_ids" {
  value = aws_subnet.private[*].id
}

output "data_kms_key_arn" {
  value = aws_kms_key.data.arn
}

output "eks_cluster_name" {
  value = aws_eks_cluster.this.name
}

output "firewall_arn" {
  value = aws_networkfirewall_firewall.this.arn
}
