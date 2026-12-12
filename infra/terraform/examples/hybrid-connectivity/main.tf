module "this" {
  source = "../../modules/networking/hybrid-connectivity"

  gateway_subnet_id   = var.gateway_subnet_id
  location            = var.location
  name                = var.name
  public_ip_ids       = var.public_ip_ids
  resource_group_name = var.resource_group_name
  tags                = var.tags
}
