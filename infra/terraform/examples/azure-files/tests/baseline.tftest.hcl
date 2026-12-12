# Synthetic identifiers only. All runs plan against the mock provider.
mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_storage_account" {
    defaults = {
      id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/stexamplefiles"
    }
  }
}

variables {
  subscription_id             = "00000000-0000-0000-0000-000000000000"
  resource_group_name         = "rg-example"
  location                    = "example"
  log_analytics_workspace_id  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.OperationalInsights/workspaces/log-example"
  tags                        = { cost_centre = "shared", environment = "test", owner = "platform", data_classification = "internal" }
  private_endpoint_subnet_id  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  name                        = "stexamplefiles"
  private_endpoint_name       = "pep-example-file"
  private_dns_zone_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.file.core.windows.net"
  share_name                  = "team-files"
  quota_gib                   = 32
  share_delete_retention_days = 7
}

run "AFS_STD_016_mount_target" {
  command = plan
  assert {
    condition     = output.unc_path == "\\\\stexamplefiles.file.core.windows.net\\team-files" && output.protocol == "SMB" && output.quota_gib == 32
    error_message = "Use the normal account hostname with the requested SMB quota."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}
