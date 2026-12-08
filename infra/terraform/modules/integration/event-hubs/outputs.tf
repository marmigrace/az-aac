output "id" {
  value = module.namespace.resource_id
}

output "name" {
  value      = var.name
  depends_on = [module.namespace]
}

output "event_hub_ids" {
  value = { for name, hub in module.namespace.resource_eventhubs : name => hub.id }
}
