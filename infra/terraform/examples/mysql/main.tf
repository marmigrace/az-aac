module "service" {
  source              = "../../modules/data/mysql"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  delegated_subnet_id = var.delegated_subnet_id
  private_dns_zone_id = var.private_dns_zone_id
  bootstrap_login     = var.bootstrap_login
  bootstrap_password  = var.bootstrap_password
  password_revision   = var.password_revision
  retention_days      = var.retention_days
}
