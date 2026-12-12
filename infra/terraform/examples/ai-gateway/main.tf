module "this" {
  source = "../../modules/ai/ai-gateway"

  api_management_id = var.api_management_id
  api_name          = var.api_name
  api_version       = var.api_version
  audience          = var.audience
  backend_host      = var.backend_host
  calls_per_day     = var.calls_per_day
  calls_per_minute  = var.calls_per_minute
  client_id         = var.client_id
  deployment_name   = var.deployment_name
  tenant_id         = var.tenant_id
}
