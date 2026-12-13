module "service" {
  source = "../../modules/compute/devtest-labs"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  shutdown_utc        = var.shutdown_utc
  tags                = var.tags
}
