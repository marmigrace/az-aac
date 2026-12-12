module "this" {
  source = "../../modules/networking/edge-traffic-management"

  endpoints           = var.endpoints
  name                = var.name
  probe_path          = var.probe_path
  resource_group_name = var.resource_group_name
  tags                = var.tags
}
