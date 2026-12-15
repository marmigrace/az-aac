terraform {
  required_version = ">= 1.11, < 2.0"
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "= 4.81.0"
    }
  }
}

# BAK-STD-001. The VM-specific data source does not export location.
# Resolve the full ID in this provider's subscription, never by name alone.
data "azurerm_resources" "source" {
  resource_group_name = try(split("/", var.source_vm_id)[4], "invalid-source")
  name                = try(split("/", var.source_vm_id)[8], "invalid-source")
  type                = "Microsoft.Compute/virtualMachines"
}

data "azurerm_recovery_services_vault" "existing" {
  name                = var.vault_name
  resource_group_name = var.vault_resource_group_name
}

resource "azurerm_backup_policy_vm" "daily" {
  name                           = var.policy_name
  resource_group_name            = var.vault_resource_group_name
  recovery_vault_name            = data.azurerm_recovery_services_vault.existing.name
  policy_type                    = "V2"
  timezone                       = "UTC"
  instant_restore_retention_days = 2

  # BAK-STD-008 and BAK-STD-009. The caller owns the recovery target and schedule.
  backup {
    frequency = "Daily"
    time      = var.backup_time_utc
  }

  retention_daily {
    count = var.retention_days
  }

  lifecycle {
    prevent_destroy = true
    precondition {
      condition = length(data.azurerm_resources.source.resources) == 1 && alltrue([
        for vm in data.azurerm_resources.source.resources :
        lower(vm.id) == lower(var.source_vm_id) &&
        lower(vm.location) == lower(data.azurerm_recovery_services_vault.existing.location)
      ])
      error_message = "Resolve exactly one matching VM in the vault subscription and region."
    }
  }
}

resource "azurerm_backup_protected_vm" "source" {
  resource_group_name = var.vault_resource_group_name
  recovery_vault_name = data.azurerm_recovery_services_vault.existing.name
  source_vm_id        = var.source_vm_id
  backup_policy_id    = azurerm_backup_policy_vm.daily.id
  protection_state    = "Protected"

  lifecycle {
    # BAK-STD-017. This cannot block an in-place reduction of retention.
    prevent_destroy = true
  }
}
