module "this" {
  source = "../../modules/compute/virtual-desktop"

  host_subnet_id      = var.host_subnet_id
  location            = var.location
  max_sessions        = var.max_sessions
  name                = var.name
  required_sessions   = var.required_sessions
  resource_group_name = var.resource_group_name
  session_host_ids    = var.session_host_ids
  tags                = var.tags
}
