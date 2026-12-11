output "id" {
  value = module.namespace.resource_id
}

output "name" {
  value      = var.name
  depends_on = [module.namespace]
}

output "queue_ids" {
  value = { for name, queue in module.namespace.resource_queues : name => queue.id }
}

output "topic_ids" {
  value = { for name, topic in module.namespace.resource_topics : name => topic.id }
}
