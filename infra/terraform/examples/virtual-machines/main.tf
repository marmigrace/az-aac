module "vm" {
  source = "../../modules/compute/virtual-machines"

  admin_username       = var.admin_username
  identity_id          = var.identity_id
  image_version        = var.image_version
  location             = var.location
  name                 = var.name
  network_interface_id = var.network_interface_id
  resource_group_name  = var.resource_group_name
  size                 = var.size
  ssh_public_key       = var.ssh_public_key
  subnet_id            = var.subnet_id
  tags                 = var.tags
  zone                 = var.zone
}
