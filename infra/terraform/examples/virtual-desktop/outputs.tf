output "application_group_id" {
  description = "Desktop application group for separate entitlement review."
  value       = module.this.application_group_id
}

output "association_id" {
  description = "Association between the workspace and desktop application group."
  value       = module.this.association_id
}

output "host_handover" {
  description = "Expected host inventory, subnet and nominal capacity. Registration remains external."
  value       = module.this.host_handover
}

output "host_pool_id" {
  description = "Pooled host resource ID for the network and registration teams."
  value       = module.this.host_pool_id
}

output "workspace_id" {
  description = "Workspace resource ID for the private feed endpoint."
  value       = module.this.workspace_id
}
