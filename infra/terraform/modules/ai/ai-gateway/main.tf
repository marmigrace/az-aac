locals {
  parent = split("/", var.api_management_id)
  policy = templatefile("${path.module}/policy.xml.tftpl", {
    tenant_id   = var.tenant_id
    audience    = var.audience
    client_id   = var.client_id
    counter     = "ai-${var.api_name}-${lower(var.client_id)}"
    rate        = var.calls_per_minute
    quota       = var.calls_per_day
    host        = var.backend_host
    deployment  = var.deployment_name
    api_version = var.api_version
  })
}

# The policy resource takes names. Check the subscription selected by the caller's provider.
data "azurerm_client_config" "current" {}

resource "azurerm_api_management_api_policy" "this" {
  api_management_name = try(local.parent[8], "")
  resource_group_name = try(local.parent[4], "")
  api_name            = var.api_name
  xml_content         = local.policy

  lifecycle {
    precondition {
      condition     = try(lower(local.parent[2]) == lower(data.azurerm_client_config.current.subscription_id), false)
      error_message = "The AzureRM provider subscription must match the API Management service ID."
    }
  }
}
