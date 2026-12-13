module "this" {
  source = "../../modules/networking/regional-traffic-management"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.subnet_id
}
