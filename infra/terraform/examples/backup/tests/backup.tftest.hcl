# Synthetic IDs only. Both reads are mocked. No backup or recovery point exists.
mock_provider "azurerm" {
  mock_data "azurerm_recovery_services_vault" {
    defaults = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-vault/providers/Microsoft.RecoveryServices/vaults/rsv-example"
      location = "example-region"
    }
  }
  mock_data "azurerm_resources" {
    defaults = {
      resources = [{
        id                  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-compute/providers/Microsoft.Compute/virtualMachines/vm-example"
        location            = "example-region"
        name                = "vm-example"
        resource_group_name = "rg-compute"
        type                = "Microsoft.Compute/virtualMachines"
        tags                = {}
      }]
    }
  }
}

variables {
  subscription_id           = "00000000-0000-0000-0000-000000000000"
  source_vm_id              = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-compute/providers/Microsoft.Compute/virtualMachines/vm-example"
  vault_name                = "rsv-example"
  vault_resource_group_name = "rg-vault"
  policy_name               = "DailyExample"
  backup_time_utc           = "23:30"
  retention_days            = 7
}

run "BAK_STD_001_example_vm_and_policy" {
  command = plan
  assert {
    condition     = output.schedule.source_vm_id == var.source_vm_id && endswith(output.schedule.vault_id, "/vaults/rsv-example") && output.schedule.backup_time_utc == "23:30" && output.schedule.retention_days == 7
    error_message = "The root must preserve the VM ID, vault and requested schedule."
  }
}

run "BAK_STD_001_reject_unrelated_subscription" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000001" }
  expect_failures = [var.subscription_id]
}
