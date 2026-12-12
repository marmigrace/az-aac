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
  source_vm_id              = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-compute/providers/Microsoft.Compute/virtualMachines/vm-example"
  vault_name                = "rsv-example"
  vault_resource_group_name = "rg-vault"
  policy_name               = "DailyExample"
  backup_time_utc           = "23:30"
  retention_days            = 7
}

run "BAK_STD_001_bind_one_vm_to_existing_vault" {
  command = plan
  assert {
    condition     = azurerm_backup_protected_vm.source.source_vm_id == var.source_vm_id && azurerm_backup_protected_vm.source.recovery_vault_name == "rsv-example" && azurerm_backup_protected_vm.source.resource_group_name == "rg-vault" && azurerm_backup_protected_vm.source.protection_state == "Protected"
    error_message = "Request protection for the exact VM in the vault's resource group."
  }
}

run "BAK_STD_008_daily_enhanced_policy" {
  command = plan
  assert {
    condition     = azurerm_backup_policy_vm.daily.policy_type == "V2" && azurerm_backup_policy_vm.daily.backup[0].frequency == "Daily" && azurerm_backup_policy_vm.daily.backup[0].time == "23:30" && azurerm_backup_policy_vm.daily.timezone == "UTC"
    error_message = "Use a daily Enhanced policy at the requested UTC time."
  }
}

run "BAK_STD_009_minimum_retention" {
  command = plan
  assert {
    condition     = azurerm_backup_policy_vm.daily.retention_daily[0].count == 7 && azurerm_backup_policy_vm.daily.instant_restore_retention_days == 2
    error_message = "Keep seven daily points and two snapshot days at the lower boundary."
  }
}

run "BAK_STD_009_profile_ceiling_at_midnight" {
  command = plan
  variables {
    retention_days  = 365
    backup_time_utc = "00:00"
  }
  assert {
    condition     = output.schedule.retention_days == 365 && output.schedule.backup_time_utc == "00:00"
    error_message = "Keep the requested daily count and midnight start."
  }
}

run "BAK_STD_001_reject_region_mismatch" {
  command = plan
  override_data {
    target = data.azurerm_recovery_services_vault.existing
    values = { location = "other-fixture" }
  }
  expect_failures = [azurerm_backup_policy_vm.daily]
}

run "BAK_STD_001_reject_missing_vm" {
  command = plan
  override_data {
    target = data.azurerm_resources.source
    values = { resources = [] }
  }
  expect_failures = [azurerm_backup_policy_vm.daily]
}

run "BAK_STD_001_reject_wrong_id_even_in_same_region" {
  command = plan
  variables {
    source_vm_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-wrong/providers/Microsoft.Compute/virtualMachines/vm-example"
  }
  expect_failures = [azurerm_backup_policy_vm.daily]
}

run "BAK_STD_001_reject_scale_set" {
  command = plan
  variables {
    source_vm_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-compute/providers/Microsoft.Compute/virtualMachineScaleSets/vmss-example"
  }
  expect_failures = [var.source_vm_id]
}

run "BAK_STD_008_reject_misaligned_schedule" {
  command = plan
  variables { backup_time_utc = "12:15" }
  expect_failures = [var.backup_time_utc]
}

run "BAK_STD_009_reject_too_short" {
  command = plan
  variables { retention_days = 6 }
  expect_failures = [var.retention_days]
}

run "BAK_STD_009_reject_above_ceiling" {
  command = plan
  variables { retention_days = 366 }
  expect_failures = [var.retention_days]
}

run "BAK_STD_009_reject_partial_days" {
  command = plan
  variables { retention_days = 7.5 }
  expect_failures = [var.retention_days]
}
