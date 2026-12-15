module "this" {
  source = "../../modules/networking/ddos-protection"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  action_group_id     = var.action_group_id
  public_ip_ids       = var.public_ip_ids
}
