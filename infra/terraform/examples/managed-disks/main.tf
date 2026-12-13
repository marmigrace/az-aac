module "service" {
  source              = "../../modules/data/managed-disks"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  size_gib            = var.size_gib
}
