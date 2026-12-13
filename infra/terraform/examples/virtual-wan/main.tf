module "this" {
  source = "../../modules/networking/virtual-wan"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  hub_name            = var.hub_name
  hub_prefix          = var.hub_prefix
}
