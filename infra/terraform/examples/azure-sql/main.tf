module "azure_sql" {
  source = "../../modules/data/azure-sql"

  backup_retention_days      = var.backup_retention_days
  database_name              = var.database_name
  entra_administrator        = var.entra_administrator
  location                   = var.location
  log_analytics_workspace_id = var.log_analytics_workspace_id
  private_dns_zone_id        = var.private_dns_zone_id
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  resource_group_name        = var.resource_group_name
  server_name                = var.server_name
  tags                       = var.tags
}
