module "service" {
  source                     = "../../modules/data/elastic-san"
  name                       = var.name
  resource_group_name        = var.resource_group_name
  location                   = var.location
  tags                       = var.tags
  managed_san                = var.managed_san
  elastic_san_id             = var.elastic_san_id
  transport_exception_ref    = var.transport_exception_ref
  private_san_review_ref     = var.private_san_review_ref
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  private_dns_zone_id        = var.private_dns_zone_id
}
