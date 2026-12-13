module "service" {
  source = "../../modules/compute/app-service"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  plan_name           = var.plan_name
  subnet_id           = var.subnet_id
  tags                = var.tags
}
