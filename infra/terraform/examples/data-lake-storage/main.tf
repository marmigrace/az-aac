module "service" {
  source                     = "../../modules/data/data-lake-storage"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  blob_zone_id               = var.blob_zone_id
  dfs_zone_id                = var.dfs_zone_id
  log_analytics_workspace_id = var.log_analytics_workspace_id
  recovery_decision_ref      = var.recovery_decision_ref
  recovery_test_ref          = var.recovery_test_ref
}
