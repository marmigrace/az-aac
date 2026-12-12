module "service" {
  source                      = "../../modules/data/azure-files"
  resource_group_name         = var.resource_group_name
  location                    = var.location
  log_analytics_workspace_id  = var.log_analytics_workspace_id
  tags                        = var.tags
  private_endpoint_subnet_id  = var.private_endpoint_subnet_id
  name                        = var.name
  private_endpoint_name       = var.private_endpoint_name
  private_dns_zone_id         = var.private_dns_zone_id
  share_name                  = var.share_name
  quota_gib                   = var.quota_gib
  share_delete_retention_days = var.share_delete_retention_days
}
