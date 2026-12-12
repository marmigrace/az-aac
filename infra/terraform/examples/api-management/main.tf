module "service" {
  source                     = "../../modules/integration/api-management"
  resource_group_name        = var.resource_group_name
  location                   = var.location
  log_analytics_workspace_id = var.log_analytics_workspace_id
  tags                       = var.tags
  subnet_id                  = var.subnet_id
  name                       = var.name
  publisher_name             = var.publisher_name
  publisher_email            = var.publisher_email
}
