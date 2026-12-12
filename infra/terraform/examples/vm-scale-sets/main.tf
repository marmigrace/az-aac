module "fleet" {
  source = "../../modules/compute/vm-scale-sets"

  admin_username      = var.admin_username
  capacity            = var.capacity
  identity_id         = var.identity_id
  image_version       = var.image_version
  location            = var.location
  name                = var.name
  resource_group_name = var.resource_group_name
  size                = var.size
  ssh_public_key      = var.ssh_public_key
  subnet_id           = var.subnet_id
  tags                = var.tags
  zones               = var.zones
}
