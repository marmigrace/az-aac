module "service" {
  source                     = "../../modules/data/databricks"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  virtual_network_id         = var.virtual_network_id
  host_subnet_name           = var.host_subnet_name
  container_subnet_name      = var.container_subnet_name
  access_connector_id        = var.access_connector_id
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  private_dns_zone_id        = var.private_dns_zone_id
}
