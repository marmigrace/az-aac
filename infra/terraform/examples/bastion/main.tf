module "this" {
  source = "../../modules/networking/bastion"

  name                        = var.name
  resource_group_name         = var.resource_group_name
  location                    = var.location
  tags                        = var.tags
  virtual_network_name        = var.virtual_network_name
  network_resource_group_name = var.network_resource_group_name
  scale_units                 = var.scale_units
}
