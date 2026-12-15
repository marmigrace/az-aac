module "container_apps" {
  source = "../../modules/containers/container-apps"

  app_name                   = var.app_name
  concurrent_requests        = var.concurrent_requests
  environment_name           = var.environment_name
  image_digest               = var.image_digest
  image_repository           = var.image_repository
  infrastructure_subnet_id   = var.infrastructure_subnet_id
  location                   = var.location
  log_analytics_workspace_id = var.log_analytics_workspace_id
  max_replicas               = var.max_replicas
  min_replicas               = var.min_replicas
  private_dns_zone_id        = var.private_dns_zone_id
  private_endpoint_subnet_id = var.private_endpoint_subnet_id
  pull_identity_id           = var.pull_identity_id
  registry_login_server      = var.registry_login_server
  resource_group_name        = var.resource_group_name
  revision_suffix            = var.revision_suffix
  tags                       = var.tags
  target_port                = var.target_port
}
