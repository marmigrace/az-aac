module "job" {
  source = "../../modules/containers/container-instances"

  bypass_approval_reference = var.bypass_approval_reference
  identity_id               = var.identity_id
  image_digest              = var.image_digest
  location                  = var.location
  name                      = var.name
  registry_server           = var.registry_server
  repository                = var.repository
  resource_group_name       = var.resource_group_name
  subnet_id                 = var.subnet_id
  support_reference         = var.support_reference
  tags                      = var.tags
}
