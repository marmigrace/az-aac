module "service" {
  source = "../../modules/integration/event-grid"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  topic_name          = var.topic_name
  capacity            = var.capacity
  retention_days      = var.retention_days
  tags                = var.tags
}
