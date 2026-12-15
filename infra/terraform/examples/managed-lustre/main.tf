module "service" {
  source                = "../../modules/data/managed-lustre"
  name                  = var.name
  resource_group_name   = var.resource_group_name
  location              = var.location
  tags                  = var.tags
  subnet_id             = var.subnet_id
  zone                  = var.zone
  maintenance_start_utc = var.maintenance_start_utc
}
