module "this" {
  source = "../../modules/management/chaos-studio"

  name                     = var.name
  resource_group_name      = var.resource_group_name
  location                 = var.location
  tags                     = var.tags
  isolated_group_confirmed = var.isolated_group_confirmed
}
