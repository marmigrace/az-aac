module "service" {
  source              = "../../modules/data/database-migration-service"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.subnet_id
  rehearsal_ref       = var.rehearsal_ref
}
