resource "azurerm_resource_group_template_deployment" "workspace" {
  name                = "${var.name}-deployment"
  resource_group_name = var.resource_group_name
  deployment_mode     = "Incremental"
  tags                = var.tags

  parameters_content = jsonencode({
    resourceTags = { value = var.tags }
  })
  # Azure stores the template types as String and Object. Write them that way so the next plan shows no change.
  template_content = jsonencode({
    "$schema"      = "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#"
    contentVersion = "1.0.0.0"
    parameters     = { resourceTags = { type = "Object" } }
    resources = [{
      type       = "Microsoft.Chaos/workspaces"
      apiVersion = "2026-11-01"
      name       = var.name
      location   = var.location
      tags       = "[parameters('resourceTags')]"
      properties = {
        scopes = ["[resourceGroup().id]"]
      }
    }]
    outputs = {
      workspaceId = {
        type  = "String"
        value = "[resourceId('Microsoft.Chaos/workspaces', '${var.name}')]"
      }
    }
  })

  lifecycle {
    precondition {
      condition     = var.isolated_group_confirmed
      error_message = "Confirm the entire deployment group is a dedicated test scope with no shared or production resources."
    }
  }
}
