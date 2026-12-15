module "service" {
  source                     = "../../modules/data/data-explorer"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  cluster_zone_id            = var.cluster_zone_id
  blob_zone_id               = var.blob_zone_id
  queue_zone_id              = var.queue_zone_id
  table_zone_id              = var.table_zone_id
}
