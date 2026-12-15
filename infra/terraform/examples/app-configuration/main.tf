module "service" {
  source = "../../modules/integration/app-configuration"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  retention_days      = var.retention_days
  tags                = var.tags
}
