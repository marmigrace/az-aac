module "service" {
  source = "../../modules/compute/functions"

  name                 = var.name
  resource_group_name  = var.resource_group_name
  location             = var.location
  plan_name            = var.plan_name
  subnet_id            = var.subnet_id
  identity_id          = var.identity_id
  storage_account_name = var.storage_account_name
  container_name       = var.container_name
  maximum_instances    = var.maximum_instances
  tags                 = var.tags
}
