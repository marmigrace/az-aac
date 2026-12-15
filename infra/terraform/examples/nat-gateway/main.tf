module "this" {
  source = "../../modules/networking/nat-gateway"

  name                 = var.name
  resource_group_name  = var.resource_group_name
  location             = var.location
  tags                 = var.tags
  public_ip_name       = var.public_ip_name
  idle_timeout_minutes = var.idle_timeout_minutes
}
