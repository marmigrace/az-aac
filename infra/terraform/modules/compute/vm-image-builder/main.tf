# AzureRM has no first-class resource for this service at the pinned version.
# Use the example provider settings to retain nested resources on deployment removal.
resource "azurerm_resource_group_template_deployment" "this" {
  name                = "vmib-${var.name}"
  resource_group_name = var.resource_group_name
  deployment_mode     = "Incremental"
  tags                = var.tags
  template_content = jsonencode({
    "$schema"      = "https://schema.management.azure.com/schemas/2019-04-01/deploymentTemplate.json#"
    contentVersion = "1.0.0.0"
    resources = [{
      name       = var.name
      type       = "Microsoft.VirtualMachineImages/imageTemplates"
      apiVersion = "2024-02-01"
      location   = var.location
      tags       = var.tags
      identity = {
        type                   = "UserAssigned"
        userAssignedIdentities = { (var.identity_id) = {} }
      }
      properties = {
        autoRun               = { state = "Disabled" }
        managedResourceTags   = var.tags
        buildTimeoutInMinutes = 90
        source = {
          type      = "PlatformImage"
          publisher = "Canonical"
          offer     = "0001-com-ubuntu-server-jammy"
          sku       = "22_04-lts-gen2"
          version   = var.image_version
        }
        vmProfile = {
          vmSize = "Standard_D2s_v5"
          vnetConfig = {
            subnetId                  = var.build_subnet_id
            containerInstanceSubnetId = var.container_subnet_id
          }
        }
        customize = [{
          type   = "Shell"
          name   = "check-source"
          inline = ["test -s /etc/os-release"]
        }]
        distribute = [{
          type              = "SharedImage"
          galleryImageId    = var.candidate_image_id
          runOutputName     = "candidate"
          excludeFromLatest = true
          artifactTags      = var.tags
          targetRegions     = [{ name = var.location, replicaCount = 1 }]
        }]
      }
    }]
  })
}
