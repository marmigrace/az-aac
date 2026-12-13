module "service" {
  source = "../../modules/compute/batch"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}
