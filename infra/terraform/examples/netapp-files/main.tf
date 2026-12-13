module "service" {
  source              = "../../modules/data/netapp-files"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  pool_name           = var.pool_name
  pool_size_tib       = var.pool_size_tib
  volume_profile      = var.volume_profile
}
