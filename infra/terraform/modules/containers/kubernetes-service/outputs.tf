output "id" {
  value = module.cluster.resource_id
}

output "name" {
  value = module.cluster.name
}

output "oidc_issuer_url" {
  value = module.cluster.oidc_issuer_profile_issuer_url
}

output "private_fqdn" {
  value = module.cluster.private_fqdn
}

output "kubelet_identity" {
  description = "Kubelet identity for image pulls. Grant AcrPull for traditional registry RBAC or Container Registry Repository Reader for an ABAC-enabled registry."
  value       = module.cluster.kubelet_identity
}
