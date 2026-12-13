module "service" {
  source = "../../modules/integration/api-center"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}
