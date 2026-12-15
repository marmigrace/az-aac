# AzureRM has no first-class resource for this service at the pinned version.
# Use the example provider settings to retain nested resources on deployment removal.
resource "azurerm_resource_group_template_deployment" "this" {
  name                = "apic-${var.name}"
  resource_group_name = var.resource_group_name
  deployment_mode     = "Incremental"
  tags                = var.tags
  template_content = jsonencode({
    "$schema"      = "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#"
    contentVersion = "1.0.0.0"
    resources = [{
      name       = var.name
      type       = "Microsoft.ApiCenter/services"
      apiVersion = "2024-03-01"
      location   = var.location
      tags       = var.tags
      properties = {}
    }]
  })
}
